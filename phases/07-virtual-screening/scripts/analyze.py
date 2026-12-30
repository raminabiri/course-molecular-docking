"""Evaluate labeled, simulated scores. Lower score is better; tie-aware EF."""
import math
import pandas as pd
from sklearn.metrics import roc_auc_score, average_precision_score, roc_curve
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import sys
from pathlib import Path

def evaluate(frame, fraction):
    if not 0 < fraction <= 1:
        raise ValueError("invalid fraction")
    if frame.id.duplicated().any():
        raise ValueError("one row per compound required")
    if set(frame.active) != {0, 1} or not frame.score.map(math.isfinite).all():
        raise ValueError("both binary classes and finite scores required")
    ranked = frame.sort_values(["score", "id"])
    n = len(ranked)
    k = math.ceil(n * fraction)
    boundary = ranked.score.iloc[k-1]
    above = ranked[ranked.score < boundary]
    tied = ranked[ranked.score == boundary]
    hits = above.active.sum() + (k-len(above))*tied.active.mean()
    total = ranked.active.sum()
    precision = hits/k
    recall = hits/total
    specificity = 1-(k-hits)/(n-total)
    return dict(n=n, k=k, expected_hits=float(hits),
                ef=float(precision/(total/n)), precision=float(precision),
                recall=float(recall), specificity=float(specificity),
                auc=float(roc_auc_score(ranked.active, -ranked.score)),
                average_precision=float(average_precision_score(ranked.active, -ranked.score)))

def main(source, output):
    frame = pd.read_csv(source)
    print(evaluate(frame, 0.2))
    path = Path(output)
    path.mkdir(parents=True, exist_ok=True)
    frame.sort_values(["score","id"]).to_csv(path/"ranked.csv", index=False)
    fpr, tpr, _ = roc_curve(frame.active, -frame.score)
    fig, ax = plt.subplots()
    ax.step(fpr, tpr, where="post", label="Simulated benchmark")
    ax.plot([0,1],[0,1],"--", label="Random")
    ax.set(xlabel="False positive rate", ylabel="True positive rate", title="Educational ROC (simulated data)")
    ax.legend()
    fig.savefig(path/"roc.png", dpi=150)
    plt.close(fig)

if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: analyze.py scores.csv output_dir")
    main(*sys.argv[1:])
