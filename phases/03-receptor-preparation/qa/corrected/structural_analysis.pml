load ~/MolecularDockingMaster/Phase3/01_OriginalStructure/6XG5.cif, complex
select protein, complex and polymer.protein
select tmp, complex and resn TOP
select nadph, complex and resn NDP
select glycerol, complex and resn GOL
select chloride, complex and resn CL
select waters, complex and solvent
count_atoms protein
count_atoms tmp
count_atoms nadph
count_atoms glycerol
count_atoms chloride
count_atoms waters
hide everything
show cartoon, protein
show sticks, tmp or nadph
show spheres, chloride
show sticks, glycerol
show spheres, waters
color gray70, protein
color green, tmp
color orange, nadph
color cyan, glycerol
color yellow, chloride
color red, waters
zoom tmp, 10
save ~/MolecularDockingMaster/Phase3/03_ReferenceLigand/trimethoprim_crystal.pdb, tmp
save ~/MolecularDockingMaster/Phase3/03_ReferenceLigand/nadph_crystal.pdb, nadph
select pocket4, byres (protein within 4.0 of tmp)
select pocket5, byres (protein within 5.0 of tmp)
select pocket6, byres (protein within 6.0 of tmp)
show sticks, pocket5
label pocket5 and name CA, "%s%s" % (resn,resi)
zoom tmp, 8
iterate pocket5 and name CA, print(chain, resn, resi)
distance polar_contacts, tmp, pocket5, 3.6, mode=2
set dash_color, yellow
set dash_width, 2
hide labels, polar_contacts
select water3, byres (waters within 3.0 of tmp)
select water4, byres (waters within 4.0 of tmp)
select water5, byres (waters within 5.0 of tmp)
show spheres, water4
set sphere_scale, 0.25, water4
select bridge_candidates, byres ((waters within 3.5 of tmp) and (waters within 3.5 of protein))
count_atoms bridge_candidates
select nadph_near_tmp, nadph within 4.0 of tmp
show sticks, nadph_near_tmp
distance tmp_nadph_contacts, tmp, nadph, 4.0, mode=0
select gol_near_tmp, glycerol within 5.0 of tmp
select cl_near_tmp, chloride within 5.0 of tmp
count_atoms gol_near_tmp
count_atoms cl_near_tmp
save ~/MolecularDockingMaster/Phase3/02_StructuralAnalysis/complex_for_pka.pdb, complex
