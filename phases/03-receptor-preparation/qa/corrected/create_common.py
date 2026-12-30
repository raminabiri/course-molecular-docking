from pathlib import Path
# Protein repaired using PDBFixer, cofactor unchanged from crystal.
p=Path('protein_A_repaired.pdb')
n=Path('heavy_common_A.pdb')
rows=[l for l in p.read_text().splitlines() if l.startswith('ATOM')]
rows += [l for l in n.read_text().splitlines() if l.startswith('HETATM') and l[17:20]=='NDP']
rows=[l[:6]+f'{i:5d}'+l[11:] for i,l in enumerate(rows,1)]
Path('prepared_common.pdb').write_text('\n'.join(rows)+'\nEND\n')
