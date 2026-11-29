"""Phase 4 plots regenerated from persisted numerical evidence, never fitting."""
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
from src.evaluation.individual_plots import save, style


def fusion_figures(directory):
    style()
    val=pd.read_csv(directory/'validation_configurations.csv')
    test=pd.read_csv(directory/'test_configurations.csv')
    fig,ax=plt.subplots(figsize=(10,5),constrained_layout=True)
    x=np.arange(len(val))
    for shift,values,label,color in ((-.2,val.f1_score,'Validation F1','#35698b'),(0,test.f1_score,'Test F1','#48857c'),(.2,test.false_positive_rate,'Test FPR','#a85252')):
        bars=ax.bar(x+shift,values,.19,label=label,color=color)
        ax.bar_label(bars,labels=[f'{v:.1%}' for v in values],padding=3,fontsize=8)
    ax.set(xticks=x,xticklabels=val.configuration_id,ylim=(0,1.18),ylabel='Metric value',title='All fusion configurations (selection uses validation only)')
    ax.yaxis.set_major_formatter(PercentFormatter(1));ax.legend(ncol=3,loc='upper center')
    save(fig,directory/'fusion_strategy_comparison.png')
    fig,ax=plt.subplots(figsize=(9,5),constrained_layout=True)
    for config_id,color in zip(('weighted_025','weighted_050','weighted_075'),('#35698b','#48857c','#a85252')):
        table=pd.read_csv(directory/'configurations'/config_id/'threshold_analysis.csv')
        ax.plot(table.threshold,table.f1_score,label=f'Supervised weight {config_id[-3:]} / 100',color=color)
        chosen=table[table.selected]
        ax.scatter(chosen.threshold,chosen.f1_score,color=color,s=35)
    ax.set(xlabel='Weighted threat-score threshold',ylabel='Validation F1',ylim=(0,1.04),title='Validation-only weight and threshold search')
    ax.yaxis.set_major_formatter(PercentFormatter(1));ax.legend(loc='best')
    save(fig,directory/'weight_threshold_comparison.png')


