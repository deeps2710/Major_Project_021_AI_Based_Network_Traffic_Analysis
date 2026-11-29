"""Redraw all Phase 4 figures using saved compact tables; no training/data/model access."""
from src.paths import ROOT
from src.models.individual import MODELS
from src.models.hybrid import HYBRIDS
from src.evaluation.individual_plots import generate_model_figures
from src.evaluation.phase4_plots import fusion_figures,comparison_figures
from src.evaluation.phase4_artifacts import hybrid_dir,individual_dir


def main():
    for name in MODELS:
        generate_model_figures(individual_dir('unseen_attack',name))
    for experiment in ('standard','unseen_attack'):
        for name in HYBRIDS:
            directory=hybrid_dir(experiment,name)
            generate_model_figures(directory);fusion_figures(directory)
    comparison_figures(ROOT/'results/comparison/phase4')
    print('Regenerated Phase 4 images from persisted numerical tables; no experiments rerun.')


if __name__=='__main__':
    main()
