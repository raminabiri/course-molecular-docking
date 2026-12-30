load prepared_common.pdb, prepared

select common_protein, prepared and polymer.protein

select common_nadph, prepared and resn NDP

create receptor_A, common_protein or common_nadph

create receptor_B, common_protein

save dhfr_with_nadph.pdb, receptor_A

save dhfr_without_nadph.pdb, receptor_B
