"""Plot the competing length and silhouette outcomes in the curl-generator control."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def draw(data, output):
    fig, ax = plt.subplots(figsize=(3.5,1.9), layout="constrained")
    styles = [("big_wavy1","#176c70","Long to short","o"),("short_curly1","#85512b","Short to long","s")]
    for name, color, label, marker in styles:
        measurements = data["runs"][name]["controlled"]
        values = [measurements[k]["post_projection_and_trim"] for k in ("integrated","centered")]
        x = [v["mean_abs_length_mm"] for v in values]
        y = [v["mean_iou"] for v in values]
        ax.plot(x,y,color=color,alpha=.7,lw=1.3)
        ax.scatter(x[0],y[0],s=32,marker=marker,facecolor="white",edgecolor=color,zorder=3)
        ax.scatter(x[1],y[1],s=32,marker=marker,facecolor=color,edgecolor=color,zorder=3)
        ax.annotate(label, (x[1],y[1]), xytext=(-3,7), textcoords="offset points",
                    ha="right",size=8,color=color)
    ax.set(xlim=(-.1,5.6),ylim=(.35,.88), xlabel="Mean absolute arc-length error (mm)", ylabel="Three-view IoU",
           xticks=range(6), yticks=[.4,.5,.6,.7,.8])
    ax.tick_params(labelsize=8, length=2.5)
    ax.xaxis.label.set_size(8.2)
    ax.yaxis.label.set_size(8.2)
    ax.grid(axis="y",lw=.45,color="#d1d6d6")
    for edge in ("top","right"):
        ax.spines[edge].set_visible(False)
    fig.savefig(output,metadata={"Creator":"Matplotlib"})
    plt.close(fig)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data",type=Path,required=True)
    parser.add_argument("--out",type=Path,required=True)
    args=parser.parse_args()
    draw(json.loads(args.data.read_text()),args.out)