def comparison_figures(directory):
    from scripts.compare_phase4 import ORDER, result_dir
    style()
    table=pd.read_csv(directory/'model_comparison.csv')
    unseen=pd.read_csv(directory/'unseen_attack_comparison.csv')
    attack=pd.read_csv(directory/'attack_wise_performance.csv')
    short=['RF','XGBoost','IF','Autoencoder','RF + IF','XGB + IF','RF + AE']
    colors=['#35698b','#48857c','#a85252','#aa8136','#6d6693','#557f9a','#a36e89']
    figures=directory/'figures';figures.mkdir(exist_ok=True)

    def bars(key,title,filename,percent=True,source=table):
        fig,ax=plt.subplots(figsize=(10,5.5),constrained_layout=True)
        values=source[key]
        patches=ax.bar(short,values,color=colors,width=.65)
        labels=[f'{v:.2%}' if percent else f'{v:.4f}s' for v in values]
        ax.bar_label(patches,labels=labels,padding=4,fontsize=9)
        ax.set(ylim=(0,max(values.max()*1.22,.01)),title=title,ylabel='Fraction' if percent else 'Seconds')
        if percent:ax.yaxis.set_major_formatter(PercentFormatter(1))
        save(fig,figures/filename)

    bars('accuracy','Standard test accuracy','accuracy_comparison.png')
    bars('false_positive_rate','Standard benign-traffic false positive rate','false_positive_rate_comparison.png')
    bars('false_negative_rate','Standard attack false negative rate','false_negative_rate_comparison.png')
    bars('inference_time_seconds','Full standard-test inference (components plus fusion for hybrids)','inference_time_comparison.png',False)
    fig,ax=plt.subplots(figsize=(11,5.5),constrained_layout=True)
    x=np.arange(len(table))
    for offset,key,color in ((-.22,'precision','#35698b'),(0,'recall','#48857c'),(.22,'f1_score','#aa8136')):
        patches=ax.bar(x+offset,table[key],.21,label=key.replace('_',' ').title(),color=color)
        ax.bar_label(patches,labels=[f'{v:.1%}' for v in table[key]],padding=3,fontsize=7)
    ax.set(xticks=x,xticklabels=short,ylim=(0,1.18),title='Individual versus hybrid standard-test performance',ylabel='Metric value')
    ax.yaxis.set_major_formatter(PercentFormatter(1));ax.legend(ncol=3,loc='upper center')
    save(fig,figures/'precision_recall_f1_comparison.png')
    fig,ax=plt.subplots(figsize=(11,5.5),constrained_layout=True)
    component=table.total_component_fit_plus_configuration_seconds-table.fusion_configuration_time_seconds
    ax.bar(short,component,color='#35698b',label='Component training (reused by hybrids)')
    ax.bar(short,table.fusion_configuration_time_seconds,bottom=component,color='#aa8136',label='Incremental fusion configuration')
    ax.set(ylabel='Seconds',title='Training and fusion configuration cost (component cost is not repeated)',ylim=(0,table.total_component_fit_plus_configuration_seconds.max()*1.3))
    ax.legend(loc='upper left',fontsize=9)
    save(fig,figures/'training_cost_comparison.png')
    for kind in ('roc','precision_recall'):
        fig,ax=plt.subplots(figsize=(9,6),constrained_layout=True)
        for name,label,color,(_,row) in zip(ORDER,short,colors,table.iterrows()):
            values=pd.read_csv(result_dir('standard',name)/f'{kind}_curve_data.csv')
            if kind=='roc':
                ax.plot(values.false_positive_rate,values.true_positive_rate,label=f'{label}: AUC {row.roc_auc:.2%}',color=color)
            else:
                ax.step(values.recall,values.precision,where='post',label=f'{label}: AP {row.average_precision:.2%}',color=color)
        if kind=='roc':ax.plot([0,1],[0,1],'--',color='gray',linewidth=1)
        else:ax.axhline((table.true_positives.iloc[0]+table.false_negatives.iloc[0])/table.num_test_records.iloc[0],linestyle='--',color='gray',linewidth=1)
        ax.set(xlim=(0,1),ylim=(0,1.02),xlabel='False positive rate' if kind=='roc' else 'Recall',ylabel='Recall' if kind=='roc' else 'Precision',
               title='Seven-model standard ROC comparison' if kind=='roc' else 'Seven-model precision-recall comparison (average precision)')
        ax.xaxis.set_major_formatter(PercentFormatter(1));ax.yaxis.set_major_formatter(PercentFormatter(1))
        ax.legend(loc='lower right' if kind=='roc' else 'lower left',fontsize=8,ncol=2)
        save(fig,figures/f'combined_{kind}_curves.png')
    fig,axes=plt.subplots(2,4,figsize=(15,8),constrained_layout=True)
    for ax,(_,row),label in zip(axes.flat,table.iterrows(),short):
        matrix=np.array([[row.true_negatives,row.false_positives],[row.false_negatives,row.true_positives]],dtype=int)
        ax.imshow(matrix,cmap='Blues',vmin=0,vmax=table.true_negatives.max())
        for (i,j),value in np.ndenumerate(matrix):
            ax.text(j,i,f'{value:,}',ha='center',va='center',color='white' if value>table.true_negatives.max()/2 else 'black')
        ax.set(xticks=[0,1],yticks=[0,1],xticklabels=['BENIGN','ATTACK'],yticklabels=['BENIGN','ATTACK'],title=label,xlabel='Predicted',ylabel='Actual')
    axes.flat[-1].axis('off');fig.suptitle('Confusion matrices on identical standard test records')
    save(fig,figures/'confusion_matrix_comparison.png')
    part=attack[(attack.experiment=='standard')&(attack.attack_category!='BENIGN')]
    pivot=part.pivot(index='attack_category',columns='model',values='detection_recall')[list(ORDER)]
    supports=part.groupby('attack_category').records.first()
    fig,ax=plt.subplots(figsize=(12,8),constrained_layout=True)
    im=ax.imshow(pivot.to_numpy(),vmin=0,vmax=1,cmap='Blues',aspect='auto')
    ax.set(xticks=np.arange(7),xticklabels=short,yticks=np.arange(len(pivot)),
        yticklabels=[f'{cat} (n={supports[cat]})' for cat in pivot.index],title='Attack category detection recall (standard test; supports shown)')
    for (i,j),value in np.ndenumerate(pivot.to_numpy()):
        ax.text(j,i,f'{value:.1%}',ha='center',va='center',fontsize=8,color='white' if value>.6 else 'black')
    fig.colorbar(im,ax=ax,format=PercentFormatter(1),label='Attack recall')
    save(fig,figures/'attack_category_recall.png')
    bars('unseen_attack_recall','Held-out DDoS category detection recall','unseen_attack_recall_comparison.png',source=unseen)
    fig,ax=plt.subplots(figsize=(11,5.5),constrained_layout=True)
    for offset,key,color,label in ((-.18,'known_attack_recall','#35698b','Known attacks'),(.18,'unseen_attack_recall','#aa8136','Held-out DDoS')):
        patches=ax.bar(x+offset,unseen[key],.35,label=label,color=color)
        ax.bar_label(patches,labels=[f'{v:.1%}' for v in unseen[key]],padding=3,fontsize=8)
    ax.set(xticks=x,xticklabels=short,ylim=(0,1.18),ylabel='Recall',title='Known versus held-out category attack recall')
    ax.yaxis.set_major_formatter(PercentFormatter(1));ax.legend(loc='upper center',ncol=2)
    save(fig,figures/'known_vs_unseen_recall.png')
    fig,ax=plt.subplots(figsize=(9,6),constrained_layout=True)
    for (_,row),label,color,marker in zip(unseen.iterrows(),short,colors,['o','s','^','D','v','P','X']):
        ax.scatter(row.false_positive_rate,row.unseen_attack_recall,color=color,s=75,marker=marker,label=label)
    ax.set_xscale('log')
    ax.set(xlabel='Benign false positive rate (log scale)',ylabel='Held-out DDoS recall',title='Held-out attack recall versus false-positive cost',
        xlim=(min(unseen.false_positive_rate)*.7,max(unseen.false_positive_rate)*1.5),ylim=(0,1.05))
    ax.xaxis.set_major_formatter(PercentFormatter(1));ax.yaxis.set_major_formatter(PercentFormatter(1))
    ax.legend(loc='upper right',fontsize=9,ncol=2)
    save(fig,figures/'unseen_recall_vs_false_positive_rate.png')
