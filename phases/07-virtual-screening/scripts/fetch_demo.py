"""Download a fixed, non-targeted teaching set and official human kinase fixture."""
import csv
import hashlib
import io
import json
from pathlib import Path
from urllib.request import urlopen

BASE = "https://raw.githubusercontent.com/forlilab/AutoDock-Vina/v1.2.7/example/basic_docking/solution/"
FILES = {
    "1iep_receptor.pdbqt": "f13cf3b36f61d87c3b58983e0b8ecf1c3456a685eb86dfe9ccfb139c7bdc2586",
    "1iep_ligand.pdbqt": "15fb35648d8c18c70317842f3a0631b73a19429c710a037ab07310084d579bb8",
    "1iep_receptor.box.txt": "3dff08200b5b9c2ca0932c832c9dffc5823b39caec6c92f76be5f7c5ea49d8de",
}
PUG = "https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/702,2244,2519/property/SMILES,MolecularFormula/CSV"

def download(url):
    with urlopen(url, timeout=30) as response:
        payload = response.read(2_000_001)
    if len(payload) > 2_000_000:
        raise ValueError("unexpectedly large response")
    return payload

def digest(data):
    return hashlib.sha256(data).hexdigest()

def fetch(root):
    root.mkdir(parents=True, exist_ok=True)
    manifest = {}
    for name, expected in FILES.items():
        payload = download(BASE + name)
        if digest(payload) != expected:
            raise ValueError(f"upstream fixture changed: {name}")
        (root/name).write_bytes(payload)
        manifest[name] = {"url": BASE+name, "sha256": expected}
    payload = download(PUG)
    records = list(csv.DictReader(io.StringIO(payload.decode("utf-8-sig"))))
    if {r["CID"] for r in records} != {"702","2244","2519"} or len(records) != 3:
        raise ValueError("unexpected PubChem CIDs")
    (root/"pubchem_raw.csv").write_bytes(payload)
    with (root/"library.csv").open("w", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=["id","source","smiles"])
        writer.writeheader()
        for row in records:
            writer.writerow({"id": "CID"+row["CID"], "source": "PubChem CID "+row["CID"], "smiles": row["SMILES"]})
    manifest["pubchem_raw.csv"] = {"url": PUG, "sha256": digest(payload)}
    (root/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")

if __name__ == "__main__":
    fetch(Path("inputs"))
