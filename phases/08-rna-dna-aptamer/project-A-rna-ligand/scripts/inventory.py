"""Enumerate PDBx/mmCIF atoms, chains and residues; no docking claims."""
from pathlib import Path
import argparse
import csv
from Bio.PDB import MMCIFParser


def inventory(source: Path, destination: Path) -> None:
    if not source.is_file():
        raise FileNotFoundError(source)
    structure = MMCIFParser(QUIET=True).get_structure("structure", str(source))
    destination.parent.mkdir(parents=True, exist_ok=True)
    fields = ("model", "chain", "resname", "hetero_flag", "residue_number",
              "insertion_code", "atom_count")
    with destination.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for model in structure:
            for chain in model:
                for residue in chain:
                    writer.writerow({
                        "model": model.id, "chain": chain.id,
                        "resname": residue.resname, "hetero_flag": residue.id[0],
                        "residue_number": residue.id[1],
                        "insertion_code": residue.id[2].strip(),
                        "atom_count": sum(1 for _ in residue.get_atoms()),
                    })


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=Path("01_raw/8HB1.cif"))
    parser.add_argument("--output", type=Path, default=Path("02_structure_analysis/residue_inventory.csv"))
    args = parser.parse_args()
    inventory(args.input, args.output)
