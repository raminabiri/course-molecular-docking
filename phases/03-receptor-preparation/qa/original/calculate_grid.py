from pathlib import Path

import numpy as np
import pandas as pd

from Bio.PDB.MMCIF2Dict import MMCIF2Dict

ROOT = (
    Path.home()
    / "MolecularDockingMaster"
    / "Phase3"
)

source = ROOT / "01_OriginalStructure" / "6XG5.cif"

out = ROOT / "06_Grid"
out.mkdir(parents=True, exist_ok=True)

cif = MMCIF2Dict(str(source))

df = pd.DataFrame({
    "residue": cif["_atom_site.label_comp_id"],
    "element": cif["_atom_site.type_symbol"],
    "chain": cif["_atom_site.label_asym_id"],
    "resi": cif["_atom_site.auth_seq_id"],
    "icode": cif["_atom_site.pdbx_PDB_ins_code"],
    "model": cif["_atom_site.pdbx_PDB_model_num"],
    "altloc": cif["_atom_site.label_alt_id"],
    "x": cif["_atom_site.Cartn_x"],
    "y": cif["_atom_site.Cartn_y"],
    "z": cif["_atom_site.Cartn_z"]
})

ligand = df[
    (df["residue"] == "TOP")
    &
    (~df["element"].str.upper().isin(["H", "D"]))
].copy()

if ligand.empty:
    raise ValueError("TOP not found")

instances = ligand[
    ["chain", "resi", "icode", "model"]
].drop_duplicates()

if len(instances) != 1:
    raise ValueError(
        "Select one ligand instance first"
    )

if (~ligand["altloc"].isin([".", "?"])).any():
    raise ValueError(
        "Resolve alternate ligand conformations first"
    )

xyz = ligand[
    ["x", "y", "z"]
].astype(float).to_numpy()

centroid = xyz.mean(axis=0)

minimum = xyz.min(axis=0)
maximum = xyz.max(axis=0)

bbox_center = (minimum + maximum) / 2

span = maximum - minimum

margin = 5.0

size = span + 2 * margin

print("Heavy atoms:", len(xyz))

print("Geometric centroid:", centroid)
print("Bounding-box center:", bbox_center)
print("Ligand dimensions:", span)
print("Grid dimensions:", size)
print("Grid volume:", np.prod(size))

config = (
    f"center_x = {bbox_center[0]:.3f}\n"
    f"center_y = {bbox_center[1]:.3f}\n"
    f"center_z = {bbox_center[2]:.3f}\n"
    f"size_x = {size[0]:.3f}\n"
    f"size_y = {size[1]:.3f}\n"
    f"size_z = {size[2]:.3f}\n"
)

(out / "grid_config.txt").write_text(config)

print("\nVINA GRID CONFIGURATION\n")
print(config)
