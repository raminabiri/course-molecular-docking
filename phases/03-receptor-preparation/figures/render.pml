load phase03_QA/home/MolecularDockingMaster/Phase3/01_OriginalStructure/6XG5.cif, complex
remove alt B
hide everything
bg_color white
set ray_opaque_background, on
set antialias, 2
show cartoon, polymer.protein
color gray70, polymer.protein
show sticks, resn TOP+NDP+GOL
color green, resn TOP
color orange, resn NDP
color cyan, resn GOL
show spheres, resn CL
color yellow, resn CL
set sphere_scale, 0.4, resn CL
orient polymer.protein
zoom polymer.protein, 3
png phase03_teaching/figures/6xg5-complex.png, 900, 650, ray=1
select pocket, byres (polymer.protein within 5 of resn TOP)
show sticks, pocket
color slate, pocket
zoom resn TOP, 9
png phase03_teaching/figures/6xg5-pocket.png, 900, 650, ray=1
hide everything
show sticks, resn TOP or resn NDP
color green, resn TOP
color orange, resn NDP
show spheres, resn HOH and resi 415+452+465+497
color marine, resn HOH and resi 415+452+465+497
set sphere_scale, 0.25, resn HOH
zoom resn TOP, 8
png phase03_teaching/figures/6xg5-water-candidates.png, 900, 650, ray=1
quit
