"""Summarize validated docking rows by runs; poses within a run are not biological replicates."""
from pathlib import Path
import argparse
import pandas as pd

COLS = ["engine", "site", "receptor_model", "ligand_state", "seed"]


def summarize(source: Path, output: Path, threshold: float = 2.0):
    df = pd.read_csv(source)
    required = set(COLS + ["rank", "rmsd_A", "contact_f1"])
    absent = required - set(df.columns)
    if absent:
        raise ValueError(f"Missing required columns: {sorted(absent)}")
    if df.empty or df[list(required)].isna().any().any():
        raise ValueError("Missing values or empty input")
    rows = []
    for keys, group in df.groupby(COLS, dropna=False):
        ranks = group.sort_values("rank")
        rows.append(dict(zip(COLS, keys)) | {
            "n_poses": len(ranks),
            "top1_rmsd": float(ranks.iloc[0].rmsd_A),
            "top5_min_rmsd": float(ranks.head(5).rmsd_A.min()),
            "minimum_rmsd": float(ranks.rmsd_A.min()),
            "best_pose_rank": int(ranks.loc[ranks.rmsd_A.idxmin(), "rank"]),
            "top1_contact_f1": float(ranks.iloc[0].contact_f1),
            "top1_success": bool(ranks.iloc[0].rmsd_A <= threshold),
            "sampling_success": bool(ranks.rmsd_A.min() <= threshold),
        })
    out = pd.DataFrame(rows).sort_values(COLS)
    output.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(output, index=False)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--threshold", type=float, default=2.0)
    a = ap.parse_args()
    print(summarize(a.input, a.output, a.threshold).to_string(index=False))
