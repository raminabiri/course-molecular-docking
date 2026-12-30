# پروژه عملی فاز سوم — آماده‌سازی گیرنده 6XG5
<div dir="rtl">

درس‌های نظری ۱۲ تا ۱۶ پیش‌نیاز این پروژه هستند. تمرکز ما بر تبدیل دانش نظری به یک پروتکل محاسباتی قابل بازتولید است. هیچ مختصات، فاصله، نتیجه محاسباتی یا فایل خروجی اجرا‌نشده‌ای را تأییدشده گزارش نمی‌کنیم.

نسخه‌های اصلی کدها در [qa/original](qa/original) و نسخه‌های اصلاح‌شده در [qa/corrected](qa/corrected) حفظ شده‌اند. ابتدا دستور اصلی درس را یاد بگیرید، سپس گزارش خطاها و نسخه اصلاحی را بررسی کنید. [اجرای مجدد مسیر تأییدشده](qa/replay.sh) و [گزارش QA](qa/QA_report.md) نیز موجود است.

## مرحله ۳: استخراج خودکار اطلاعات فایل mmCIF

این مرحله هنوز آماده‌سازی شیمیایی یا تولید PDBQT نیست.

```bash
conda activate docking_env

cd ~/MolecularDockingMaster/Phase3

mkdir -p 02_StructuralAnalysis \
         03_ReferenceLigand \
         04_PreparedStructures \
         05_Receptors \
         06_Grid \
         07_Validation
python -c "import Bio; print(Bio.__version__)"
```

در صورت نصب نبودن Biopython:

```bash
python -m pip install biopython
```

فایل زیر را با نام inspect_structure.py در پوشه 02_StructuralAnalysis ذخیره کنید.


```python
from pathlib import Path
from collections import Counter, defaultdict
from Bio.PDB.MMCIF2Dict import MMCIF2Dict
import hashlib

root = Path.home() / "MolecularDockingMaster" / "Phase3"
source = root / "01_OriginalStructure" / "6XG5.cif"

if not source.is_file():
    raise FileNotFoundError(source)

cif = MMCIF2Dict(str(source))


def values(key):
    value = cif.get(key, [])
    return value if isinstance(value, list) else [value]


def scalar(key):
    result = values(key)
    return result[0] if result else "Not reported"


print("STRUCTURE INFORMATION")
print("PDB:", scalar("_entry.id"))
print("Method:", scalar("_exptl.method"))
print("Resolution:", scalar("_refine.ls_d_res_high"))
print("R-work:", scalar("_refine.ls_R_factor_R_work"))
print("R-free:", scalar("_refine.ls_R_factor_R_free"))

print("\nSHA256:")
print(hashlib.sha256(source.read_bytes()).hexdigest())

print("\nENTITIES")
for entity_id, entity_type, description in zip(
    values("_entity.id"),
    values("_entity.type"),
    values("_entity.pdbx_description")
):
    print(entity_id, entity_type, description)

print("\nSTRUCTURAL ASYMMETRIC UNITS")
for asym_id, entity_id in zip(
    values("_struct_asym.id"),
    values("_struct_asym.entity_id")
):
    print(asym_id, entity_id)

groups = values("_atom_site.group_PDB")
components = values("_atom_site.label_comp_id")
labels = values("_atom_site.label_asym_id")
authors = values("_atom_site.auth_asym_id")
entities = values("_atom_site.label_entity_id")
models = values("_atom_site.pdbx_PDB_model_num")
elements = values("_atom_site.type_symbol")

print("\nTOTAL ATOM RECORDS:", len(groups))

counts = Counter(zip(
    groups, labels, authors, entities, models
))

print("\nATOM RECORDS BY STRUCTURAL UNIT")
for key, count in sorted(counts.items()):
    print(key, count)

entity_types = dict(zip(
    values("_entity.id"),
    values("_entity.type")
))

nonpolymer_counts = Counter()

for comp, label, author, entity, model in zip(
    components, labels, authors, entities, models
):
    if entity_types.get(entity) != "polymer":
        nonpolymer_counts[
            (comp, label, author, model)
        ] += 1

print("\nNONPOLYMER AND WATER ATOMS")
for key, count in sorted(nonpolymer_counts.items()):
    print(key, count)

print("\nELEMENT COUNTS")
print(Counter(elements))

print("\nALTERNATE LOCATIONS")
altlocs = values("_atom_site.label_alt_id")
print(Counter(altlocs))

print("\nOCCUPANCY DISTRIBUTION")
occupancies = values("_atom_site.occupancy")
print(Counter(occupancies))

print("\nUNOBSERVED OR ZERO-OCCUPANCY RESIDUES")

prefix = "_pdbx_unobs_or_zero_occ_residues."

fields = [
    "auth_asym_id",
    "auth_comp_id",
    "auth_seq_id",
    "PDB_ins_code",
    "occupancy_flag"
]

columns = [values(prefix + f) for f in fields]

if all(columns):
    for row in zip(*columns):
        print(row)
else:
    print("Category absent or fields incomplete")

print("\nUNOBSERVED OR ZERO-OCCUPANCY ATOMS")

prefix = "_pdbx_unobs_or_zero_occ_atoms."

fields = [
    "auth_asym_id",
    "auth_comp_id",
    "auth_seq_id",
    "auth_atom_id"
]

columns = [values(prefix + f) for f in fields]

if all(columns):
    for row in zip(*columns):
        print(row)
else:
    print("Category absent or fields incomplete")

print("\nASSEMBLY INFORMATION")
for row in zip(
    values("_pdbx_struct_assembly.id"),
    values("_pdbx_struct_assembly.oligomeric_details")
):
    print(row)

print("\nANALYSIS FINISHED")

```

```bash
cd ~/MolecularDockingMaster/Phase3
python 02_StructuralAnalysis/inspect_structure.py \
  | tee 02_StructuralAnalysis/structure_report.txt
```

