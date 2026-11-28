"""Seven-model comparison, held-out category evidence and validation-only recommendation."""
import json
from datetime import datetime, timezone

import numpy as np
import pandas as pd

from src.paths import ROOT
from src.models.individual import DISPLAY as INDIVIDUAL_NAMES
from src.models.hybrid import HYBRIDS, DISPLAY as HYBRID_NAMES
from src.evaluation.phase4_artifacts import (read_json, write_json, csv, individual_dir,
    hybrid_dir, check_completion, log)

ORDER=('random_forest','xgboost','isolation_forest','autoencoder','rf_if','xgb_if','rf_ae')
DISPLAY={**INDIVIDUAL_NAMES,**HYBRID_NAMES}
METRIC_KEYS=('accuracy','precision','recall','f1_score','specificity','balanced_accuracy','roc_auc','average_precision',
    'false_positive_rate','false_negative_rate','true_positives','true_negatives','false_positives','false_negatives',
    'training_time_seconds','inference_time_seconds','inference_throughput_records_per_second','selected_threshold',
    'num_training_records','num_validation_records','num_test_records')


def result_dir(experiment,name):
    return hybrid_dir(experiment,name) if name in HYBRIDS else individual_dir(experiment,name)


def selection_from_validation():
    candidates=[]
    for name in ORDER:
        val=read_json(result_dir('standard',name)/'validation_metrics.json')['optimized']
        candidates.append({'model':name,'model_display_name':DISPLAY[name], 'validation_f1_score':val['f1_score'],
            'validation_false_positive_rate':val['false_positive_rate'],'validation_recall':val['recall'],
            'component_count':2 if name in HYBRIDS else 1})
    def rank(names):
        rows=[r for r in candidates if r['model'] in names]
        return sorted(rows,key=lambda r:(-r['validation_f1_score'],r['validation_false_positive_rate'],
            -r['validation_recall'],r['component_count'],r['model']))[0]['model']
    return dict(selection_basis='Standard validation only: F1 descending, FPR ascending, recall descending; exact quality ties prefer fewer components as a compute-cost proxy, then fixed model ID. Test performance never changes the recommendation.',
        final_recommended_model=rank(ORDER),best_supervised_model=rank(('random_forest','xgboost')),
        best_unsupervised_model=rank(('isolation_forest','autoencoder')),best_hybrid_model=rank(tuple(HYBRIDS)),
        candidates=candidates, frozen_at_utc=datetime.now(timezone.utc).isoformat(),
        selected_before_comprehensive_test_comparison=True)


def table_markdown(table,columns,percent_columns):
    lines=['| '+' | '.join(label for key,label in columns)+' |','| '+' | '.join('---' for _ in columns)+' |']
    for _,row in table.iterrows():
        values=[]
        for key,label in columns:
            value=row[key]
            values.append(f'{value:.2%}' if key in percent_columns else str(value))
        lines.append('| '+' | '.join(values)+' |')
    return '\n'.join(lines)


