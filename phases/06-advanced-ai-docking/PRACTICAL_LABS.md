# آزمایشگاه‌های عملی فاز ششم

## راهبرد اجرای قابل بازتولید
هیچ دستورالعمل نصب نباید وابسته به GPU یا نسخه خاص یک کاربر باشد. پیش از نصب:
1. `git rev-parse HEAD` برای ثبت نسخه Source.
2. بررسی `environment.yml` و نسخه CUDA.
3. `python -m pip check` و آزمون واقعی عملیات GPU.
4. ثبت `sha256sum` فایل‌ها و Model Checkpoint.
5. اجرای تست کوچک روی CPU/GPU پیش از Batch.

## پروژه 6XG5 و 4KM2
```bash
mkdir -p phase06/{raw,receptors,ligands,config,results,logs,analysis}
curl -fL https://files.rcsb.org/download/6XG5.pdb -o phase06/raw/6XG5.pdb
curl -fL https://files.rcsb.org/download/4KM2.pdb -o phase06/raw/4KM2.pdb
```
خروجی‌ها فقط پس از ارزیابی Chain، Alternate Locations، Missing Atoms و کوفاکتور معتبر می‌شوند.

### PyMOL — استخراج Protein و Ligand
```python
load phase06/raw/6XG5.pdb, ecoli
load phase06/raw/4KM2.pdb, mtb
save phase06/receptors/6XG5_protein.pdb, ecoli and polymer.protein
save phase06/receptors/4KM2_protein.pdb, mtb and polymer.protein
save phase06/ligands/6XG5_TOP.pdb, ecoli and resn TOP
save phase06/ligands/4KM2_TOP.pdb, mtb and resn TOP
```
برای مرجع SDF، Bond Order را با Chemical Component Dictionary (CCD: TOP) اصلاح و تطبیق اتم‌ها را کنترل کنید. `TOP_ideal.sdf` مختصات بلوری جایگزین نیست.

## GNINA
```bash
gnina --help
gnina -r receptor.pdb -l ligand.sdf --autobox_ligand reference.sdf \
 --cnn_scoring none --seed 101 --num_modes 20 --out classical.sdf
gnina -r receptor.pdb -l ligand.sdf --autobox_ligand reference.sdf \
 --cnn_scoring rescore --seed 101 --num_modes 20 --out cnn_rescore.sdf
```
فایل Ligand مستقل از Pose بلوری آماده شود. آزمایش Known-site را از Blind جدا کنید؛ `--autobox_ligand reference.sdf` اطلاعات Pocket مرجع را وارد می‌کند.

## DiffDock-L
```bash
git clone https://github.com/gcorso/DiffDock.git
cd DiffDock
git rev-parse HEAD
conda env create -f environment.yml
conda activate diffdock
python -m inference --help
```
**هشدار:** محیط منتشرشده ممکن است PyTorch/CUDA قدیمی داشته باشد و روی معماری GPU تازه سازگار نباشد؛ نصب کورکورانه Driver یا Toolkit نکنید. Compatibility و Checkpointهای نسخه را بررسی کنید.

```bash
python -m inference --config default_inference_args.yaml \
 --complex_name 6XG5_TMP --protein_path /absolute/path/6XG5_protein.pdb \
 --ligand_description 'COc1cc(Cc2cnc(N)nc2N)cc(OC)c1OC' \
 --samples_per_complex 20 --out_dir /absolute/path/results
```
با توجه به نسخه، فایل `rank1.sdf` ممکن است کپی `rank1_confidence*.sdf` باشد؛ دو بار نشمارید.

## Flexible Vina
برای نسخه Meeko نصب‌شده:
```bash
mk_prepare_receptor.py --help
mk_prepare_ligand.py --help
```
پس از استخراج Residueهای مجاز، فایل‌های rigid/flex PDBQT را جدا تولید کنید. مثال موتور:
```bash
vina --receptor receptor_rigid_part.pdbqt \
 --flex receptor_flex_part.pdbqt --ligand trimethoprim.pdbqt \
 --config box.txt --exhaustiveness 32 --num_modes 20 \
 --seed 101 --out flexible_101.pdbqt
```
جزئیات CLI برای نسخه Meeko و انتخاب واقعی Residueها نیازمند بررسی مستقیم است؛ نام‌های بالا Placeholder هستند.

## Ensemble Docking
ساختارهای یک پروتئین یکسان را بر اساس Pocket و Backbone align کنید. برای MD، PBC correction، هماهنگی واحد nm/Å و Pocket Clustering ضروری است؛ 6XG5 و 4KM2 را به دلیل تفاوت گونه، یک Ensemble مشترک ننامید.

## گزارش اجرا
```text
run_id, target, engine, protocol, replicate, seed,
receptor_hash, ligand_hash, software_commit, model_hash,
status, runtime_seconds, output_paths
```

**وضعیت این شاخه:** دستورات نمونه آموزشی هستند؛ اجرای واقعی و صحت خروجی آن‌ها در این نوبت بررسی نشده است.
