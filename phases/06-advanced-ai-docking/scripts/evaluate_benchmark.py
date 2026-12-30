#!/usr/bin/env python3
"""Phase 06: evaluate ranked docking poses against a full run manifest.

Input:
 manifest.csv: run_id,target,engine,protocol,replicate,status
 validation/all_poses.csv: run_id,rank,rmsd_A,pb_valid
Every planned run stays in the denominator of the overall success rate.
No synthetic benchmark data are bundled.
"""
from pathlib import Path
import argparse
import pandas as pd

def analyze(manifest_path: Path, poses_path: Path, output_dir: Path) -> pd.DataFrame:
    manifest = pd.read_csv(manifest_path, dtype={"run_id": str})
    poses = pd.read_csv(poses_path, dtype={"run_id": str})
    required_manifest = {"run_id", "target", "engine", "protocol", "replicate", "status"}
    required_poses = {"run_id", "rank", "rmsd_A", "pb_valid"}
    if required_manifest - set(manifest):
        raise ValueError(f"Missing manifest columns: {required_manifest-set(manifest)}")
    if required_poses - set(poses):
        raise ValueError(f"Missing pose columns: {required_poses-set(poses)}")
    if manifest["run_id"].isna().any() or not manifest["run_id"].is_unique:
        raise ValueError("Manifest run_id must be non-null and unique")
    if poses[["run_id", "rank"]].isna().any().any() or poses.duplicated(["run_id", "rank"]).any():
        raise ValueError("Missing/duplicate pose ranks")
    if set(poses["run_id"]) - set(manifest["run_id"]):
        raise ValueError("Pose table includes unknown run_id")
    poses["rank"] = pd.to_numeric(poses["rank"], errors="raise")
    poses["rmsd_A"] = pd.to_numeric(poses["rmsd_A"], errors="coerce")
    if not poses["rank"].ge(1).all():
        raise ValueError("All ranks must be >= 1")
    mapped = poses["pb_valid"].astype(str).str.strip().str.lower().map({"true": True, "false": False, "1": True, "0": False})
    if mapped.isna().any():
        raise ValueError("Invalid or missing pb_valid; do not silently count unvalidated poses as valid")
    poses["pb_valid"] = mapped.astype(bool)
    poses["rmsd_success"] = poses["rmsd_A"].le(2.0) & poses["rmsd_A"].notna()
    poses["joint_success"] = poses["rmsd_success"] & poses["pb_valid"]
    rows = []
    for run_id, group in poses.groupby("run_id", sort=False):
        group = group.sort_values("rank")
        first = group.loc[group["rank"] == 1]
        if len(first) != 1:
            raise ValueError(f"Rank 1 missing for run {run_id}")
        top5 = group.loc[group["rank"] <= 5]
        rows.append({
            "run_id": run_id,
            "has_output": True,
            "top1_rmsd_A": first["rmsd_A"].iloc[0],
            "best_rmsd_A": group["rmsd_A"].min(),
            "top1_success": bool(first["rmsd_success"].iloc[0]),
            "top5_success": bool(top5["rmsd_success"].any()),
            "top1_joint_success": bool(first["joint_success"].iloc[0]),
            "top5_joint_success": bool(top5["joint_success"].any()),
            "n_poses": len(group)
        })
    by_run = manifest.merge(pd.DataFrame(rows) if rows else pd.DataFrame(columns=["run_id"]), on="run_id", how="left")
    by_run["has_output"] = by_run["has_output"].fillna(False).astype(bool)
    for col in ("top1_success", "top5_success", "top1_joint_success", "top5_joint_success"):
        by_run[col] = by_run[col].fillna(False).astype(bool)
    by_run["overall_success"] = by_run["top1_joint_success"]
    # A completed run with missing output is a failure; a crashed run with output is flagged as inconsistent.
    bad_status = by_run.loc[by_run["has_output"] & by_run["status"].isin(["pending", "failed", "timeout"])]
    if not bad_status.empty:
        raise ValueError(f"Output present for inconsistent run status: {bad_status['run_id'].tolist()}")
    summary = by_run.groupby(["protocol", "target", "engine"], dropna=False).agg(
        planned_runs=("run_id", "size"),
        runs_with_output=("has_output", "sum"),
        successful_runs=("overall_success", "sum"),
        overall_success_rate=("overall_success", "mean"),
        median_top1_rmsd_A=("top1_rmsd_A", "median"),
        median_best_rmsd_A=("best_rmsd_A", "median"),
    ).reset_index()
    summary["conditional_success_rate"] = summary["successful_runs"] / summary["runs_with_output"].replace(0, float("nan"))
    output_dir.mkdir(parents=True, exist_ok=True)
    by_run.to_csv(output_dir / "run_metrics.csv", index=False)
    summary.to_csv(output_dir / "benchmark_summary.csv", index=False)
    return summary

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", type=Path, default=Path("manifest.csv"))
    parser.add_argument("--poses", type=Path, default=Path("validation/all_poses.csv"))
    parser.add_argument("--out", type=Path, default=Path("statistics"))
    args = parser.parse_args()
    print(analyze(args.manifest, args.poses, args.out).to_string(index=False))

if __name__ == "__main__":
    main()
