"""Neutral TMP smoke-test input; coordinates and bonds from the actual mmCIF."""
from pathlib import Path
from Bio.PDB.MMCIF2Dict import MMCIF2Dict
from rdkit import Chem
from rdkit.Chem import rdMolDescriptors
import sys
d=MMCIF2Dict(sys.argv[1])
a=lambda k:d['_atom_site.'+k]
b=lambda k:d['_chem_comp_bond.'+k]
m=Chem.RWMol()
names={}
coords=[]
for comp,name,el,x,y,z in zip(*(a(k) for k in ['label_comp_id','label_atom_id','type_symbol','Cartn_x','Cartn_y','Cartn_z'])):
    if comp!='TOP' or el in ('H','D'): continue
    names[name]=m.AddAtom(Chem.Atom(el))
    coords.append((float(x),float(y),float(z)))
orders={'sing':Chem.BondType.SINGLE,'doub':Chem.BondType.DOUBLE,'trip':Chem.BondType.TRIPLE}
for comp,n1,n2,order in zip(*(b(k) for k in ['comp_id','atom_id_1','atom_id_2','value_order'])):
    if comp=='TOP' and n1 in names and n2 in names:
        m.AddBond(names[n1],names[n2],orders[order.lower()])
m=m.GetMol()
Chem.SanitizeMol(m)
conf=Chem.Conformer(m.GetNumAtoms())
for i,xyz in enumerate(coords): conf.SetAtomPosition(i,xyz)
m.AddConformer(conf)
m=Chem.AddHs(m,addCoords=True)
print(Chem.MolToSmiles(m)); print(rdMolDescriptors.CalcMolFormula(m))
assert rdMolDescriptors.CalcMolFormula(m)=='C14H18N4O3'
w=Chem.SDWriter(sys.argv[2]); w.write(m); w.close()
