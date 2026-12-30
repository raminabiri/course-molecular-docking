"""Receptor-frame direct heavy-atom RMSD with symmetry-aware RDKit matching.
Inputs MUST be on one coordinate frame and represent one compatible chemical graph.
Never ligand-align before this analysis.
"""
import argparse
import csv
from pathlib import Path
from rdkit import Chem
from rdkit.Chem import rdMolAlign


def read_one(path):
    mol = Chem.SDMolSupplier(str(path), removeHs=True)[0]
    if mol is None:
        raise ValueError("Invalid reference SDF")
    return mol


def run(reference_path, poses_path, output):
    reference = read_one(reference_path)
    signature = Chem.MolToSmiles(reference, isomericSmiles=True)
    rows = []
    supplier = Chem.SDMolSupplier(str(poses_path), removeHs=True)
    for index, pose in enumerate(supplier, start=1):
        item = dict(mode=index, direct_rmsd="", aligned_rmsd="", status="")
        try:
            if pose is None: raise ValueError("Invalid SDF pose")
            if Chem.MolToSmiles(pose, isomericSmiles=True) != signature:
                raise ValueError("Chemical graph/microstate mismatch")
            if pose.GetNumHeavyAtoms() != reference.GetNumHeavyAtoms():
                raise ValueError("Heavy-atom count mismatch")
            item["direct_rmsd"] = rdMolAlign.CalcRMS(pose, reference, maxMatches=100000)
            item["aligned_rmsd"] = rdMolAlign.GetBestRMS(Chem.Mol(pose), reference, maxMatches=100000)
            item["status"] = "SUCCESS"
        except (ValueError,RuntimeError) as exc:
            item["status"] = f"ERROR: {exc}"
        rows.append(item)
    Path(output).parent.mkdir(parents=True, exist_ok=True)
    with open(output,"w",newline="") as handle:
        writer=csv.DictWriter(handle,fieldnames=["mode","direct_rmsd","aligned_rmsd","status"])
        writer.writeheader(); writer.writerows(rows)
    return rows


def main():
    p=argparse.ArgumentParser()
    p.add_argument("reference"); p.add_argument("poses"); p.add_argument("--output",required=True)
    a=p.parse_args(); rows=run(a.reference,a.poses,a.output)
    print("Processed:",len(rows),"Successful:",sum(r["status"]=="SUCCESS" for r in rows))


if __name__=="__main__":main()
