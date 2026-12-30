#!/usr/bin/env bash
# Each original shell command tested independently; do not abort on expected missing tools.
cd ~/MolecularDockingMaster/Phase3/01_OriginalStructure
pwd
ls -lh
file 6XG5.cif
head -n 40 6XG5.cif
grep -nE '^(_entity\.|_struct_asym\.|_atom_site\.|_pdbx_poly_seq_scheme\.)' 6XG5.cif | head -n 40
conda activate docking_env
echo "conda exit=$?"
python -c "import Bio; print(Bio.__version__)"
python -c "from pdbfixer import PDBFixer; print('PDBFixer OK')"
propka3 --help
reduce -help
echo "reduce exit=$?"
mk_prepare_receptor.py --help
python -m pip show meeko
