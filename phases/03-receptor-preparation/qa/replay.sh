#!/usr/bin/env bash
# Replay the validated path. Requires Python tools listed in logs/pip_freeze.txt.
set -euo pipefail
P="$(cd "$(dirname "$0")" && pwd)"
export PYTHONUSERBASE="${PYTHONUSERBASE:-$HOME/.local}"
export PATH="$PYTHONUSERBASE/bin:$PATH"
export HOME="$P/home"
export OPENMM_CPU_THREADS=2
mkdir -p "$P/outputs" "$P/home/MolecularDockingMaster/Phase3/"{02_StructuralAnalysis,03_ReferenceLigand,06_Grid}
for f in inspect_structure analyze_binding_site calculate_grid pdbfixer_inspect; do
  python "$P/original/$f.py"
done
pymol -cq "$P/corrected/structural_analysis.pml"
cd "$P/outputs"
python "$P/corrected/select_altloc.py"
cp heavy_common_A.pdb prepared_common.pdb
pymol -cq "$P/original/create_models.pml"
python "$P/corrected/repair_context.py" dhfr_without_nadph.pdb protein_A_repaired.pdb
python "$P/corrected/create_common.py"
pymol -cq "$P/original/create_models.pml"
python "$P/original/compare_coordinates.py"
mk_prepare_receptor.py --read_pdb dhfr_without_nadph.pdb -o dhfr_without_nadph -p
mk_prepare_receptor.py --read_pdb dhfr_with_nadph.pdb -o dhfr_with_nadph -p
propka3 dhfr_with_nadph.pdb
propka3 dhfr_without_nadph.pdb
python "$P/corrected/prepare_reference_ligand.py" "$HOME/MolecularDockingMaster/Phase3/01_OriginalStructure/6XG5.cif" trimethoprim_crystal.sdf
mk_prepare_ligand.py -i trimethoprim_crystal.sdf -o trimethoprim.pdbqt
cp "$HOME/MolecularDockingMaster/Phase3/06_Grid/grid_config.txt" .
python "$P/corrected/validate_pair.py"
