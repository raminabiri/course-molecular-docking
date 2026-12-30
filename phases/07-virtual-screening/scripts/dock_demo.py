"""Actual Vina batch run, restricted to the official 1IEP teaching fixture."""
import csv
import hashlib
import json
import math
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from importlib.metadata import version
from vina import Vina
from fetch_demo import FILES, digest

ROOT = Path("inputs")
OUT = Path("outputs")
CENTER = [15.190,53.903,16.917]
BOX = [20.,20.,20.]

def check_inputs():
    for name, expected in FILES.items():
        if digest((ROOT/name).read_bytes()) != expected:
            raise ValueError(f"invalid tutorial fixture: {name}")

def run_job(item):
    name, ligand, key = item
    try:
        engine = Vina(sf_name="vina",cpu=1,seed=42,verbosity=0)
        engine.set_receptor(str(ROOT/"1iep_receptor.pdbqt"))
        engine.set_ligand_from_file(str(ligand))
        engine.compute_vina_maps(center=CENTER,box_size=BOX)
        engine.dock(exhaustiveness=4,n_poses=3)
        energies = engine.energies(n_poses=3)
        if len(energies)==0 or not math.isfinite(float(energies[0,0])):
            raise ValueError("no finite pose score")
        pose = OUT/"poses"/(key+".pdbqt")
        temporary = pose.with_suffix(".tmp.pdbqt")
        engine.write_poses(str(temporary),n_poses=3,overwrite=True)
        if "REMARK VINA RESULT" not in temporary.read_text():
            raise ValueError("invalid pose output")
        temporary.replace(pose)
        return (key,name,"done",float(energies[0,0]),str(pose),digest(pose.read_bytes()),"")
    except Exception as exc:
        return (key,name,"failed",None,"","",str(exc))

def run():
    check_inputs()
    (OUT/"poses").mkdir(parents=True,exist_ok=True)
    inputs = [("IMATINIB_REF",ROOT/"1iep_ligand.pdbqt")]
    with (OUT/"ligands"/"geometry.csv").open(newline="") as handle:
        for row in csv.DictReader(handle):
            if row["status"]=="done" and row["id"] in {"CID702","CID2244","CID2519"}:
                inputs.append((row["id"],OUT/"ligands"/(row["id"]+".pdbqt")))
    items = []
    for name, path in inputs:
        settings = [name,digest(path.read_bytes()),FILES["1iep_receptor.pdbqt"],
                    CENTER,BOX,42,4,3,1,"vina",version("vina"),"demo-v1"]
        key = hashlib.sha256(json.dumps(settings).encode()).hexdigest()
        items.append((name,path,key))
    with sqlite3.connect(OUT/"vina_jobs.db") as db:
        db.execute("CREATE TABLE IF NOT EXISTS jobs (key TEXT PRIMARY KEY,id TEXT,status TEXT,score REAL,pose TEXT,sha TEXT,error TEXT)")
        pending = []
        for item in items:
            row = db.execute("SELECT status,pose,sha FROM jobs WHERE key=?",(item[2],)).fetchone()
            if not row or row[0]!="done" or not Path(row[1]).is_file() or digest(Path(row[1]).read_bytes())!=row[2]:
                pending.append(item)
        print("pending:",len(pending),flush=True)
        with ThreadPoolExecutor(max_workers=2) as pool:
            for record in pool.map(run_job,pending):
                db.execute("INSERT OR REPLACE INTO jobs VALUES (?,?,?,?,?,?,?)",record)
                db.commit()
                print(record[1:4],flush=True)
        rows = [db.execute("SELECT id,status,score,pose,sha,error FROM jobs WHERE key=?",(i[2],)).fetchone() for i in items]
    with (OUT/"vina_scores.csv").open("w",newline="") as handle:
        writer=csv.writer(handle)
        writer.writerow(["id","status","score","pose","sha256","error"])
        writer.writerows(sorted(rows,key=lambda r:(r[2] is None,r[2] if r[2] is not None else 0)))
    if any(row[1]!="done" for row in rows):
        raise SystemExit("one or more jobs failed")

if __name__=="__main__":
    run()
