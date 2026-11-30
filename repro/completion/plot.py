"""Plot empirical CDFs saved by evaluate.py; no synthetic inputs."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.ticker import FixedLocator, FixedFormatter, NullLocator
from matplotlib.transforms import blended_transform_factory
import numpy as np


def draw(results, output):
    records = json.loads((results / 'distributions.json').read_text())
    hold = json.loads((results / 'holdout.json').read_text())
    full = json.loads((results / 'full.json').read_text())
    thresholds = np.asarray(records['thresholds_mm'])
    colors = {'blue': '#176A89', 'orange': '#B55124', 'grey': '#5E6976'}
    plt.rcParams.update({'font.family':'DejaVu Sans', 'font.size':9.1, 'pdf.fonttype':42,
                         'axes.spines.top':False, 'axes.spines.right':False,
                         'axes.linewidth':0.65, 'axes.labelcolor':'#28333B',
                         'xtick.color':'#27343B', 'ytick.color':'#27343B'})
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.64), sharey=True)
    fig.subplots_adjust(left=.081, right=.989, bottom=.213, top=.78, wspace=.17)
    panels = [
        ('(a)  Predicting the withheld fit',
         f"{hold['test_points']:,} vertices on {hold['test_curves']:,} paired curves",
         'Distance to archived fit (mm)',
         [('affine_only','Affine only',colors['grey'],'--'),
          ('affine_plus_nearest_residual','1-neighbor residual',colors['orange'],':'),
          ('affine_plus_residual','4-neighbor residual',colors['blue'],'-')]),
        ('(b)  Distance to available support',
         f"{hold['test_points']:,} withheld / {full['added_points']:,} omitted vertices",
         'Distance to nearest fitted source vertex (mm)',
         [('heldout_support','Withheld fitted curves',colors['blue'],'-'),
          ('omitted_support','Originally omitted fragments',colors['orange'],'--')])
    ]
    for ax, (title, subtitle, xlabel, series) in zip(axes, panels):
        ax.set_axisbelow(True)
        ax.grid(axis='y', linewidth=.5, color='#DDE0E2')
        for key, name, col, style in series:
            rec = records[key]
            assert rec['max_mm'] <= thresholds[-1]
            counts = np.asarray(rec['cumulative_counts'])
            assert counts[-1] == rec['vertices'] and np.all(np.diff(counts)>=0)
            ax.plot(thresholds, 100*counts/rec['vertices'], label=name, color=col, ls=style, lw=1.75)
        ax.text(0,1.30,title, transform=ax.transAxes, fontsize=10.1, fontweight='semibold',
                va='top', color='#1D2732')
        ax.text(0,1.145,subtitle, transform=ax.transAxes, fontsize=8.0, va='top', color='#45535F')
        ax.set_xscale('symlog', linthresh=.3, linscale=.7)
        ticks = [0,.3,1,3,10,30,100]
        ax.xaxis.set_major_locator(FixedLocator(ticks))
        ax.xaxis.set_major_formatter(FixedFormatter(['0','0.3','1','3','10','30','100']))
        ax.xaxis.set_minor_locator(NullLocator())
        ax.set_xlim(0,110)
        ax.set_ylim(0,101.5)
        ax.set_yticks([0,25,50,75,100])
        ax.set_xlabel(xlabel, fontsize=8.7)
        ax.spines[['left','bottom']].set_color('#96A2AB')
        ax.tick_params(length=2.3, pad=2.5, labelsize=8.3)
        ax.legend(loc='lower right', fontsize=7.7, handlelength=2.2, frameon=False,
                  borderaxespad=.15, labelcolor='#26343C')
    axes[0].set_ylabel('Cumulative vertices (%)', fontsize=8.7)
    fig.savefig(output)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--results', required=True, type=Path)
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args()
    draw(args.results, args.out)