def main():
    output=ROOT/'results/comparison/phase4'
    output.mkdir(parents=True,exist_ok=True)
    for experiment in ('standard','unseen_attack'):
        for name in ORDER:
            if not check_completion(result_dir(experiment,name)):
                raise ValueError(f'Incomplete experiment: {experiment}/{name}')
    # Selection uses only the saved standard validation metrics, before reading test results here.
    frozen_path=output/'validation_model_selection.json'
    selection=selection_from_validation()
    if frozen_path.exists():
        original=read_json(frozen_path)
        for key in ('candidates','final_recommended_model','best_supervised_model','best_unsupervised_model','best_hybrid_model'):
            assert original[key]==selection[key], 'Preserve previous selection; inputs unexpectedly changed'
        selection=original
    else:
        write_json(frozen_path,selection)
    protocol=read_json(ROOT/'results/dataset/unseen_attack_protocol.json')
    heldout=protocol['held_out_category']
    standard,unseen,attacks,fusion,thresholds=[],[],[],[],[]
    for experiment in ('standard','unseen_attack'):
        hashes=set()
        for name in ORDER:
            directory=result_dir(experiment,name)
            m=read_json(directory/'metrics.json')
            hashes.add(m['test_record_ids_sha256'])
            predictions=pd.read_csv(directory/'test_predictions.csv',float_precision='round_trip')
            y=predictions.actual_binary_label.to_numpy()
            predicted=predictions.predicted_binary_label.to_numpy()
            categories=predictions.attack_category.to_numpy()
            for category in sorted(set(categories)):
                mask=categories==category
                n=int(mask.sum());flagged=int(predicted[mask].sum())
                attacks.append(dict(experiment=experiment,model=name,model_display_name=DISPLAY[name],attack_category=category,
                    records=n,flagged_malicious=flagged,missed_attacks=n-flagged if category!='BENIGN' else 0,
                    detection_recall=flagged/n if category!='BENIGN' else None,
                    benign_false_positive_rate=flagged/n if category=='BENIGN' else None,
                    held_out_category=category==heldout and experiment=='unseen_attack'))
            if experiment=='standard':
                row={key:m[key] for key in METRIC_KEYS}
                row.update(model=name,model_display_name=DISPLAY[name],
                    validation_f1_score=next(r['validation_f1_score'] for r in selection['candidates'] if r['model']==name),
                    selected_fusion=m.get('selected_configuration','individual'),
                    reused_component_training_time_seconds=m.get('reused_component_training_time_seconds',0),
                    fusion_configuration_time_seconds=m.get('fusion_configuration_time_seconds',0),
                    total_component_fit_plus_configuration_seconds=m['training_time_seconds']+m.get('reused_component_training_time_seconds',0))
                standard.append(row)
            else:
                held=categories==heldout;known=(y==1)&~held;benign=y==0
                count=int(held.sum());detected=int(predicted[held].sum())
                assert count==protocol['held_out_records_in_final_test']
                unseen.append(dict(model=name,model_display_name=DISPLAY[name],held_out_attack_category=heldout,
                    unseen_attack_records=count,unseen_attacks_detected=detected,unseen_attacks_missed=count-detected,
                    unseen_attack_recall=detected/count,known_attack_records=int(known.sum()),known_attacks_detected=int(predicted[known].sum()),
                    known_attack_recall=float(predicted[known].mean()),overall_precision=m['precision'],overall_recall=m['recall'],
                    overall_f1_score=m['f1_score'],false_positive_rate=float(predicted[benign].mean()),
                    true_positives=m['true_positives'],true_negatives=m['true_negatives'],false_positives=m['false_positives'],false_negatives=m['false_negatives'],
                    num_test_records=len(predictions),selected_fusion=m.get('selected_configuration','individual')))
            if name in HYBRIDS:
                val=pd.read_csv(directory/'validation_configurations.csv')
                test=pd.read_csv(directory/'test_configurations.csv')
                merged=val.merge(test,on='configuration_id',suffixes=('_validation','_test'))
                merged.insert(0,'model',name);merged.insert(0,'experiment',experiment)
                fusion.append(merged)
                for config_id in val.configuration_id:
                    search=pd.read_csv(directory/'configurations'/config_id/'threshold_analysis.csv')
                    search.insert(0,'configuration_id',config_id);search.insert(0,'model',name);search.insert(0,'experiment',experiment)
                    thresholds.append(search)
            else:
                search=pd.read_csv(directory/'threshold_analysis.csv')
                search.insert(0,'configuration_id','individual');search.insert(0,'model',name);search.insert(0,'experiment',experiment)
                thresholds.append(search)
        assert len(hashes)==1, 'All seven primary models must share test records'
    standard=pd.DataFrame(standard);unseen=pd.DataFrame(unseen);attacks=pd.DataFrame(attacks)
    csv(standard,output/'model_comparison.csv');write_json(output/'model_comparison.json',standard.to_dict('records'))
    csv(unseen,output/'unseen_attack_comparison.csv');csv(unseen,ROOT/'results/unseen_attack/unseen_attack_comparison.csv')
    write_json(ROOT/'results/unseen_attack/unseen_attack_comparison.json',unseen.to_dict('records'))
    csv(attacks,output/'attack_wise_performance.csv')
    csv(pd.concat(fusion,ignore_index=True),output/'fusion_strategy_comparison.csv')
    csv(pd.concat(thresholds,ignore_index=True),output/'threshold_optimization.csv')
    # Independent descriptive held-out finding; it is not a dashboard-selection input.
    best_unseen=unseen.sort_values(['unseen_attack_recall','false_positive_rate'],ascending=[False,True],kind='stable').iloc[0]
    final={**selection,'best_observed_unseen_attack_detection_model':best_unseen.model,
        'best_observed_unseen_attack_recall':best_unseen.unseen_attack_recall,
        'unseen_ranking_is_descriptive_test_evidence_only':True,'held_out_category':heldout,
        'selected_model_measured_inference_seconds':float(standard.set_index('model').loc[selection['final_recommended_model'],'inference_time_seconds']),
        'dashboard_implemented':False,
        'scope':'Offline CICIDS2017-compatible CSV inference; no real-world zero-day guarantee.'}
    recommended=selection['final_recommended_model']
    components=HYBRIDS[recommended] if recommended in HYBRIDS else (recommended,)
    final['deployment_artifacts']={'preprocessor':'models/preprocessing/standard.joblib',
        'feature_schema':'results/dataset/standard_feature_schema.json',
        'components':{name:f'models/individual/{name}/model.joblib' for name in components},
        'operating_configuration':f'results/hybrid/{recommended}/frozen_configuration.json' if recommended in HYBRIDS else f'results/individual/{recommended}/frozen_threshold.json',
        'models_are_local_git_ignored':True}
    write_json(output/'final_model_selection.json',final)
    final_name=selection['final_recommended_model']
    chosen=standard.set_index('model').loc[final_name]
    text=f'''# Final model recommendation

Recommend **{DISPLAY[final_name]}** for the future offline dashboard.

{selection['selection_basis']}
Selected standard-validation F1: **{chosen.validation_f1_score:.4%}**.
Measured full-test inference cost: **{chosen.inference_time_seconds:.6f} s** for {int(chosen.num_test_records):,} records (preprocessing excluded).
The observed latency is reported for deployment planning and did not override validation selection.

- Best supervised by validation: **{DISPLAY[selection['best_supervised_model']]}**.
- Best unsupervised by validation: **{DISPLAY[selection['best_unsupervised_model']]}**.
- Best hybrid by validation: **{DISPLAY[selection['best_hybrid_model']]}**.
- Best observed held-out {heldout} recall: **{DISPLAY[best_unseen.model]}**, {best_unseen.unseen_attack_recall:.4%}, benign FPR {best_unseen.false_positive_rate:.4%}.

The held-out ranking is descriptive independent experimental evidence, never a criterion for modifying the standard dashboard recommendation.
The three hybrid operating configurations were selected independently within each experiment using that experiment's validation records.
There is no dashboard implementation in Phase 4.
'''
    (output/'final_model_selection.md').write_text(text,encoding='utf-8')
    differences=[]
    st=standard.set_index('model');un=unseen.set_index('model')
    for hybrid,(supervised,anomaly) in HYBRIDS.items():
        differences.append(dict(hybrid=hybrid,supervised_baseline=supervised,
            standard_recall_change=float(st.loc[hybrid,'recall']-st.loc[supervised,'recall']),
            standard_f1_change=float(st.loc[hybrid,'f1_score']-st.loc[supervised,'f1_score']),
            standard_false_negatives_reduced=int(st.loc[supervised,'false_negatives']-st.loc[hybrid,'false_negatives']),
            standard_fpr_change=float(st.loc[hybrid,'false_positive_rate']-st.loc[supervised,'false_positive_rate']),
            standard_inference_ratio=float(st.loc[hybrid,'inference_time_seconds']/st.loc[supervised,'inference_time_seconds']),
            unseen_recall_change=float(un.loc[hybrid,'unseen_attack_recall']-un.loc[supervised,'unseen_attack_recall']),
            unseen_fpr_change=float(un.loc[hybrid,'false_positive_rate']-un.loc[supervised,'false_positive_rate'])))
    csv(pd.DataFrame(differences),output/'hybrid_advantage_analysis.csv')
    findings=['# Research findings','',f'Four individual and three hybrid configurations completed in both experiments. The held-out category was {heldout}, fixed in Phase 2; {int(best_unseen.unseen_attack_records):,} held-out test records were evaluated.','',
        f'Validation selected {DISPLAY[final_name]} for the future dashboard. Test scores did not modify this choice.','']
    for row in differences:
        findings.append(f"- {DISPLAY[row['hybrid']]} versus {DISPLAY[row['supervised_baseline']]}: standard recall change {row['standard_recall_change']*100:+.3f} percentage points; F1 change {row['standard_f1_change']*100:+.3f} points; false negatives reduced {row['standard_false_negatives_reduced']:+d}; FPR change {row['standard_fpr_change']*100:+.3f} points; measured inference ratio {row['standard_inference_ratio']:.2f}x. Held-out recall change {row['unseen_recall_change']*100:+.3f} points and benign FPR change {row['unseen_fpr_change']*100:+.3f} points.")
    findings+=['', 'These are measured differences at independently validation-selected operating points, not statistical significance or proof of robustness. All OR/AND/weighted candidates, including poorer ones, are retained. Higher recall can carry higher false-positive cost.', '',
        'Limitations: one dataset, seed and fixed split; related-flow/day correlation can remain despite exact-duplicate separation; small rare-category support; sampling changes class proportions. Standard and held-out protocols share a source pool, so they are separate withholding experiments rather than independent external datasets. Anomaly thresholds use labels from validation. Timing reflects this machine and changing workload; standard component times were measured earlier than Phase 4 combined times. Held-out category evaluation does not prove real-world zero-day detection.','']
    (output/'research_findings.md').write_text('\n'.join(findings),encoding='utf-8')
    standard_md=table_markdown(standard,[('model_display_name','Model'),('precision','Precision'),('recall','Recall'),('f1_score','F1'),('false_positive_rate','FPR'),('selected_fusion','Fusion')],{'precision','recall','f1_score','false_positive_rate'})
    unseen_md=table_markdown(unseen,[('model_display_name','Model'),('unseen_attacks_detected','Detected'),('unseen_attacks_missed','Missed'),('unseen_attack_recall','DDoS recall'),('known_attack_recall','Known recall'),('overall_f1_score','Overall F1'),('false_positive_rate','FPR')],{'unseen_attack_recall','known_attack_recall','overall_f1_score','false_positive_rate'})
    (output/'phase4_summary.md').write_text('# Phase 4 executed results\n\n## Standard test\n\n'+standard_md+'\n\n## Held-out DDoS test\n\n'+unseen_md+'\n\n'+text+'\n\n'+ '\n'.join(findings),encoding='utf-8')
    from src.evaluation.phase4_plots import comparison_figures
    comparison_figures(output)
    log(output,'SEVEN-MODEL STANDARD COMPARISON\n'+standard_md+'\nHELD-OUT DDOS COMPARISON\n'+unseen_md+f'\nRecommended dashboard model: {DISPLAY[final_name]}; dashboard not implemented.')


if __name__=='__main__':
    main()
