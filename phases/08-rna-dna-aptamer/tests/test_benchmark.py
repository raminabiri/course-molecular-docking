import pandas as pd
from scripts.benchmark_summary import summarize


def test_run_grouping(tmp_path):
    inp = tmp_path / "poses.csv"
    out = tmp_path / "runs.csv"
    pd.DataFrame([
        dict(engine="vina", site="A", receptor_model="R1", ligand_state="L1", seed=42, rank=1, rmsd_A=4.0, contact_f1=0.2),
        dict(engine="vina", site="A", receptor_model="R1", ligand_state="L1", seed=42, rank=2, rmsd_A=1.2, contact_f1=0.7),
        dict(engine="vina", site="A", receptor_model="R1", ligand_state="L1", seed=101, rank=1, rmsd_A=1.7, contact_f1=0.8),
    ]).to_csv(inp, index=False)
    res = summarize(inp, out)
    assert len(res) == 2
    first = res.loc[res.seed == 42].iloc[0]
    assert bool(first.top1_success) is False
    assert bool(first.sampling_success) is True
    assert first.best_pose_rank == 2
