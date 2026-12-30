"""PDBQT syntax/numerical preflight, NOT chemistry validation."""
import argparse
import math
from collections import Counter
from pathlib import Path


def validate_pdbqt(path):
    types, residues = Counter(), Counter()
    charges = []
    errors = []
    for number, line in enumerate(Path(path).read_text().splitlines(), 1):
        if not line.startswith(("ATOM  ", "HETATM")):
            continue
        try:
            xyz = [float(line[a:b]) for a,b in ((30,38),(38,46),(46,54))]
            charge = float(line[70:76])
            kind = line[77:].strip()
            if not all(math.isfinite(x) for x in xyz+[charge]) or not kind:
                raise ValueError("Non-finite value or absent AutoDock atom type")
            charges.append(charge)
            types[kind] += 1
            residues[line[17:20].strip()] += 1
        except ValueError as exc:
            errors.append((number,str(exc)))
    if not charges:
        errors.append((0,"No atoms found"))
    return dict(atom_types=dict(types),residues=dict(residues),atoms=len(charges),charge_sum=sum(charges),errors=errors)


def main():
    p=argparse.ArgumentParser(); p.add_argument("pdbqt"); a=p.parse_args()
    result=validate_pdbqt(a.pdbqt)
    for k,v in result.items(): print(k,":",v)
    if result["errors"]: raise SystemExit(1)


if __name__ == "__main__": main()
