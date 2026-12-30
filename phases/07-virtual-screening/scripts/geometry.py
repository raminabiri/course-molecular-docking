"""Generate 3D starting geometries for a fixed educational chemical set."""
import csv
from pathlib import Path
from rdkit import Chem
from rdkit.Chem import AllChem, Descriptors, Lipinski
from rdkit.Chem.MolStandardize import rdMolStandardize
from rdkit.Chem.FilterCatalog import FilterCatalog, FilterCatalogParams
from meeko import MoleculePreparation, PDBQTWriterLegacy

def inspect(mol):
    params = FilterCatalogParams()
    params.AddCatalog(FilterCatalogParams.FilterCatalogs.PAINS)
    catalog = FilterCatalog(params)
    tautomers = rdMolStandardize.TautomerEnumerator()
    tautomers.SetMaxTautomers(32)
    result = tautomers.Enumerate(mol)
    return {
        "tautomer_count": len(result),
        "enumeration_status": str(result.status),
        "pains": ";".join(m.GetDescription() for m in catalog.GetMatches(mol)),
        "ro5_alerts": sum([Descriptors.MolWt(mol)>500, Descriptors.MolLogP(mol)>5,
                           Lipinski.NumHDonors(mol)>5, Lipinski.NumHAcceptors(mol)>10]),
    }

def generate(mol, seed=42):
    mol = Chem.AddHs(mol)
    options = AllChem.ETKDGv3()
    options.randomSeed = seed
    if AllChem.EmbedMolecule(mol, options) != 0:
        raise ValueError("3D embedding failed")
    if not AllChem.MMFFHasAllMoleculeParams(mol):
        raise ValueError("MMFF parameters missing")
    if AllChem.MMFFOptimizeMolecule(mol) != 0:
        raise ValueError("MMFF did not converge")
    return mol

def write_pdbqt(mol, path):
    setups = MoleculePreparation().prepare(mol)
    if len(setups) != 1:
        raise ValueError("ambiguous Meeko setup")
    pdbqt, success, error = PDBQTWriterLegacy.write_string(setups[0])
    if not success:
        raise ValueError(error)
    path.write_text(pdbqt)

def run(source, directory):
    directory.mkdir(parents=True, exist_ok=True)
    fields = ["id","status","reason","charge","tautomer_count","enumeration_status","pains","ro5_alerts"]
    with source.open(newline="") as src, (directory/"geometry.csv").open("w",newline="") as dst:
        writer = csv.DictWriter(dst, fieldnames=fields)
        writer.writeheader()
        for row in csv.DictReader(src):
            if row["status"] != "accepted":
                continue
            key = row["id"]
            if key not in {"CID702","CID2244","CID2519"}:
                raise ValueError("use the fixed teaching set only")
            record = {"id": key}
            try:
                mol = Chem.MolFromSmiles(row["smiles_std"])
                record.update(inspect(mol), charge=Chem.GetFormalCharge(mol))
                three = generate(mol)
                with Chem.SDWriter(str(directory/(key+".sdf"))) as handle:
                    handle.write(three)
                write_pdbqt(three, directory/(key+".pdbqt"))
                record["status"] = "done"
            except Exception as exc:
                record.update(status="failed", reason=str(exc))
            writer.writerow(record)

if __name__ == "__main__":
    run(Path("outputs/standardized.csv"),Path("outputs/ligands"))
