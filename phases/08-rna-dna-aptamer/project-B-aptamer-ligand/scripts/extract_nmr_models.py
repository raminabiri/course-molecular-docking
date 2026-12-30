"""Split multi-model NMR mmCIF into structural PDB models; not docking-ready."""
from pathlib import Path
import argparse
from Bio.PDB import MMCIFParser, PDBIO, Select


class RNAOnly(Select):
    def accept_residue(self, residue):
        return residue.resname in {"A", "C", "G", "U"}


def extract(source: Path, output: Path):
    structure = MMCIFParser(QUIET=True).get_structure("nmr", str(source))
    output.mkdir(parents=True, exist_ok=True)
    io = PDBIO()
    count = 0
    for i, model in enumerate(structure):
        io.set_structure(model)
        target = output / f"model_{i + 1:02d}.pdb"
        io.save(str(target), RNAOnly())
        count += 1
    if not count:
        raise ValueError("NMR models absent")
    return count


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", type=Path, default=Path("01_raw/1EHT.cif"))
    ap.add_argument("--output", type=Path, default=Path("03_receptor/ensemble"))
    a = ap.parse_args()
    print("Models extracted:", extract(a.input, a.output))
