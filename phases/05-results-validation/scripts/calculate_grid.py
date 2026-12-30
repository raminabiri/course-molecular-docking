"""Compute ligand bounding-box Vina grid without changing coordinates."""
import argparse
from pathlib import Path
import numpy as np


def compute_grid(coords, padding=5.0):
    arr = np.asarray(coords, dtype=float)
    if arr.ndim != 2 or arr.shape[1] != 3 or len(arr) == 0:
        raise ValueError("Coordinates must be nonempty Nx3")
    if not np.isfinite(arr).all() or not np.isfinite(padding) or padding <= 0:
        raise ValueError("Invalid coordinates/padding")
    lo, hi = arr.min(axis=0), arr.max(axis=0)
    return (lo + hi) / 2, hi - lo + 2 * padding


def pdb_heavy_atoms(path):
    rows = []
    models = set()
    altlocs = set()
    for line in Path(path).read_text().splitlines():
        if line.startswith("MODEL"):
            models.add(line[10:14].strip())
        if not line.startswith(("ATOM  ", "HETATM")):
            continue
        alt = line[16].strip()
        if alt:
            altlocs.add(alt)
        element = line[76:78].strip().upper()
        if not element:
            raise ValueError("Missing element; correct PDB format/element assignment first")
        if element in ("H", "D"):
            continue
        rows.append([float(line[30:38]), float(line[38:46]), float(line[46:54])])
    if len(models) > 1 or altlocs:
        raise ValueError("Select one model and resolve alternate conformations first")
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("pdb")
    parser.add_argument("--padding", type=float, default=5.0)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    center, size = compute_grid(pdb_heavy_atoms(args.pdb), args.padding)
    keys = ("x", "y", "z")
    content = "".join(f"center_{k} = {v:.3f}\n" for k,v in zip(keys,center))
    content += "".join(f"size_{k} = {v:.3f}\n" for k,v in zip(keys,size))
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    Path(args.output).write_text(content)
    print(content)


if __name__ == "__main__":
    main()
