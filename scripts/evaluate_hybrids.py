"""Execute three hybrid comparisons with five validation-calibrated configurations each."""
import argparse
from datetime import datetime, timezone
from time import perf_counter

import joblib
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from src.paths import ROOT
from src.evaluation.experiment_data import StandardData, file_hash, ids_hash
from src.evaluation.metrics import binary_metrics, select_threshold
from src.evaluation.individual_plots import generate_model_figures
from src.evaluation.phase4_artifacts import (read_json, write_json, csv, log, individual_dir,
    hybrid_dir, check_completion, complete, save_predictions, reports)
from src.models.individual import threat_scores
from src.models.hybrid import HYBRIDS, DISPLAY, fit_normalization, fusion_score, assert_rule_equivalence

SELECTION_RULE = "Validation F1 descending, FPR ascending, recall descending, then fixed configuration ID. No test metrics enter selection."


def load_pair(experiment, names, split):
    frames = [pd.read_csv(individual_dir(experiment, name) / f"{split}_predictions.csv", float_precision="round_trip") for name in names]
    left, right = frames
    for key in ("record_id", "actual_binary_label", "original_attack_category", "attack_category"):
        if not left[key].equals(right[key]):
            raise ValueError(f"Component {split} records do not align: {key}")
    return left, left.model_score.to_numpy(), right.model_score.to_numpy()