دستور tee باعث می‌شود گزارش هم در ترمینال نمایش داده شود و هم در فایل متنی ذخیره گردد.

| بخش | کاربرد |
|---|---|
| MMCIF2Dict | خواندن فیلدهای mmCIF |
| SHA256 | ثبت اثر انگشت فایل اصلی |
| Entity analysis | شناسایی انواع اجزای مولکولی |
| Asym analysis | شناسایی واحدهای ساختاری |
| Counter | شمارش رکوردهای اتمی |
| AltLoc analysis | شناسایی حالت‌های جایگزین |
| Occupancy analysis | بررسی اشغال موقعیت‌های اتمی |
| Missing residue analysis | بررسی نواحی مشاهده‌نشده |
| Assembly analysis | بررسی سازمان زیستی |

توجه کنید که تعداد رکوردهای اتمی لزوماً معادل تعداد اتم‌های یکتا نیست؛ Alternate Location و وجود چند Model می‌توانند بر شمارش تأثیر بگذارند.

## مرحله ۴: استخراج لیگاند بلوری و تحلیل محیط اتصال

### ۴.۱. هدف

در ساختار 6XG5 باید سه مجموعه اطلاعات مستقل داشته باشیم:

- ساختار اصلی کمپلکس، بدون هیچ تغییری.
- Trimethoprim بلوری، با مختصات تجربی.
- ساختار گیرنده که پس از بررسی اجزا آماده خواهد شد.

لیگاند بلوری مرجع اصلی اعتبارسنجی Redocking است. بنابراین نباید قبل از استخراج مختصات، آن را Minimize کنیم یا ساختار سه‌بعدی جدیدی برای آن بسازیم.

### ۴.۲. استخراج اجزا با PyMOL

```pml
load ~/MolecularDockingMaster/Phase3/01_OriginalStructure/6XG5.cif, complex

select protein, complex and polymer.protein
select tmp, complex and resn TOP
select nadph, complex and resn NDP
select glycerol, complex and resn GOL
select chloride, complex and resn CL
select waters, complex and solvent
```

| دستور | کاربرد |
|---|---|
| load | دریافت ساختار در محیط PyMOL |
| select | تعریف مجموعه‌ای از اتم‌ها |
| polymer.protein | انتخاب پلیمر پروتئینی |
| resn | انتخاب بر اساس نام Residue |
| solvent | انتخاب مولکول‌های حلال |
| and | ترکیب شروط انتخاب |

### ۴.۳. شمارش اتم‌ها

```pml
count_atoms protein
count_atoms tmp
count_atoms nadph
count_atoms glycerol
count_atoms chloride
count_atoms waters
```

اگر تعداد اتم‌های یک انتخاب صفر باشد، نباید مراحل بعدی را بدون بررسی علت ادامه دهید.

برای مشاهده ساختار:

```pml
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
```

### ۴.۴. استخراج لیگاند و کوفاکتور

```pml
save ~/MolecularDockingMaster/Phase3/03_ReferenceLigand/trimethoprim_crystal.pdb, tmp

save ~/MolecularDockingMaster/Phase3/03_ReferenceLigand/nadph_crystal.pdb, nadph
```

این فایل‌ها باید به‌عنوان مرجع مختصاتی نگهداری شوند.

فایل PDB استخراج‌شده الزاماً اطلاعات کامل Bond Order و Aromaticity را حفظ نمی‌کند. برای آماده‌سازی شیمیایی باید از اطلاعات Chemical Component Dictionary نیز استفاده کنیم.

منابع ساختار شیمیایی:

