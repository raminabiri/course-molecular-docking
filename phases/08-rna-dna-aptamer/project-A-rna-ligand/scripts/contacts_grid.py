"""Heavy-atom ligand–RNA contacts and per-ligand bounding grid. Requires Biopython and SciPy."""
from pathlib import Path
import argparse
import csv
import numpy as np
from scipy.spatial.distance import cdist
from Bio.PDB import MMCIFParser

RNA = {"A", "C", "G", "U", "CBV"}


def heavy_xyz(residue):
    return np.array([a.coord for a in residue.get_atoms()
                     if a.element.upper() not in {"H", "D"}], dtype=float).reshape(-1, 3)


def analyze(source: Path, contacts_out: Path, grids_out: Path, margin: float = 5.0):
    if margin <= 0:
        raise ValueError("margin must be positive")
    model = MMCIFParser(QUIET=True).get_structure("pdb", str(source))[0]
    ligands = [r for r in model.get_residues() if r.resname == "NMN"]
    rna = [r for r in model.get_residues() if r.resname in RNA]
    if not ligands:
        raise RuntimeError("No NMN ligand detected; inspect mmCIF identifiers")
    contact_rows, grid_rows = [], []
    for ligand in ligands:
        xyz = heavy_xyz(ligand)
        if not len(xyz):
            raise RuntimeError("NMN without coordinates")
        label = f"{ligand.get_parent().id}:{ligand.id[1]}:{ligand.id[2].strip()}"
        low, high = xyz.min(0), xyz.max(0)
        center, size = (low + high) / 2.0, high - low + 2 * margin
        grid_rows.append({"ligand": label, **{f"center_{axis}": float(center[i]) for i, axis in enumerate("xyz")},
                          **{f"size_{axis}": float(size[i]) for i, axis in enumerate("xyz")}})
        for residue in rna:
            rxyz = heavy_xyz(residue)
            if len(rxyz):
                distance = float(cdist(xyz, rxyz).min())
                if distance <= 5.0:
                    contact_rows.append({"ligand": label, "rna_chain": residue.get_parent().id,
                                         "rna_resname": residue.resname, "rna_residue": residue.id[1],
                                         "minimum_distance_A": distance})
    for path, rows, columns in [
        (contacts_out, contact_rows, ("ligand", "rna_chain", "rna_resname", "rna_residue", "minimum_distance_A")),
        (grids_out, grid_rows, ("ligand", "center_x", "center_y", "center_z", "size_x", "size_y", "size_z"))
    ]:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=columns)
            writer.writeheader()
            writer.writerows(rows)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", type=Path, default=Path("01_raw/8HB1.cif"))
    ap.add_argument("--margin", type=float, default=5.0)
    args = ap.parse_args()
    analyze(args.input, Path("05_binding_sites/contacts.csv"),
            Path("05_binding_sites/grid_boxes.csv"), args.margin)
