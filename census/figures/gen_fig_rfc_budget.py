"""Draw the two RFC budget objectives from the exact all-pair replay (Matplotlib 3.11)."""
from pathlib import Path
import csv
from fractions import Fraction
from math import ceil
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE=Path(__file__).resolve().parent
source=HERE.parents[2]/"code/LWTR/experiments/rfc47_supplement_v1/results/rfc_curves.csv"
if len(sys.argv)>1:source=Path(sys.argv[1])
with source.open(newline='') as f:
    d={(r['editor'],r['policy'],int(r['k'])):r for r in csv.DictReader(f) if r['reference']=='reference'}
sizes={ed:int(d[ed,'random',0]['texts']) for ed in ('Qwen','GLM')}
assert sizes=={'Qwen':43,'GLM':48}
# Draw each nominal fraction at its left value and jump immediately to the next step.
fractions=sorted({Fraction(i,n) for n in sizes.values() for i in range(n+1)}|{Fraction(1,5)})
def series(rule,metric):
    return [sum(float(d[e,rule,ceil(n*x)][metric]) for e,n in sizes.items())/(2 if metric=='gain' else 1)
            for x in fractions]

plt.rcParams.update({'font.family':'serif','font.serif':['Times New Roman','STIXGeneral','DejaVu Serif'],
    'font.size':9.5,'axes.linewidth':0.65,'xtick.labelsize':8.5,'ytick.labelsize':8.5,
    'axes.spines.right':False,'axes.spines.top':False,'axes.edgecolor':'#4D555C',
    'axes.labelcolor':'#162837','text.color':'#162837','pdf.fonttype':42,'ps.fonttype':42})
styles=[('random','Random','#596575',(0,(4,2.2)),'o'),
        ('abstain','Abstentions first','#BB580C',(0,(1.3,1.5)),'s'),
        ('weight','Largest weight first','#006C72','-','D')]
fig,axs=plt.subplots(1,2,figsize=(6.7,2.45))
fig.subplots_adjust(left=.088,right=.978,bottom=.205,top=.81,wspace=.285)
x=[float(v)*100 for v in fractions]
for ax,(key,label,ticks,pad) in zip(axs,[('gain','Mean width removed (pp)',[0,45,90,135,180],6),
                                         ('errors','False passes found',[0,2,4,6,8],.3)]):
    ax.set_axisbelow(True)
    ax.grid(axis='y',color='#DAE0E4',linewidth=.55)
    ax.axvline(20,color='#9AADB5',lw=.8,ls=(0,(2,2)))
    for p,caption,color,ls,symbol in styles:
        yy=series(p,key)
        ax.step(x,yy,where='pre',color=color,lw=1.55 if p=='weight' else 1.2,ls=ls,label=caption,
                marker=symbol,markersize=4,markevery=[x.index(20)],clip_on=False,zorder=3)
    ax.set_xlim(0,100);ax.set_ylim(0,ticks[-1]+pad)
    ax.set_yticks(ticks);ax.set_xticks([0,20,40,60,80,100])
    ax.set_ylabel(label,labelpad=4);ax.set_xlabel('Budget per editor (%)',labelpad=2)
    ax.tick_params(length=2.8,width=.6,color='#758794')
fig.legend(*axs[0].get_legend_handles_labels(),ncol=3,frameon=False,loc='upper center',
           bbox_to_anchor=(.515,1.01),columnspacing=2,handlelength=2.7,fontsize=9.5)
fig.savefig(HERE/'rfc-budget.pdf',metadata={'Creator':'Matplotlib','CreationDate':None,'ModDate':None})
if len(sys.argv)>2:fig.savefig(sys.argv[2],dpi=300)
plt.close(fig)
