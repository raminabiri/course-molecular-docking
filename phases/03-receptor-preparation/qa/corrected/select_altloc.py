from pathlib import Path
src=Path.home()/'MolecularDockingMaster/Phase3/02_StructuralAnalysis/complex_for_pka.pdb'
for alt in 'AB':
    lines=[]
    for l in src.read_text().splitlines():
        if l[:6] not in ('ATOM  ','HETATM'): continue
        if l[16] not in (' ',alt): continue
        if l[:6]=='HETATM' and l[17:20]!='NDP': continue
        lines.append(l[:16]+' '+l[17:])
    Path(f'heavy_common_{alt}.pdb').write_text('\n'.join(lines)+'\nEND\n')
