from pathlib import Path

import numpy as np
import pandas as pd

from Bio.PDB.MMCIF2Dict import MMCIF2Dict
from scipy.spatial.distance import cdist

ROOT = Path.home() / "MolecularDockingMaster" / "Phase3"

SOURCE = ROOT / "01_OriginalStructure" / "6XG5.cif"
OUT = ROOT / "02_StructuralAnalysis"

OUT.mkdir(parents=True, exist_ok=True)

cif = MMCIF2Dict(str(SOURCE))

fields = {
    "model": "pdbx_PDB_model_num",
    "entity": "label_entity_id",
    "label_chain": "label_asym_id",
    "auth_chain": "auth_asym_id",
    "residue": "label_comp_id",
    "resi": "auth_seq_id",
    "icode": "pdbx_PDB_ins_code",
    "atom": "label_atom_id",
    "element": "type_symbol",
    "altloc": "label_alt_id",
    "x": "Cartn_x",
    "y": "Cartn_y",
    "z": "Cartn_z",
    "occupancy": "occupancy",
    "bfactor": "B_iso_or_equiv"
}

data = {}

for name, field in fields.items():
    data[name] = cif["_atom_site." + field]

df = pd.DataFrame(data)

numeric = [
    "x", "y", "z",
    "occupancy", "bfactor"
]

for col in numeric:
    df[col] = pd.to_numeric(
        df[col],
        errors="raise"
    )

# بررسی تعداد مدل‌ها

models = df["model"].unique()

if len(models) != 1:
    raise ValueError(
        f"Multiple models detected: {models}"
    )

# انتخاب اتم‌های سنگین

df = df[
    ~df["element"].str.upper().isin(["H", "D"])
].copy()

# شناسایی Entity پروتئینی

protein_entities = {
    entity
    for entity, polymer_type in zip(
        cif["_entity_poly.entity_id"],
        cif["_entity_poly.type"]
    )
    if polymer_type.startswith("polypeptide")
}

protein = df[
    df["entity"].isin(protein_entities)
].copy()

ligand = df[
    df["residue"] == "TOP"
].copy()

if protein.empty:
    raise ValueError("Protein not found")

if ligand.empty:
    raise ValueError("Trimethoprim not found")

# بررسی تعداد نمونه‌های لیگاند

ligand_instances = ligand[
    ["label_chain", "resi", "icode"]
].drop_duplicates()

if len(ligand_instances) != 1:
    raise ValueError(
        "Multiple ligand instances detected"
    )

# جلوگیری از ترکیب حالت‌های فضایی لیگاند

if (~ligand["altloc"].isin([".", "?"])).any():
    raise ValueError(
        "Ligand alternate conformations "
        "require manual selection"
    )

ligand_xyz = ligand[
    ["x", "y", "z"]
].to_numpy()

# محاسبه فاصله اتم‌ها از لیگاند

df["distance_to_ligand"] = cdist(
    df[["x", "y", "z"]].to_numpy(),
    ligand_xyz
).min(axis=1)

protein = df[
    df["entity"].isin(protein_entities)
].copy()

# خلاصه اطلاعات Residueهای پروتئینی

keys = [
    "label_chain",
    "auth_chain",
    "residue",
    "resi",
    "icode"
]

residue_report = (
    protein.groupby(keys, dropna=False)
    .agg(
        min_distance=(
            "distance_to_ligand", "min"
        ),
        mean_bfactor=("bfactor", "mean"),
        min_occupancy=("occupancy", "min"),
        atom_records=("atom", "count")
    )
    .reset_index()
    .sort_values("min_distance")
)

pocket = residue_report[
    residue_report["min_distance"] <= 6.0
]

pocket.to_csv(
    OUT / "binding_pocket_residues.csv",
    index=False
)

# بررسی اجزای غیرپروتئینی

nonprotein = df[
    ~df["entity"].isin(protein_entities)
].copy()

component_report = (
    nonprotein.groupby(keys, dropna=False)
    .agg(
        min_distance=(
            "distance_to_ligand", "min"
        ),
        mean_bfactor=("bfactor", "mean"),
        min_occupancy=("occupancy", "min"),
        atom_records=("atom", "count")
    )
    .reset_index()
    .sort_values("min_distance")
)

component_report.to_csv(
    OUT / "nonprotein_components.csv",
    index=False
)

# بررسی آب‌ها

waters = df[
    df["residue"] == "HOH"
].copy()

if not waters.empty:

    waters["distance_to_protein"] = cdist(
        waters[["x", "y", "z"]].to_numpy(),
        protein[["x", "y", "z"]].to_numpy()
    ).min(axis=1)

    waters["bridge_candidate"] = (
        (waters["distance_to_ligand"] <= 3.5)
        &
        (waters["distance_to_protein"] <= 3.5)
    )

    waters.sort_values(
        "distance_to_ligand"
    ).to_csv(
        OUT / "water_analysis.csv",
        index=False
    )

# ثبت حالت‌های فضایی جایگزین

alternate = df[
    ~df["altloc"].isin([".", "?"])
]

alternate.to_csv(
    OUT / "alternate_locations.csv",
    index=False
)

print("Protein heavy-atom records:", len(protein))
print("Ligand heavy-atom records:", len(ligand))
print("Pocket residues within 6 A:", len(pocket))
print("Water atom records:", len(waters))
print("Alternate atom records:", len(alternate))

print("\nNEAREST PROTEIN RESIDUES")

print(
    pocket.head(20).to_string(index=False)
)

print("\nNEAREST NONPROTEIN COMPONENTS")

print(
    component_report.head(20).to_string(index=False)
)

print("\nReports saved to:", OUT)
