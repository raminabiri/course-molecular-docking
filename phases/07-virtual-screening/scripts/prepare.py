"""Educational library QA: preserve charge and stereochemistry; no pKa prediction."""
import csv
import sys
from pathlib import Path
from rdkit import Chem, DataStructs, rdBase
from rdkit.Chem import Descriptors, Lipinski, rdFingerprintGenerator
from rdkit.Chem.MolStandardize import rdMolStandardize

def normalize(smiles):
    mol = Chem.MolFromSmiles(smiles)
    if mol is None or mol.GetNumAtoms() == 0:
        raise ValueError("invalid or empty SMILES")
    mol = rdMolStandardize.Cleanup(mol)
    # Reject mixtures rather than guess biologically relevant component.
    if len(Chem.GetMolFrags(mol)) != 1:
        raise ValueError("multiple fragments: review required")
    return mol

def describe(mol):
    return dict(smiles_std=Chem.MolToSmiles(mol, isomericSmiles=True),
                charge=Chem.GetFormalCharge(mol),
                mw=round(Descriptors.MolWt(mol), 3),
                logp=round(Descriptors.MolLogP(mol), 3),
                hbd=Lipinski.NumHDonors(mol),
                hba=Lipinski.NumHAcceptors(mol))

def main(source, output):
    generator = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=2048, includeChirality=True)
    reference = normalize("COc1cc(Cc2cnc(N)nc2N)cc(OC)c1OC")
    ref_fp = generator.GetFingerprint(reference)
    seen = {}
    fields = ["id", "source", "smiles", "status", "reason", "duplicate_of",
              "smiles_std", "charge", "mw", "logp", "hbd", "hba", "similarity", "rdkit"]
    with open(source, newline="", encoding="utf-8") as src, open(output, "w", newline="", encoding="utf-8") as dst:
        writer = csv.DictWriter(dst, fieldnames=fields)
        writer.writeheader()
        for row in csv.DictReader(src):
            row["rdkit"] = rdBase.rdkitVersion
            try:
                mol = normalize(row["smiles"])
                row.update(describe(mol))
                key = row["smiles_std"]
                row["similarity"] = round(DataStructs.TanimotoSimilarity(ref_fp, generator.GetFingerprint(mol)), 6)
                if key in seen:
                    row.update(status="duplicate", duplicate_of=seen[key])
                else:
                    seen[key] = row["id"]
                    row["status"] = "accepted"
            except ValueError as exc:
                row.update(status="review", reason=str(exc))
            writer.writerow(row)

if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: prepare.py input.csv output.csv")
    if Path(sys.argv[1]).resolve() == Path(sys.argv[2]).resolve():
        raise SystemExit("input/output must differ")
    main(*sys.argv[1:])