def evaluate(name, data):
    experiment = data.experiment
    output = hybrid_dir(experiment, name)
    if check_completion(output):
        print(f"SKIP {experiment}/{name}: verified completed experiment", flush=True)
        return
    names = HYBRIDS[name]
    for component in names:
        if not check_completion(individual_dir(experiment, component)):
            raise ValueError(f"Component not complete: {component}")
    component_metrics = [read_json(individual_dir(experiment, component) / "metrics.json") for component in names]
    validation, p, a = load_pair(experiment, names, "validation")
    assert ids_hash(validation.record_id) == data.split_hashes['validation']
    log(output, f"START {DISPLAY[name]} ({experiment}); reuse {names}; validation={len(validation):,}")
    started = perf_counter()
    normalization = fit_normalization(p, a)
    base = dict(normalization=normalization, supervised_threshold=component_metrics[0]["selected_threshold"],
                anomaly_threshold=component_metrics[1]["selected_threshold"])
    configs, validation_rows, searches = {}, [], {}
    for config_id, strategy, weight in (("or", "or", None), ("and", "and", None),
        ("weighted_025", "weighted", .25), ("weighted_050", "weighted", .5), ("weighted_075", "weighted", .75)):
        cfg = dict(base, configuration_id=config_id, strategy=strategy, supervised_weight=weight,
                   anomaly_weight=None if weight is None else 1-weight)
        scores = fusion_score(p, a, cfg)
        assert_rule_equivalence(p, a, cfg, scores)
        if strategy == "weighted":
            threshold, table = select_threshold(validation.actual_binary_label, scores, .5, supervised=True)
        else:
            threshold = 0.0
            table = pd.DataFrame([{**binary_metrics(validation.actual_binary_label, scores, 0), "threshold": 0, "selected": True, "is_reference": True}])
        cfg['selected_threshold'] = threshold
        configs[config_id] = cfg
        searches[config_id] = table
        validation_rows.append(dict(configuration_id=config_id, strategy=strategy, supervised_weight=weight,
                                    **binary_metrics(validation.actual_binary_label, scores, threshold)))
    ranked = sorted(validation_rows, key=lambda r: (-r['f1_score'], r['false_positive_rate'], -r['recall'], r['configuration_id']))
    selected_id = ranked[0]['configuration_id']
    config_seconds = perf_counter() - started
    frozen = dict(experiment=experiment, model=name, components=list(names), normalization=normalization,
                  configurations=configs, selected_configuration=selected_id, selection_rule=SELECTION_RULE,
                  validation_record_ids_sha256=data.split_hashes['validation'], configuration_time_seconds=config_seconds,
                  frozen_at_utc=datetime.now(timezone.utc).isoformat(), frozen_before_hybrid_test_scoring=True,
                  component_completion_sha256={n: file_hash(individual_dir(experiment, n)/'completion.json') for n in names})
    write_json(output/'frozen_configuration.json', frozen)
    write_json(output/'normalization.json', normalization)
    csv(pd.DataFrame(validation_rows), output/'validation_configurations.csv')
    log(output, f"FROZEN {selected_id}; validation F1={ranked[0]['f1_score']:.4%}; configuration search={config_seconds:.3f}s")
    # Test predictions are loaded only after all candidate settings and the winner are frozen.
    test, test_p, test_a = load_pair(experiment, names, 'test')
    assert ids_hash(test.record_id) == data.split_hashes['test']
    test_rows, fusion_times = [], {}
    for config_id, cfg in configs.items():
        directory = output/'configurations'/config_id
        directory.mkdir(parents=True, exist_ok=True)
        validation_scores = fusion_score(p, a, cfg)
        durations=[]
        for _ in range(3):
            tick=perf_counter(); scores=fusion_score(test_p, test_a, cfg); durations.append(perf_counter()-tick)
        fusion_times[config_id]=float(np.median(durations))
        assert_rule_equivalence(test_p, test_a, cfg, scores)
        metrics=binary_metrics(test.actual_binary_label, scores, cfg['selected_threshold'])
        estimated=sum(m['inference_time_seconds'] for m in component_metrics)+fusion_times[config_id]
        row=dict(configuration_id=config_id, strategy=cfg['strategy'], supervised_weight=cfg['supervised_weight'],
                 selected=config_id==selected_id, **metrics, fusion_only_time_seconds=fusion_times[config_id],
                 estimated_combined_inference_seconds=estimated)
        test_rows.append(row)
        write_json(directory/'metrics.json', row)
        write_json(directory/'validation_metrics.json', next(r for r in validation_rows if r['configuration_id']==config_id))
        write_json(directory/'configuration.json', cfg)
        csv(searches[config_id], directory/'threshold_analysis.csv')
        save_predictions(directory, 'validation', validation, validation_scores, cfg['selected_threshold'])
        save_predictions(directory, 'test', test, scores, cfg['selected_threshold'])
        # All configurations retain classification reports and continuous curve source data.
        reports(directory, test.actual_binary_label, scores, cfg['selected_threshold'])
    csv(pd.DataFrame(test_rows), output/'test_configurations.csv')
    selected=configs[selected_id]
    # Measure actual serial component scoring PLUS fusion on the same full test records.
    # Loaded/preprocessed arrays and model loading are excluded, matching Phase 3 timing.
    model_root=ROOT/('models/individual' if experiment=='standard' else 'models/unseen_attack/individual')
    models=[joblib.load(model_root/n/'model.joblib') for n in names]
    unscaled, _, _, _=data.split('test')
    anomaly_values=data.split('test', scaled=True)[0] if names[1]=='autoencoder' else unscaled
    def combined(values, anomaly_values):
        return fusion_score(threat_scores(names[0],models[0],values), threat_scores(names[1],models[1],anomaly_values),selected)
    durations=[]
    with threadpool_limits(limits=4):
        combined(unscaled[:1024], anomaly_values[:1024])
        for _ in range(3):
            tick=perf_counter(); actual_scores=combined(unscaled,anomaly_values); durations.append(perf_counter()-tick)
    selected_scores=fusion_score(test_p,test_a,selected)
    assert np.allclose(actual_scores,selected_scores,rtol=1e-10,atol=1e-10)
    metrics=binary_metrics(test.actual_binary_label,selected_scores,selected['selected_threshold'])
    latency=float(np.median(durations))
    metrics.update(model=name,model_display_name=DISPLAY[name],experiment=experiment,
        selected_configuration=selected_id, strategy=selected['strategy'], supervised_weight=selected['supervised_weight'],
        reused_component_training_time_seconds=sum(m['training_time_seconds'] for m in component_metrics),
        fusion_configuration_time_seconds=config_seconds, training_time_seconds=config_seconds,
        training_cost_definition='Incremental fusion configuration time; component training cost reported separately, with no standard retraining.',
        inference_time_seconds=latency,inference_repetition_seconds=durations,
        inference_throughput_records_per_second=len(test)/latency,
        fusion_only_time_seconds=fusion_times[selected_id],
        timing_convention='Median of 3 full-test serial component-score-plus-fusion passes after 1024-row warm-up, 4 CPU workers; excludes model loading, preprocessing, thresholding and I/O.',
        num_training_records=len(data.indices['train']),num_validation_records=len(validation),num_test_records=len(test),
        component_training_records={n:m['num_training_records'] for n,m in zip(names,component_metrics)},
        test_record_ids_sha256=data.split_hashes['test'],validation_f1_score=ranked[0]['f1_score'])
    write_json(output/'metrics.json',metrics)
    csv(pd.DataFrame([{k:v for k,v in metrics.items() if not isinstance(v,(dict,list))}]),output/'metrics.csv')
    write_json(output/'validation_metrics.json',{'optimized':ranked[0]})
    write_json(output/'hyperparameters.json',selected)
    csv(searches[selected_id],output/'threshold_analysis.csv')
    save_predictions(output,'validation',validation,fusion_score(p,a,selected),selected['selected_threshold'])
    save_predictions(output,'test',test,selected_scores,selected['selected_threshold'])
    reports(output,test.actual_binary_label,selected_scores,selected['selected_threshold'])
    generate_model_figures(output)
    from src.evaluation.phase4_plots import fusion_figures
    fusion_figures(output)
    (output/'experiment_summary.md').write_text(f'''# {DISPLAY[name]}: {experiment}

Selected **{selected_id}** by validation F1 ({ranked[0]['f1_score']:.4%}), lower FPR, then higher recall.
Test precision {metrics['precision']:.4%}; recall {metrics['recall']:.4%}; F1 {metrics['f1_score']:.4%}; FPR {metrics['false_positive_rate']:.4%}.
Threshold {selected['selected_threshold']:.12g}; supervised weight {selected['supervised_weight']}.
All five configurations, including unfavorable results, are preserved in configurations/.
OR/AND retain individual thresholds. Their max/min normalized threshold-centered margins reproduce Boolean decisions exactly.
Weighted fusion uses validation-only 1st/99th percentile anomaly normalization, clipped to [0,1].
No test distribution determines normalization, weights, thresholds or fusion choice.

Reused component training: {metrics['reused_component_training_time_seconds']:.6f}s.
Incremental fusion configuration: {config_seconds:.6f}s. Actual combined inference: {latency:.6f}s.
{metrics['timing_convention']}
Other candidates report component-time-sum plus measured fusion-only estimates, explicitly distinguished from selected combined measurements.
The fit-record count denotes the available training partition; no additional detector is fitted by fusion.
The held-out experiment is category withholding, not proof of real-world zero-day detection.
''',encoding='utf-8')
    log(output,f"COMPLETE {name}: {selected_id}, test F1={metrics['f1_score']:.4%}, recall={metrics['recall']:.4%}, FPR={metrics['false_positive_rate']:.4%}, combined scoring={latency:.6f}s; {output.relative_to(ROOT).as_posix()}")
    complete(output,experiment=experiment,model=name,completed_at_utc=datetime.now(timezone.utc).isoformat(),
             source_sha256={p:file_hash(ROOT/p) for p in ('scripts/evaluate_hybrids.py','src/models/hybrid.py','src/evaluation/metrics.py')})


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--experiment',choices=('standard','unseen_attack'),default='standard')
    parser.add_argument('--model',choices=(*HYBRIDS,'all'),default='all')
    args=parser.parse_args()
    data=StandardData(args.experiment)
    for name in HYBRIDS if args.model=='all' else (args.model,):
        evaluate(name,data)


if __name__=='__main__':
    main()
