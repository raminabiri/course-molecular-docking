from pathlib import Path
from pdbfixer import PDBFixer
from openmm.app import PDBFile
import sys
src=Path(sys.argv[1])
out=Path(sys.argv[2])
fixer=PDBFixer(filename=str(src))
fixer.findMissingResidues()
# Expression tag 160–165 explicitly annotated in mmCIF. Omit it.
exec((Path(__file__).parent.parent/'original/pdbfixer_repair_fragment.py').read_text())
with out.open('w') as stream:
    PDBFile.writeFile(fixer.topology, fixer.positions, stream, keepIds=True)
print('Repaired atoms:', len(list(fixer.topology.atoms())))