- [Trimethoprim — TOP](https://www.rcsb.org/ligand/TOP)
- [NADPH — NDP](https://www.rcsb.org/ligand/NDP)

## مرحله ۵: تحلیل محیط ساختاری Binding Pocket

### ۵.۱. شناسایی Residueهای مجاور لیگاند

در تحلیل ساختاری، معمولاً فاصله میان اتم‌های سنگین لیگاند و اتم‌های سنگین پروتئین بررسی می‌شود.

برای هر Residue می‌توان حداقل فاصله را تعریف کرد:

$$d_{\min}(R,L)=\min_{i\in R,\ j\in L}\|\mathbf r_i-\mathbf r_j\|$$

این مقدار نشان می‌دهد نزدیک‌ترین اتم Residue به لیگاند در چه فاصله‌ای قرار دارد.

| فاصله | کاربرد تقریبی |
|---|---|
| تا 3.5 Å | بررسی تماس‌های نزدیک و پیوندهای هیدروژنی احتمالی |
| تا 4 Å | شناسایی تماس‌های مستقیم |
| تا 5 Å | تعریف اولیه Binding Pocket |
| تا 6 Å | بررسی محیط گسترده‌تر اتصال |
| تا 8 Å | بررسی اثرات ساختاری اطراف Pocket |

این آستانه‌ها معیار قطعی وجود برهم‌کنش نیستند.

### ۵.۲. دستورات PyMOL

```pml
select pocket4, byres (protein within 4.0 of tmp)
select pocket5, byres (protein within 5.0 of tmp)
select pocket6, byres (protein within 6.0 of tmp)
show sticks, pocket5
label pocket5 and name CA, "%s%s" % (resn,resi)
zoom tmp, 8
iterate pocket5 and name CA, print(chain, resn, resi)
```

دستور byres باعث می‌شود اگر یک اتم از Residue در محدوده تعیین‌شده باشد، کل Residue انتخاب شود. بدون این دستور ممکن است فقط بخشی از زنجیره جانبی نمایش داده شود. iterate شناسه زنجیره، نام و شماره Residueهای انتخاب‌شده را چاپ می‌کند.

![نمای واقعی جایگاه اتصال 6XG5 و باقی‌مانده‌های مجاور TMP](figures/6xg5-pocket.png)

### ۵.۳. تحلیل تماس‌های قطبی

```pml
distance polar_contacts, tmp, pocket5, 3.6, mode=2
set dash_color, yellow
set dash_width, 2
hide labels, polar_contacts
```

این دستور تماس‌های قطبی احتمالی را نمایش می‌دهد.

اما مشاهده یک خط فاصله در PyMOL برای اثبات Hydrogen Bond کافی نیست. وضعیت پروتون‌گیری، نوع اتم، فاصله و زاویه پیوند نیز باید بررسی شوند.

## مرحله ۶: بررسی آب‌ها، NADPH و سایر اجزا

### ۶.۱. انتخاب آب‌های نزدیک لیگاند

```pml
select water3, byres (waters within 3.0 of tmp)
select water4, byres (waters within 4.0 of tmp)
select water5, byres (waters within 5.0 of tmp)
show spheres, water4
set sphere_scale, 0.25, water4
```

آب‌هایی که هم‌زمان به پروتئین و لیگاند نزدیک هستند، نامزد بررسی به‌عنوان Bridging Water خواهند بود.

نسخه اصلی درس (در آزمون PyMOL چندخطی خطای نحوی داشت):

```pml
select bridge_candidates, byres (
    (waters within 3.5 of tmp)
    and
    (waters within 3.5 of protein)
)
```

نسخه اصلاح‌شده و آزموده‌شده:

```pml
select bridge_candidates, byres ((waters within 3.5 of tmp) and (waters within 3.5 of protein))
count_atoms bridge_candidates
```

این انتخاب صرفاً هندسی است و نقش واقعی آب را اثبات نمی‌کند.

![آب‌های نامزد واسطه آبی، TMP سبز و NADPH نارنجی؛ تصویر واقعی از مدل بلوری](figures/6xg5-water-candidates.png)

### ۶.۲. بررسی NADPH

```pml
select nadph_near_tmp, nadph within 4.0 of tmp
show sticks, nadph_near_tmp
distance tmp_nadph_contacts, tmp, nadph, 4.0, mode=0
```

هدف، بررسی این موضوع است که کدام بخش NADPH در مجاورت Trimethoprim قرار دارد.

| نوع تماس | تفسیر |
|---|---|
| تماس فضایی | نزدیکی هندسی دو اتم |
| Hydrogen bond | برهم‌کنش وابسته به هندسه و شیمی |
| Hydrophobic contact | تماس مناسب گروه‌های غیرقطبی |
| Steric clash | هم‌پوشانی فضایی نامناسب |
| Electrostatic interaction | برهم‌کنش وابسته به توزیع بار |

### ۶.۳. بررسی Glycerol و Chloride

```pml
select gol_near_tmp, glycerol within 5.0 of tmp
select cl_near_tmp, chloride within 5.0 of tmp
count_atoms gol_near_tmp
count_atoms cl_near_tmp
```

اگر این اجزا از لیگاند دور باشند، احتمال اهمیت مستقیم آن‌ها برای داکینگ کاهش می‌یابد؛ اما تصمیم نهایی باید با توجه به نقش ساختاری و شرایط بلورسازی اتخاذ شود.

## مرحله ۷: تولید گزارش کمی محیط اتصال با Python

تحلیل بصری PyMOL مفید است، اما برای پژوهش قابل انتشار باید اطلاعات عددی و قابل بازتولید نیز داشته باشیم.

اسکریپت زیر مستقیماً فایل mmCIF را می‌خواند و اطلاعات مربوط به فاصله، Occupancy و B-factor اجزای ساختاری را استخراج می‌کند.

```bash
conda activate docking_env
python -m pip install biopython numpy pandas scipy
```

| کتابخانه | کاربرد |
|---|---|
| Biopython | خواندن اطلاعات ساختاری |
| NumPy | محاسبات عددی و مختصات |
| Pandas | تولید جداول تحلیلی |
| SciPy | محاسبه ماتریس فاصله |

نام فایل analyze_binding_site.py، در پوشه Phase3/02_StructuralAnalysis/.


```python
from pathlib import Path

import numpy as np
import pandas as pd

from Bio.PDB.MMCIF2Dict import MMCIF2Dict
from scipy.spatial.distance import cdist

ROOT = Path.home() / "MolecularDockingMaster" / "Phase3"

SOURCE = ROOT / "01_OriginalStructure" / "6XG5.cif"
OUT = ROOT / "02_StructuralAnalysis"

OUT.mkdir(parents=True, exist_ok=True)

cif = MMCIF2Dict(str(SOURCE))

fields = {
    "model": "pdbx_PDB_model_num",
    "entity": "label_entity_id",
    "label_chain": "label_asym_id",
    "auth_chain": "auth_asym_id",
    "residue": "label_comp_id",
    "resi": "auth_seq_id",
    "icode": "pdbx_PDB_ins_code",
    "atom": "label_atom_id",
    "element": "type_symbol",
    "altloc": "label_alt_id",
    "x": "Cartn_x",
    "y": "Cartn_y",
    "z": "Cartn_z",
    "occupancy": "occupancy",
    "bfactor": "B_iso_or_equiv"
}

data = {}

for name, field in fields.items():
    data[name] = cif["_atom_site." + field]

df = pd.DataFrame(data)

numeric = [
    "x", "y", "z",
    "occupancy", "bfactor"
]

for col in numeric:
    df[col] = pd.to_numeric(
        df[col],
        errors="raise"
    )

# بررسی تعداد مدل‌ها

models = df["model"].unique()

if len(models) != 1:
    raise ValueError(
        f"Multiple models detected: {models}"
    )

# انتخاب اتم‌های سنگین

df = df[
    ~df["element"].str.upper().isin(["H", "D"])
].copy()

# شناسایی Entity پروتئینی

protein_entities = {
    entity
    for entity, polymer_type in zip(
        cif["_entity_poly.entity_id"],
        cif["_entity_poly.type"]
    )
    if polymer_type.startswith("polypeptide")
}

protein = df[
    df["entity"].isin(protein_entities)
].copy()

ligand = df[
    df["residue"] == "TOP"
].copy()

if protein.empty:
    raise ValueError("Protein not found")

if ligand.empty:
    raise ValueError("Trimethoprim not found")

# بررسی تعداد نمونه‌های لیگاند

ligand_instances = ligand[
    ["label_chain", "resi", "icode"]
].drop_duplicates()

if len(ligand_instances) != 1:
    raise ValueError(
        "Multiple ligand instances detected"
    )

# جلوگیری از ترکیب حالت‌های فضایی لیگاند

if (~ligand["altloc"].isin([".", "?"])).any():
    raise ValueError(
        "Ligand alternate conformations "
        "require manual selection"
    )

ligand_xyz = ligand[
    ["x", "y", "z"]
].to_numpy()

# محاسبه فاصله اتم‌ها از لیگاند

df["distance_to_ligand"] = cdist(
    df[["x", "y", "z"]].to_numpy(),
    ligand_xyz
).min(axis=1)

protein = df[
    df["entity"].isin(protein_entities)
].copy()

# خلاصه اطلاعات Residueهای پروتئینی

keys = [
    "label_chain",
    "auth_chain",
    "residue",
    "resi",
    "icode"
]

residue_report = (
    protein.groupby(keys, dropna=False)
    .agg(
        min_distance=(
            "distance_to_ligand", "min"
        ),
        mean_bfactor=("bfactor", "mean"),
        min_occupancy=("occupancy", "min"),
        atom_records=("atom", "count")
    )
    .reset_index()
    .sort_values("min_distance")
)

pocket = residue_report[
    residue_report["min_distance"] <= 6.0
]

pocket.to_csv(
    OUT / "binding_pocket_residues.csv",
    index=False
)

# بررسی اجزای غیرپروتئینی

nonprotein = df[
    ~df["entity"].isin(protein_entities)
].copy()

component_report = (
    nonprotein.groupby(keys, dropna=False)
    .agg(
        min_distance=(
            "distance_to_ligand", "min"
        ),
        mean_bfactor=("bfactor", "mean"),
        min_occupancy=("occupancy", "min"),
        atom_records=("atom", "count")
    )
    .reset_index()
    .sort_values("min_distance")
)

component_report.to_csv(
    OUT / "nonprotein_components.csv",
    index=False
)

# بررسی آب‌ها

waters = df[
    df["residue"] == "HOH"
].copy()

if not waters.empty:

    waters["distance_to_protein"] = cdist(
        waters[["x", "y", "z"]].to_numpy(),
        protein[["x", "y", "z"]].to_numpy()
    ).min(axis=1)

    waters["bridge_candidate"] = (
        (waters["distance_to_ligand"] <= 3.5)
        &
        (waters["distance_to_protein"] <= 3.5)
    )

    waters.sort_values(
        "distance_to_ligand"
    ).to_csv(
        OUT / "water_analysis.csv",
        index=False
    )

# ثبت حالت‌های فضایی جایگزین

alternate = df[
    ~df["altloc"].isin([".", "?"])
]

alternate.to_csv(
    OUT / "alternate_locations.csv",
    index=False
)

print("Protein heavy-atom records:", len(protein))
print("Ligand heavy-atom records:", len(ligand))
print("Pocket residues within 6 A:", len(pocket))
print("Water atom records:", len(waters))
print("Alternate atom records:", len(alternate))

print("\nNEAREST PROTEIN RESIDUES")

print(
    pocket.head(20).to_string(index=False)
)

print("\nNEAREST NONPROTEIN COMPONENTS")

print(
    component_report.head(20).to_string(index=False)
)

print("\nReports saved to:", OUT)

```

```bash
cd ~/MolecularDockingMaster/Phase3
python 02_StructuralAnalysis/analyze_binding_site.py \
  | tee 02_StructuralAnalysis/binding_site_report.txt
```

| فایل | محتوا |
|---|---|
| binding_pocket_residues.csv | Residueهای واقع در محدوده 6 Å |
| nonprotein_components.csv | اجزای غیرپروتئینی و فاصله آن‌ها |
| water_analysis.csv | تحلیل فاصله آب‌ها |
| alternate_locations.csv | اتم‌های دارای حالت جایگزین |
| binding_site_report.txt | خلاصه گزارش |

### محدودیت اسکریپت

اگر پروتئین دارای Alternate Conformation باشد، تحلیل فاصله در این نسخه تمام حالت‌های ثبت‌شده را در نظر می‌گیرد. بنابراین این گزارش برای غربالگری اولیه مناسب است، نه انتخاب نهایی Conformation.

همچنین شناسایی Bridging Water صرفاً بر اساس فاصله انجام می‌شود و باید از نظر شیمیایی و هندسی تکمیل شود.

## مرحله ۸: اصلاح ساختار ناقص با PDBFixer

### ۸.۱. اصول بازسازی ساختار

PDBFixer می‌تواند برای موارد زیر استفاده شود:

- شناسایی Residueهای ناقص.
- شناسایی اتم‌های سنگین ناقص.
- بازسازی اتم‌های سنگین.
- بازسازی برخی بخش‌های ناقص.
- افزودن هیدروژن.
- مدیریت برخی Residueهای غیراستاندارد.

اما بازسازی ساختار نباید بدون بررسی انجام شود. نقص نزدیک جایگاه اتصال به بازسازی یا انتخاب ساختار دیگر نیاز دارد؛ نقص دور ممکن است با مستندسازی حذف شود. در هر دو حالت اعتبارسنجی ساختاری لازم است.

### ۸.۲. نصب PDBFixer

```bash
conda activate docking_env
mamba install -c conda-forge pdbfixer openmm
python -c "from pdbfixer import PDBFixer; print('PDBFixer OK')"
```

### ۸.۳. شناسایی نواقص بدون اصلاح فایل


```python
from pdbfixer import PDBFixer
from pathlib import Path

source = (
    Path.home()
    / "MolecularDockingMaster"
    / "Phase3"
    / "01_OriginalStructure"
    / "6XG5.cif"
)

fixer = PDBFixer(filename=str(source))

fixer.findMissingResidues()

print("MISSING RESIDUES")

for key, residues in fixer.missingResidues.items():
    print(key, residues)

fixer.findNonstandardResidues()

print("\nNONSTANDARD RESIDUES")

for residue, replacement in fixer.nonstandardResidues:
    print(residue, replacement)

fixer.findMissingAtoms()

print("\nMISSING ATOMS")

for residue, atoms in fixer.missingAtoms.items():
    print(residue, atoms)

print("\nMISSING TERMINAL ATOMS")

for residue, atoms in fixer.missingTerminals.items():
    print(residue, atoms)

```

در این مرحله هیچ دستور addMissingAtoms یا addMissingHydrogens اجرا نمی‌شود.

ابتدا گزارش نواقص را با اطلاعات mmCIF مقایسه می‌کنیم.

### ۸.۴. تفاوت نقص ساختاری و نقص شیمیایی

برای مثال، نبود هیدروژن در یک ساختار X-ray معمولاً وضعیت غیرمنتظره‌ای نیست.

اما نبود اکسیژن زنجیره جانبی یک Aspartate نزدیک لیگاند ممکن است بر هندسه اتصال اثر مستقیم داشته باشد.

| نقص | اهمیت احتمالی |
|---|---|
| هیدروژن‌های مشاهده‌نشده | معمولاً قابل مدیریت |
| اتم انتهایی Lys دور از Pocket | اغلب محدود |
| اتم اکسیژن Asp در Pocket | بالقوه زیاد |
| Loop ناقص در دیواره Pocket | زیاد |
| Residue انتهایی دور از Pocket | وابسته به ساختار |

### ۸.۵. بازسازی انتخابی اتم‌های سنگین


```python
# فقط در صورتی که بازسازی
# Missing Residues ضروری تشخیص داده نشده باشد

fixer.missingResidues = {}

fixer.findMissingAtoms()

fixer.addMissingAtoms()

```

این دستور بازسازی Residueهای کاملاً غایب را غیرفعال می‌کند، اما امکان افزودن اتم‌های سنگین ناقص را فراهم می‌سازد.

برای پروژه 6XG5 ابتدا باید موقعیت شش Residue غایب تأیید شود. همچنین خروجی PDBFixer باید از نظر حفظ NADPH، مختصات اجزا و تعداد اتم‌ها کنترل شود.

این قطعه بدون تعریف fixer مستقل قابل اجرا نیست؛ [نسخه اصلاحی](qa/corrected/repair_context.py) با زمینه کامل آزمایش شده است.

## مرحله ۹: تعیین Protonation State با PROPKA

### ۹.۱. چرا از PROPKA استفاده می‌کنیم؟

PROPKA تلاش می‌کند pKa گروه‌های یونش‌پذیر را با توجه به محیط ساختاری پروتئین پیش‌بینی کند.

به این ترتیب می‌توان Residueهایی را شناسایی کرد که وضعیت پروتون‌گیری آن‌ها با حالت معمول اسید آمینه آزاد متفاوت است.

| Residue | pKa پیش‌بینی‌شده | وضعیت احتمالی در pH 7.4 |
|---|---:|---|
| Asp-1 | 3.8 | منفی |
| Asp-2 | 8.1 | عمدتاً پروتون‌دار |
| His-1 | 5.5 | عمدتاً خنثی |
| His-2 | 7.8 | عمدتاً مثبت |
| Lys-1 | 10.4 | مثبت |

شماره‌ها و مقادیر جدول فرضی هستند.

### ۹.۲. نصب

```bash
python -m pip install propka
propka3 --help
```

### ۹.۳. آماده‌سازی ساختار ورودی

برای تحلیل اولیه می‌توان ساختار اصلی را بدون تغییر مختصات به PDB صادر کرد:

```pml
save ~/MolecularDockingMaster/Phase3/02_StructuralAnalysis/complex_for_pka.pdb, complex
```

سپس:

```bash
cd ~/MolecularDockingMaster/Phase3/02_StructuralAnalysis
propka3 complex_for_pka.pdb
```

PROPKA معمولاً گزارشی با پسوند .pka تولید می‌کند.

### کنترل ضروری

باید گزارش اجرای نرم‌افزار بررسی شود تا مشخص گردد اجزای غیرپروتئینی، به‌ویژه NADPH، چگونه در محاسبه لحاظ شده‌اند.

صرف وجود NADPH در فایل ورودی تضمین نمی‌کند که تمام اثرات شیمیایی آن به‌درستی مدل شده باشند.

### ۹.۴. شناسایی Residueهای حساس به pH

اگر pKa یک Residue نزدیک pH آزمایش باشد، ممکن است بررسی چند Protonation State ضرورت پیدا کند.

برای مثال، وقتی pH و pKa برابر باشند:

$$f_{\mathrm{protonated}}=0.5$$

در این شرایط انتخاب فقط یک حالت می‌تواند بخشی از رفتار شیمیایی سیستم را نادیده بگیرد.

## مرحله ۱۰: افزودن هیدروژن با Reduce

### ۱۰.۱. وظیفه Reduce

Reduce برای افزودن هیدروژن و بهینه‌سازی برخی جهت‌گیری‌های گروه‌های قطبی در ساختارهای ماکرومولکولی استفاده می‌شود.

این ابزار می‌تواند در بررسی موارد زیر مفید باشد:

- جهت‌گیری گروه‌های OH.
- جهت‌گیری گروه‌های NH.
- وضعیت برخی Histidineها.
- اصلاح جهت‌گیری Asparagine و Glutamine.
- کاهش بعضی برخوردهای فضایی.

اما Reduce جایگزین کامل پیش‌بینی pKa نیست.

### ۱۰.۲. نصب و بررسی

```bash
mamba install -c conda-forge reduce
reduce -help
```

### ۱۰.۳. اجرای نمونه

پس از آماده‌شدن ساختار سنگین و انتخاب اجزا:

```bash
reduce -BUILD receptor_heavy_atoms.pdb \
  > receptor_hydrogenated.pdb \
  2> reduce_report.log
```

این دستور یک فایل جدید ایجاد می‌کند.

گزینه -BUILD امکان افزودن هیدروژن و برخی اصلاحات جهت‌گیری را فراهم می‌کند.

### کنترل کیفیت

پس از اجرای Reduce باید موارد زیر بررسی شوند:

- آیا NADPH در خروجی حفظ شده است؟
- آیا هیدروژن‌های مورد نیاز NADPH اضافه شده‌اند؟
- آیا گروه‌های قطبی پروتئین تغییر جهت داده‌اند؟
- آیا مختصات اتم‌های سنگین تغییر کرده‌اند؟
- آیا وضعیت Histidineها با تصمیم پژوهشی سازگار است؟

اگر Reduce برای یک جزء غیرپروتئینی اطلاعات شیمیایی کافی نداشته باشد، نباید خروجی آن را بدون بررسی معتبر تلقی کنیم.

**نتیجه آزمون واقعی:** Reduce نصب نشد؛ این دستور موفق اجرا نشده است. افزودن هیدروژن با Meeko انجام شد.

## مرحله ۱۱: تولید دو مدل گیرنده کنترل‌شده

### ۱۱.۱. طراحی علمی

برای تفکیک اثر حضور مستقیم NADPH از اثر تغییر Conformation پروتئین، ابتدا از یک مدل ساختاری مشترک استفاده می‌کنیم.

</div>

```mermaid
flowchart TD
C["Common prepared structure: DHFR + NADPH"] --> A["Model A: Keep NADPH"]
C --> B["Model B: Remove NADPH"]
A --> QA["Receptor A PDBQT"]
B --> QB["Receptor B PDBQT"]
QA --> I["Identical protein coordinates"]
QB --> I
```

<div dir="rtl">

در این طراحی، مختصات و وضعیت پروتون‌گیری پروتئین در دو مدل ثابت نگه داشته می‌شوند.

این روش اثر حذف مستقیم کوفاکتور از یک مدل ثابت را بررسی می‌کند.

در یک مطالعه تکمیلی می‌توان Protonation State را برای مدل فاقد NADPH دوباره محاسبه کرد، اما آن مطالعه باید به‌عنوان تحلیل جداگانه گزارش شود.

### ۱۱.۲. تولید مدل‌ها در PyMOL

پس از اصلاح و تأیید ساختار مشترک:


```pml
load prepared_common.pdb, prepared

select common_protein, prepared and polymer.protein

select common_nadph, prepared and resn NDP

create receptor_A, common_protein or common_nadph

create receptor_B, common_protein

save dhfr_with_nadph.pdb, receptor_A

save dhfr_without_nadph.pdb, receptor_B

```

این نمونه برای یک مدل بدون آب ساختاری نوشته شده است.

اگر آب‌هایی برای حفظ انتخاب شوند، باید همان آب‌ها در هر دو مدل قرار گیرند.

### چرا مدل‌ها را جداگانه Minimize نمی‌کنیم؟

اگر مدل A و مدل B به‌صورت مستقل Minimize شوند، ممکن است تفاوت‌های زیر ایجاد شوند:

- تغییر موقعیت زنجیره‌های جانبی.
- تغییر هندسه Pocket.
- تغییر موقعیت هیدروژن‌ها.
- تغییر آرایش Backbone.

در این صورت اختلاف نتایج دیگر صرفاً ناشی از حضور یا نبود NADPH نخواهد بود.

بنابراین در مقایسه اولیه، مختصات پروتئین ثابت نگه داشته می‌شوند.

## مرحله ۱۲: تبدیل گیرنده به PDBQT

### ۱۲.۱. استفاده از Meeko

Meeko یکی از ابزارهای جدید آماده‌سازی ورودی موتورهای AutoDock است.

```bash
python -m pip install meeko
mk_prepare_receptor.py --help
python -m pip show meeko
```

گزینه‌های خط فرمان Meeko ممکن است میان نسخه‌ها متفاوت باشند. بنابراین ابتدا باید خروجی --help بررسی شود.

### نمونه دستور برای گیرنده پروتئینی

در نسخه‌هایی که گزینه‌های زیر را پشتیبانی می‌کنند:

```bash
mk_prepare_receptor.py \
  --read_pdb dhfr_without_nadph.pdb \
  -o dhfr_without_nadph \
  -p
```

هدف، تولید فایل گیرنده PDBQT است.

### مشکل احتمالی NADPH

گیرنده دارای NADPH یک حالت پیچیده‌تر است.

ممکن است Meeko برای Residue با شناسه NDP به Template اختصاصی نیاز داشته باشد.

بنابراین نباید برای عبور از خطا، گزینه حذف Residueهای نامعتبر را بدون بررسی فعال کنیم.

اگر NDP از خروجی حذف شود، مدل A عملاً به مدل دیگری تبدیل خواهد شد.

### ۱۲.۲. راهبرد جایگزین

در صورت نبود Template معتبر برای NADPH:

۱. پروتئین به‌صورت مستقل آماده شود.

۲. شیمی NADPH با استفاده از Chemical Component Dictionary بررسی شود.

۳. Protonation State، Formal Charge، Bond Order و Stereochemistry آن تعیین شوند.

۴. NADPH به PDBQT مناسب برای جزء صلب تبدیل شود.

۵. اتم‌های NADPH در چارچوب مختصاتی اصلی به گیرنده اضافه شوند.

۶. فایل ترکیبی با موتور داکینگ و کنترل نوع اتم‌ها اعتبارسنجی شود.

این مسیر به معنی کنار هم قراردادن مکانیکی دو فایل PDBQT نیست. رکوردهای Torsion Tree مربوط به لیگاند انعطاف‌پذیر باید به‌درستی مدیریت شوند.

تا زمانی که نسخه نرم‌افزار و وضعیت Template مربوط به NADPH مشخص نشده باشد، دستور قطعی برای تولید گیرنده دارای کوفاکتور ارائه نمی‌کنیم.

**نتیجه واقعی:** Meeko 0.9.0 با template NDP موفق شد و هر ۴۸ اتم سنگین NADPH حفظ شدند. [فایل A](qa/outputs/dhfr_with_nadph.pdbqt) و [فایل B](qa/outputs/dhfr_without_nadph.pdbqt) قابل دریافت‌اند.

## مرحله ۱۳: محاسبه واقعی Grid Box

برای جلوگیری از حدس‌زدن مختصات، Grid Box را مستقیماً از فایل mmCIF و مختصات Trimethoprim محاسبه می‌کنیم.

### ۱۳.۱. دو روش تعیین مرکز

روش اول: Geometric Centroid

$$C_x=\frac{1}{N}\sum_i x_i$$

روش دوم: Bounding Box Center

$$C_x=\frac{x_{\max}+x_{\min}}{2}$$

این دو مرکز لزوماً یکسان نیستند.

برای ساخت جعبه‌ای که تمام مختصات لیگاند را با حاشیه متقارن پوشش دهد، Bounding Box Center انتخاب مستقیم‌تری است.

### ۱۳.۲. اسکریپت محاسبه Grid

نام فایل calculate_grid.py.


```python
from pathlib import Path

import numpy as np
import pandas as pd

from Bio.PDB.MMCIF2Dict import MMCIF2Dict

ROOT = (
    Path.home()
    / "MolecularDockingMaster"
    / "Phase3"
)

source = ROOT / "01_OriginalStructure" / "6XG5.cif"

out = ROOT / "06_Grid"
out.mkdir(parents=True, exist_ok=True)

cif = MMCIF2Dict(str(source))

df = pd.DataFrame({
    "residue": cif["_atom_site.label_comp_id"],
    "element": cif["_atom_site.type_symbol"],
    "chain": cif["_atom_site.label_asym_id"],
    "resi": cif["_atom_site.auth_seq_id"],
    "icode": cif["_atom_site.pdbx_PDB_ins_code"],
    "model": cif["_atom_site.pdbx_PDB_model_num"],
    "altloc": cif["_atom_site.label_alt_id"],
    "x": cif["_atom_site.Cartn_x"],
    "y": cif["_atom_site.Cartn_y"],
    "z": cif["_atom_site.Cartn_z"]
})

ligand = df[
    (df["residue"] == "TOP")
    &
    (~df["element"].str.upper().isin(["H", "D"]))
].copy()

if ligand.empty:
    raise ValueError("TOP not found")

instances = ligand[
    ["chain", "resi", "icode", "model"]
].drop_duplicates()

if len(instances) != 1:
    raise ValueError(
        "Select one ligand instance first"
    )

if (~ligand["altloc"].isin([".", "?"])).any():
    raise ValueError(
        "Resolve alternate ligand conformations first"
    )

xyz = ligand[
    ["x", "y", "z"]
].astype(float).to_numpy()

centroid = xyz.mean(axis=0)

minimum = xyz.min(axis=0)
maximum = xyz.max(axis=0)

bbox_center = (minimum + maximum) / 2

span = maximum - minimum

margin = 5.0

size = span + 2 * margin

print("Heavy atoms:", len(xyz))

print("Geometric centroid:", centroid)
print("Bounding-box center:", bbox_center)
print("Ligand dimensions:", span)
print("Grid dimensions:", size)
print("Grid volume:", np.prod(size))

config = (
    f"center_x = {bbox_center[0]:.3f}\n"
    f"center_y = {bbox_center[1]:.3f}\n"
    f"center_z = {bbox_center[2]:.3f}\n"
    f"size_x = {size[0]:.3f}\n"
    f"size_y = {size[1]:.3f}\n"
    f"size_z = {size[2]:.3f}\n"
)

(out / "grid_config.txt").write_text(config)

print("\nVINA GRID CONFIGURATION\n")
print(config)

```

```bash
python 06_Grid/calculate_grid.py
```

خروجی grid_config.txt است.

حاشیه 5 Å یک فرض اولیه آموزشی است، نه اندازه اعتبارسنجی‌شده Grid.

## مرحله ۱۴: اعتبارسنجی فایل‌های PDBQT

### ۱۴.۱. سطوح کنترل کیفیت

اعتبارسنجی گیرنده باید حداقل در چهار سطح انجام شود.

| سطح | توضیح |
|---|---|
| File integrity | خوانایی فایل، مختصات معتبر و رکوردهای صحیح |
| Structural integrity | حفظ اجزا، هندسه و مختصات پروتئین |
| Chemical integrity | پروتون‌گیری، هیدروژن‌ها و Atom Type |
| Docking validation | خواندن توسط موتور، Redocking و تحلیل Pose |

### ۱۴.۲. بررسی اولیه فایل

```bash
ls -lh *.pdbqt
head -n 10 dhfr_with_nadph.pdbqt
grep -cE '^(ATOM|HETATM)' dhfr_with_nadph.pdbqt
grep -cE '^(ATOM|HETATM)' dhfr_without_nadph.pdbqt
grep 'NDP' dhfr_with_nadph.pdbqt | head
```

اگر نام Residue در فرایند تبدیل تغییر کرده باشد، نبود NDP در این جست‌وجو به‌تنهایی اثبات حذف کوفاکتور نیست. باید تطابق مختصاتی و شیمیایی نیز بررسی شود.

### ۱۴.۳. بررسی یکسان‌بودن مختصات پروتئین

برای دو مدل کنترل‌شده، انتظار داریم مختصات اتم‌های سنگین پروتئین یکسان باشند.

$$RMSD=\sqrt{\frac{1}{N}\sum_{i=1}^{N}\|\mathbf r_{i,A}-\mathbf r_{i,B}\|^2}$$

در این مقایسه نباید قبل از محاسبه RMSD ساختارها را Superimpose کنیم؛ زیرا هدف بررسی حفظ دقیق چارچوب مختصاتی مشترک است.


```python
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

```

این اسکریپت برای دو فایل PDB تک‌مدلی و فاقد AltLoc حل‌نشده طراحی شده است.

برای کنترل کامل باید پس از تبدیل به PDBQT نیز تطابق مختصات، Atom Type و وضعیت شیمیایی پروتئین بررسی شود.

### ۱۴.۴. آزمون خوانایی توسط Vina

پس از آماده‌شدن گیرنده و لیگاند فاز دوم، می‌توان یک آزمون اولیه انجام داد:

```bash
vina \
  --receptor dhfr_without_nadph.pdbqt \
  --ligand trimethoprim.pdbqt \
  --config grid_config.txt \
  --score_only
```

این دستور برای ارزیابی اولیه خوانایی ورودی و امتیازدهی به مختصات موجود است.

موفقیت آن به معنی صحت علمی گیرنده یا موفقیت Redocking نیست.

اگر لیگاند ورودی در چارچوب مختصاتی ساختار بلوری قرار نداشته باشد، امتیاز حاصل نیز تفسیر ساختاری مناسبی نخواهد داشت.

در محیط آزمون CLI در دسترس نبود؛ [نسخه Python API](qa/corrected/validate_pair.py) اجرا شد.

## مرحله ۱۵: طراحی آزمایش مقایسه‌ای نهایی

برای فازهای آتی، چهار گروه محاسباتی می‌توان تعریف کرد.

| گروه | NADPH | آب‌های منتخب |
|---|---|---|
| A1 | دارد | ندارد |
| A2 | دارد | دارد |
| B1 | ندارد | ندارد |
| B2 | ندارد | دارد |

این طراحی امکان بررسی حساسیت نتایج نسبت به حضور کوفاکتور و آب‌های ساختاری را فراهم می‌کند.

البته گروه‌های دارای آب تنها در صورتی اجرا می‌شوند که آب‌های مناسب شناسایی و از نظر شیمیایی آماده شده باشند.

### خروجی‌های مورد مقایسه

- Docking Score.
- RMSD نسبت به لیگاند بلوری.
- تعداد Poseهای معتبر.
- الگوی برهم‌کنش‌ها.
- برخوردهای فضایی.
- تکرارپذیری میان Random Seedهای مختلف.
- تغییر موقعیت لیگاند نسبت به NADPH.

### نکته آماری

اجرای چندباره Vina با Random Seed متفاوت، تغییرپذیری الگوریتم جست‌وجو را بررسی می‌کند. این تکرارها معادل نمونه‌های زیستی مستقل نیستند و نباید به‌عنوان Biological Replicates تفسیر شوند.

## پروتکل نهایی و چک‌لیست

- [ ] فایل اصلی mmCIF بدون تغییر نگهداری شده است.
- [ ] شناسه زنجیره‌ها و Entityها تأیید شده‌اند.
- [ ] Biological Assembly بررسی شده است.
- [ ] Missing Residues شناسایی شده‌اند.
- [ ] Missing Atoms بررسی شده‌اند.
- [ ] Alternate Locations مدیریت شده‌اند.
- [ ] آب‌های ساختاری ارزیابی شده‌اند.
- [ ] نقش یون‌ها و اجزای بلورسازی بررسی شده است.
- [ ] لیگاند بلوری با مختصات اصلی استخراج شده است.
- [ ] وضعیت NADPH مستند شده است.
- [ ] pH و Protonation States تعیین شده‌اند.
- [ ] Histidine Tautomers بررسی شده‌اند.
- [ ] هیدروژن‌ها به‌درستی اضافه شده‌اند.
- [ ] Atom Types اعتبارسنجی شده‌اند.
- [ ] فایل PDBQT توسط موتور قابل خواندن است.
- [ ] مختصات پروتئین در دو مدل کنترل شده‌اند.
- [ ] Grid Box بر اساس شواهد ساختاری تعیین شده است.
- [ ] نسخه نرم‌افزارها و پارامترها ثبت شده‌اند.
- [ ] Redocking برای اعتبارسنجی طراحی شده است.
- [ ] تمام تصمیم‌های آماده‌سازی مستند شده‌اند.

## ساختار آموزشی پیشنهادی فایل‌ها

```text
Phase3/
├── 01_OriginalStructure/
│   └── 6XG5.cif
├── 02_StructuralAnalysis/
│   ├── inspect_structure.py
│   └── structure_report.txt
├── 03_ReferenceLigand/
│   └── trimethoprim_crystal.pdb
├── 04_PreparedStructures/
│   ├── dhfr_with_nadph.pdb
│   └── dhfr_without_nadph.pdb
├── 05_Receptors/
│   ├── dhfr_with_nadph.pdbqt
│   └── dhfr_without_nadph.pdbqt
├── 06_Grid/
│   └── grid_config.txt
└── 07_Validation/
    └── quality_control.md
```

برای مسیر واقعی فایل‌های آزموده‌شده در مخزن، [qa/QA_report.md](qa/QA_report.md) را بخوانید.

[تمرین‌های جامع](exercises.md) | [نتایج واقعی](results.md)
</div>
