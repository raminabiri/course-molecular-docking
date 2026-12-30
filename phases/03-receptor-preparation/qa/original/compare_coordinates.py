from Bio.PDB import PDBParser
import numpy as np

parser = PDBParser(QUIET=True)


def get_protein_atoms(path):

    structure = parser.get_structure(
        "receptor", path
    )

    result = {}

    for atom in structure.get_atoms():

        residue = atom.get_parent()
        chain = residue.get_parent()

        if residue.id[0] != " ":
            continue

        if atom.element in ("H", "D"):
            continue

        key = (
            chain.id,
            residue.id,
            residue.resname,
            atom.name
        )

        if key in result:
            raise ValueError(
                f"Duplicate atom: {key}"
            )

        result[key] = atom.coord

    return result


a = get_protein_atoms(
    "dhfr_with_nadph.pdb"
)

b = get_protein_atoms(
    "dhfr_without_nadph.pdb"
)

if set(a) != set(b):
    raise ValueError(
        "Protein atom identities differ"
    )

if not a:
    raise ValueError("No protein atoms found")

keys = sorted(a)

xyz_a = np.array([a[k] for k in keys])
xyz_b = np.array([b[k] for k in keys])

displacement = np.linalg.norm(
    xyz_a - xyz_b,
    axis=1
)

rmsd = np.sqrt(
    np.mean(displacement ** 2)
)

print("Matched atoms:", len(keys))
print("Protein RMSD:", rmsd)
print("Maximum displacement:", displacement.max())

if np.allclose(
    xyz_a,
    xyz_b,
    atol=0.001,
    rtol=0
):
    print("PASS: Coordinates preserved")
else:
    print("FAIL: Coordinates differ")
