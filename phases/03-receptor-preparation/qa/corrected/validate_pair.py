from pathlib import Path
import numpy as np
from collections import Counter
from Bio.PDB.MMCIF2Dict import MMCIF2Dict
from vina import Vina

def atoms(p,qt=False):
    result={}
    for l in Path(p).read_text().splitlines():
        if not l.startswith(('ATOM','HETATM')): continue
        key=(l[21],l[22:27].strip(),l[17:20],l[12:16].strip())
        assert key not in result, key
        result[key]=l
    return result

def xyz(l): return np.array([float(l[i:i+8]) for i in (30,38,46)])
a=atoms('dhfr_with_nadph.pdbqt',True); b=atoms('dhfr_without_nadph.pdbqt',True)
ndp={k:l for k,l in a.items() if k[2]=='NDP'}
assert len(ndp)>0
assert set(a)-set(ndp)==set(b)
assert all(a[k][12:]==l[12:] for k,l in b.items()),'Protein records differ'
print('Identical protein PDBQT records:',len(b))
heavy={k:l for k,l in ndp.items() if l.split()[-1] not in ('H','HD','HS')}
ref={k:l for k,l in atoms('dhfr_with_nadph.pdb').items() if k[2]=='NDP'}
assert set(heavy)==set(ref)
delta=np.array([np.linalg.norm(xyz(heavy[k])-xyz(ref[k])) for k in ref])
assert delta.max()<=0.001
print('NDP heavy count:',len(heavy),'RMSD:',np.sqrt(np.mean(delta**2)),'max:',delta.max())
print('NDP charge sum:',sum(float(l[70:76]) for l in ndp.values()))
print('NDP atom types:',Counter(l.split()[-1] for l in ndp.values()))
d=MMCIF2Dict(str(Path.home()/'MolecularDockingMaster/Phase3/01_OriginalStructure/6XG5.cif'))
ref={}
for c,chain,r,atom,alt,x,y,z in zip(*(d['_atom_site.'+k] for k in ['label_comp_id','auth_asym_id','auth_seq_id','label_atom_id','label_alt_id','Cartn_x','Cartn_y','Cartn_z'])):
    if alt not in ('.','?','A') or c in ('TOP','NDP','GOL','CL','HOH'): continue
    ref[(chain,r,c,atom)]=np.array([float(x),float(y),float(z)])
assert set(ref).issubset(b)
# Meeko may exchange names O/OXT of the equivalent terminal carboxylate.
terminal=('A','159','ARG','O')
other=('A','159','ARG','OXT')
mapping={k:k for k in ref}
if np.linalg.norm(xyz(b[terminal])-ref[terminal])>0.001:
    assert np.linalg.norm(xyz(b[other])-ref[terminal])<=0.001
    repair=atoms('protein_A_repaired.pdb')
    assert np.linalg.norm(xyz(b[terminal])-xyz(repair[other]))<=0.001
    mapping[terminal]=other
    print('Verified terminal O/OXT label exchange; both coordinates preserved')
delta=np.array([np.linalg.norm(xyz(b[mapping[k]])-v) for k,v in ref.items()])
print('Crystal protein heavy atoms:',len(ref),'RMSD:',np.sqrt(np.mean(delta**2)),'max:',delta.max())
assert delta.max()<=0.001
print('Added heavy:',[k for k,l in b.items() if k not in ref and l.split()[-1] not in ('H','HD','HS')])
cfg=dict((k.strip(),float(v)) for k,v in (l.split('=') for l in Path('grid_config.txt').read_text().splitlines()))
for name in ('dhfr_with_nadph','dhfr_without_nadph'):
    v=Vina(sf_name='vina',cpu=2,seed=2026,verbosity=0)
    v.set_receptor(name+'.pdbqt')
    v.set_ligand_from_file('trimethoprim.pdbqt')
    v.compute_vina_maps(center=[cfg['center_'+x] for x in 'xyz'],box_size=[cfg['size_'+x] for x in 'xyz'])
    print(name,'Vina score-only:',v.score().tolist())
