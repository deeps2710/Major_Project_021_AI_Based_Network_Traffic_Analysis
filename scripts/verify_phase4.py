"""Audit all hybrid configurations, held-out counts and validation-only selection."""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

from src.paths import ROOT
from src.models.hybrid import HYBRIDS, fit_normalization, fusion_score, assert_rule_equivalence
from src.evaluation.experiment_data import StandardData, ids_hash, file_hash
from src.evaluation.metrics import binary_metrics, select_threshold
from src.evaluation.phase4_artifacts import read_json, write_json, individual_dir, hybrid_dir, check_completion
from scripts.compare_phase4 import ORDER, METRIC_KEYS, result_dir, selection_from_validation

CHECK_METRICS=('accuracy','precision','recall','f1_score','specificity','balanced_accuracy','roc_auc','average_precision',
    'false_positive_rate','false_negative_rate','true_positives','true_negatives','false_positives','false_negatives')


def compare_metrics(expected,actual):
    for key in CHECK_METRICS:
        assert np.isclose(expected[key],actual[key],rtol=0,atol=1e-12),key


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,help='Separate audit destination; preserve historical verification')
    args = parser.parse_args()
    output=ROOT/'results/comparison/phase4'
    records={}
    for experiment in ('standard','unseen_attack'):
        data=StandardData(experiment)
        for name,names in HYBRIDS.items():
            directory=hybrid_dir(experiment,name)
            assert check_completion(directory)
            frozen=read_json(directory/'frozen_configuration.json')
            assert frozen['frozen_before_hybrid_test_scoring']
            assert frozen['frozen_at_utc'] < read_json(directory/'completion.json')['completed_at_utc']
            assert frozen['validation_record_ids_sha256']==data.split_hashes['validation']
            for component in names:
                assert frozen['component_completion_sha256'][component]==file_hash(individual_dir(experiment,component)/'completion.json')
            val_rows=read_json(directory/'validation_metrics.json')['optimized']
            table=pd.read_csv(directory/'validation_configurations.csv',float_precision='round_trip')
            ranked=table.sort_values(['f1_score','false_positive_rate','recall','configuration_id'],ascending=[False,True,False,True],kind='stable')
            assert ranked.iloc[0].configuration_id==frozen['selected_configuration']
            for split in ('validation','test'):
                pair=[pd.read_csv(individual_dir(experiment,n)/f'{split}_predictions.csv',float_precision='round_trip') for n in names]
                expected=data.metadata.iloc[data.indices[split]]
                for frame in pair:
                    assert frame.record_id.tolist()==expected.record_id.tolist()
                p,a=(frame.model_score.to_numpy() for frame in pair)
                if split=='validation':
                    assert fit_normalization(p,a)==frozen['normalization']
                for config_id,config in frozen['configurations'].items():
                    selected_metrics=[read_json(individual_dir(experiment,n)/'metrics.json') for n in names]
                    assert config['supervised_threshold']==selected_metrics[0]['selected_threshold']
                    assert config['anomaly_threshold']==selected_metrics[1]['selected_threshold']
                    scores=fusion_score(p,a,config)
                    assert_rule_equivalence(p,a,config,scores)
                    saved=pd.read_csv(directory/'configurations'/config_id/f'{split}_predictions.csv',float_precision='round_trip')
                    assert saved.record_id.tolist()==expected.record_id.tolist()
                    assert np.array_equal(saved.actual_binary_label,expected.binary_label)
                    assert saved.original_attack_category.tolist()==expected.original_label.tolist()
                    assert np.allclose(scores,saved.model_score,rtol=0,atol=1e-12)
                    assert np.array_equal(saved.predicted_binary_label,scores>=config['selected_threshold'])
                    metrics=binary_metrics(expected.binary_label,scores,config['selected_threshold'])
                    reported=read_json(directory/'configurations'/config_id/('metrics.json' if split=='test' else 'validation_metrics.json'))
                    compare_metrics(metrics,reported)
                    if split=='validation' and config['strategy']=='weighted':
                        threshold,_=select_threshold(expected.binary_label,scores,.5,True)
                        assert threshold==config['selected_threshold']
                    if config_id==frozen['selected_configuration']:
                        primary=pd.read_csv(directory/f'{split}_predictions.csv',float_precision='round_trip')
                        pd.testing.assert_frame_equal(primary,saved)
                        selected=read_json(directory/'metrics.json') if split=='test' else val_rows
                        compare_metrics(metrics,selected)
            metrics=read_json(directory/'metrics.json')
            assert metrics['inference_time_seconds']==float(np.median(metrics['inference_repetition_seconds']))
            assert metrics['fusion_configuration_time_seconds']==frozen['configuration_time_seconds']
            assert metrics['test_record_ids_sha256']==data.split_hashes['test']
            records[f'{experiment}/{name}']={'passed':True,'configurations_verified':5,
                'all_prediction_ids_scores_metrics_recomputed':True,'normalization_validation_only':True,
                'continuous_or_and_boundaries_verified':True,'selection_validation_only':True,
                'artifact_hashes_verified':True,'combined_inference_measured':True}
            print(f'PASS {experiment}/{name}: all 5 configurations, scores, thresholds, metrics, rule equivalence and artifact hashes',flush=True)
    selection=read_json(output/'final_model_selection.json')
    independently=selection_from_validation()
    for key in ('final_recommended_model','best_supervised_model','best_unsupervised_model','best_hybrid_model','candidates'):
        assert selection[key]==independently[key]
    comparison=pd.read_csv(output/'model_comparison.csv',float_precision='round_trip')
    assert comparison.model.tolist()==list(ORDER)
    unseen=pd.read_csv(output/'unseen_attack_comparison.csv',float_precision='round_trip')
    heldout=read_json(ROOT/'results/dataset/unseen_attack_protocol.json')['held_out_category']
    for name in ORDER:
        metrics=read_json(result_dir('standard',name)/'metrics.json')
        row=comparison.set_index('model').loc[name]
        for key in METRIC_KEYS:
            assert np.isclose(row[key],metrics[key],rtol=0,atol=1e-10),key
        frame=pd.read_csv(result_dir('unseen_attack',name)/'test_predictions.csv',float_precision='round_trip')
        held=frame.attack_category.eq(heldout);known=frame.actual_binary_label.eq(1)&~held
        row=unseen.set_index('model').loc[name]
        assert held.sum()==row.unseen_attack_records==10530
        assert frame.loc[held,'predicted_binary_label'].sum()==row.unseen_attacks_detected
        assert row.unseen_attacks_missed==row.unseen_attack_records-row.unseen_attacks_detected
        assert np.isclose(row.unseen_attack_recall,frame.loc[held,'predicted_binary_label'].mean())
        assert np.isclose(row.known_attack_recall,frame.loc[known,'predicted_binary_label'].mean())
    figures=list(output.glob('figures/*.png'))+list((ROOT/'results/hybrid').glob('*/*.png'))+list((ROOT/'results/unseen_attack').glob('*/*/*.png'))
    for path in figures:
        with Image.open(path) as image:
            assert all(abs(dpi-300)<.1 for dpi in image.info['dpi']),path
    audit={'hybrids':records,'seven_model_comparison_verified':True,'held_out_category':heldout,
        'unseen_counts_and_recalls_recomputed':True,'final_selection_recomputed_from_validation_only':True,
        'figures_300_dpi_verified':len(figures),'all_experiments_complete':True}
    destination = args.output or output/'phase4_verification.json'
    if args.output and destination.exists():
        raise FileExistsError('Audit output already exists; choose a new destination')
    write_json(destination,audit)
    print(f'PASS seven-model comparison, 10,530 held-out DDoS records per model, validation-only final selection and {len(figures)} 300-DPI figures.',flush=True)


if __name__=='__main__':
    main()
