from pathlib import Path
from collections import Counter, defaultdict
from Bio.PDB.MMCIF2Dict import MMCIF2Dict
import hashlib

root = Path.home() / "MolecularDockingMaster" / "Phase3"
source = root / "01_OriginalStructure" / "6XG5.cif"

if not source.is_file():
    raise FileNotFoundError(source)

cif = MMCIF2Dict(str(source))


def values(key):
    value = cif.get(key, [])
    return value if isinstance(value, list) else [value]


def scalar(key):
    result = values(key)
    return result[0] if result else "Not reported"


print("STRUCTURE INFORMATION")
print("PDB:", scalar("_entry.id"))
print("Method:", scalar("_exptl.method"))
print("Resolution:", scalar("_refine.ls_d_res_high"))
print("R-work:", scalar("_refine.ls_R_factor_R_work"))
print("R-free:", scalar("_refine.ls_R_factor_R_free"))

print("\nSHA256:")
print(hashlib.sha256(source.read_bytes()).hexdigest())

print("\nENTITIES")
for entity_id, entity_type, description in zip(
    values("_entity.id"),
    values("_entity.type"),
    values("_entity.pdbx_description")
):
    print(entity_id, entity_type, description)

print("\nSTRUCTURAL ASYMMETRIC UNITS")
for asym_id, entity_id in zip(
    values("_struct_asym.id"),
    values("_struct_asym.entity_id")
):
    print(asym_id, entity_id)

groups = values("_atom_site.group_PDB")
components = values("_atom_site.label_comp_id")
labels = values("_atom_site.label_asym_id")
authors = values("_atom_site.auth_asym_id")
entities = values("_atom_site.label_entity_id")
models = values("_atom_site.pdbx_PDB_model_num")
elements = values("_atom_site.type_symbol")

print("\nTOTAL ATOM RECORDS:", len(groups))

counts = Counter(zip(
    groups, labels, authors, entities, models
))

print("\nATOM RECORDS BY STRUCTURAL UNIT")
for key, count in sorted(counts.items()):
    print(key, count)

entity_types = dict(zip(
    values("_entity.id"),
    values("_entity.type")
))

nonpolymer_counts = Counter()

for comp, label, author, entity, model in zip(
    components, labels, authors, entities, models
):
    if entity_types.get(entity) != "polymer":
        nonpolymer_counts[
            (comp, label, author, model)
        ] += 1

print("\nNONPOLYMER AND WATER ATOMS")
for key, count in sorted(nonpolymer_counts.items()):
    print(key, count)

print("\nELEMENT COUNTS")
print(Counter(elements))

print("\nALTERNATE LOCATIONS")
altlocs = values("_atom_site.label_alt_id")
print(Counter(altlocs))

print("\nOCCUPANCY DISTRIBUTION")
occupancies = values("_atom_site.occupancy")
print(Counter(occupancies))

print("\nUNOBSERVED OR ZERO-OCCUPANCY RESIDUES")

prefix = "_pdbx_unobs_or_zero_occ_residues."

fields = [
    "auth_asym_id",
    "auth_comp_id",
    "auth_seq_id",
    "PDB_ins_code",
    "occupancy_flag"
]

columns = [values(prefix + f) for f in fields]

if all(columns):
    for row in zip(*columns):
        print(row)
else:
    print("Category absent or fields incomplete")

print("\nUNOBSERVED OR ZERO-OCCUPANCY ATOMS")

prefix = "_pdbx_unobs_or_zero_occ_atoms."

fields = [
    "auth_asym_id",
    "auth_comp_id",
    "auth_seq_id",
    "auth_atom_id"
]

columns = [values(prefix + f) for f in fields]

if all(columns):
    for row in zip(*columns):
        print(row)
else:
    print("Category absent or fields incomplete")

print("\nASSEMBLY INFORMATION")
for row in zip(
    values("_pdbx_struct_assembly.id"),
    values("_pdbx_struct_assembly.oligomeric_details")
):
    print(row)

print("\nANALYSIS FINISHED")
