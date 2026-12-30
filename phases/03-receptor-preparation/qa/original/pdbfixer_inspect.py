from pdbfixer import PDBFixer
from pathlib import Path

source = (
    Path.home()
    / "MolecularDockingMaster"
    / "Phase3"
    / "01_OriginalStructure"
    / "6XG5.cif"
)

fixer = PDBFixer(filename=str(source))

fixer.findMissingResidues()

print("MISSING RESIDUES")

for key, residues in fixer.missingResidues.items():
    print(key, residues)

fixer.findNonstandardResidues()

print("\nNONSTANDARD RESIDUES")

for residue, replacement in fixer.nonstandardResidues:
    print(residue, replacement)

fixer.findMissingAtoms()

print("\nMISSING ATOMS")

for residue, atoms in fixer.missingAtoms.items():
    print(residue, atoms)

print("\nMISSING TERMINAL ATOMS")

for residue, atoms in fixer.missingTerminals.items():
    print(residue, atoms)
