# درس‌نامه فاز ۰۶ — دروس ۲۸ تا ۴۰

## ۲۸. Flexible Docking
گیرنده صلب تنها یک Conformation از Ensemble واقعی پروتئین را نمایش می‌دهد. درجات آزادی لیگاند: سه انتقال، سه چرخش و تعداد Torsionهای قابل‌چرخش. تغییرات گیرنده شامل Rotamerهای Side Chain، Loop، Backbone و حرکات Domain است. افزودن Residueهای متحرک فضای جست‌وجو را بزرگ می‌کند و الزاماً Accuracy را افزایش نمی‌دهد.

**تمرین:** با لیگاند دارای ۷ Torsion و ۴ Residue هرکدام با ۲ زاویه χ، درجات آزادی ساده برابر ۳+۳+۷+۸=۲۱ است.

## ۲۹. Induced Fit و Conformational Selection
Lock-and-key فقط مدل مفهومی اولیه است. Induced Fit تغییر ساختار پس از تعامل را توصیف می‌کند؛ Conformational Selection انتخاب حالتی از Ensemble پیش‌موجود است. هر دو مکانیسم می‌توانند در اتصال واقعی سهم داشته باشند. تفاوت دو ساختار بلوری اثبات مکانیسم نیست.

**تمرین:** برای استنتاج مکانیسم به داده‌های دینامیک/سینتیک و طراحی مستقل، نه صرفاً RMSD دو PDB، نیاز داریم.

## ۳۰. Ensemble Docking
مجموعه ساختارها را از Crystal، NMR، MD یا مدل معتبر استخراج کنید. پیش از Docking، هم‌ترازی، کنترل زنجیره‌ها، Cluster بر اساس Pocket و انتخاب Representative ضروری است. امتیازهای Docking در گیرنده‌های متفاوت لزوماً قابل مقایسه مستقیم نیستند.

**تمرین:** ساختارهای 6XG5 و 4KM2 از گونه‌های متفاوت‌اند و Ensemble یک پروتئین واحد نیستند.

## ۳۱. روش‌های خاص
Covalent Docking مدل تشکیل پیوند شیمیایی است و برای TMP–DHFR فرض پیش‌فرض نیست. Water-mediated Interactions، ساختار آب‌های محافظت‌شده، هماهنگی فلز و حضور کوفاکتور می‌توانند مدل اتصال را تغییر دهند. سیاست حذف/حفظ باید از ساختار و آزمایش قابل دفاع باشد.

**تمرین:** در 4KM2 وجود ATR به جای NADPH کامل باید در مقایسه ثبت شود.

## ۳۲. مقایسه موتورهای Docking
- **AutoDock4:** جست‌وجوی کلاسیک و امتیازدهی تجربی.
- **AutoDock Vina:** جست‌وجوی Stochastic و Optimization و Scoring تقریبی.
- **Smina/Vinardo:** مشتقات/توابع امتیازدهی دیگر.
- **GNINA:** جست‌وجوی مرتبط با خانواده Vina/Smina همراه با CNN-based Scoring و Refinement.
- **DiffDock-L:** تولید Pose با Diffusion و رتبه‌بندی با Confidence Model.

**مهم:** Pose generation، Ranking، Affinity prediction و Confidence چهار مسئله مجزا هستند. امتیاز Vina و CNNscore و DiffDock confidence را مستقیم جمع یا میانگین نگیرید.

## ۳۳. معماری GNINA
پروتئین و لیگاند در کانال‌های 3D Grid/Voxel نمایش داده می‌شوند. لایه‌های Convolution الگوهای محلی را یاد می‌گیرند. GNINA می‌تواند rescoring یا refinement انجام دهد؛ شبکه CNN الزاماً مولد مستقلی مانند DiffDock نیست. گزینه‌های scoring در نسخه‌های متداول: none، rescore، refinement و all.

**مهم:** CNNscore، CNNaffinity و RMSD یک معنا ندارند. داده‌های Decoy، Bias مجموعه آموزشی و OOD باید لحاظ شوند.

## ۳۴. آزمایش عملی GNINA
موتور را از GitHub رسمی و نسخه سازگار سیستم دریافت و با `gnina --help` بررسی کنید. سه آزمایش با Receptor/Ligand یکسان: `--cnn_scoring none`، `rescore` و `refinement`. خروجی‌های SDF را برای Top-1 و Top-5، RMSD و Pose Validity بررسی کنید. Control منفی، Seedها و زمان اجرای واقعی را ثبت کنید.

نمونه فرمان **وابسته به CLI نسخه نصب‌شده**:
```bash
gnina -r receptor.pdb -l ligand.sdf --autobox_ligand reference.sdf \
  --cnn_scoring rescore --exhaustiveness 32 --num_modes 20 \
  --seed 2026 --out poses.sdf
```
**محدودیت:** استفاده از مرجع برای تعیین Pocket در Known-site مجاز است، اما باید گزارش شود؛ Blind Docking نیست.

## ۳۵. مبانی Diffusion Models
مدل‌های مولد از فرایند تخریب داده (forward diffusion) و بازسازی احتمالاتی (reverse diffusion) استفاده می‌کنند. DDPM کلاسیک روی فضای Euclidean معرفی می‌شود؛ آن را با جزئیات DiffDock یکی نگیرید. فضای جست‌وجوی Pose شامل translation در R³، rotation در SO(3)، و torsionهاست. Equivariance به Transformهای هندسی اهمیت دارد.

```python
import numpy as np
rng=np.random.default_rng(2026)
x0=np.array([[1.,0.],[-1.,0.]])
alpha_bar=0.45
xt=np.sqrt(alpha_bar)*x0+np.sqrt(1-alpha_bar)*rng.normal(size=x0.shape)
print(xt)
```
این مثال تنها Forward Noising آموزشی است؛ کد DiffDock نیست.

## ۳۶. معماری DiffDock-L
گراف مولکولی، Message Passing هندسی، Score Model برای حرکت در Translation/Rotation/Torsions و Confidence Model برای رتبه‌بندی Poseها. خروجی Confidence لزوماً احتمال کالیبره‌شده یا انرژی آزاد اتصال نیست. Sampling بیشتر تنها با فرض استقلال می‌تواند احتمال کشف یک Pose موفق را طبق `1-(1-p)^n` افزایش دهد؛ نمونه‌های Diffusion معمولاً مستقل کامل نیستند.

## ۳۷. اجرای DiffDock-L
README و `environment.yml` رسمی را برای Commit انتخاب‌شده بررسی کنید. Conda/Docker و سازگاری CUDA/GPU را قبل از اجرا آزمون کنید. ورودی Protein PDB و لیگاند SMILES/SDF را آماده کنید. Inference عمومی در نسخه‌هایی از مخزن دارای پارامترهای `--config`، `--protein_path`، `--ligand_description`، `--samples_per_complex`، `--out_dir` است. هر پارامتر باید با `python -m inference --help` کنترل شود.

```bash
python -m inference --config default_inference_args.yaml \
 --complex_name 6XG5_TMP --protein_path 6XG5_protein.pdb \
 --ligand_description 'COc1cc(Cc2cnc(N)nc2N)cc(OC)c1OC' \
 --samples_per_complex 20 --out_dir results/
```
کوفاکتورهای غیرپروتئینی ممکن است در پردازش استاندارد پروتئین حذف شوند. در صورت عدم اثبات پشتیبانی، آن‌ها را ورودی مدل فرض نکنید؛ برخورد خروجی با NADPH را جداگانه بسنجید.

## ۳۸. ارزیابی AI Docking
**Sampling failure:** هیچ Pose در آستانه RMSD موفق قرار ندارد. **Ranking failure:** Pose موفق تولید شده ولی بالاترین رتبه نیست. معیارها: Top-k، Best RMSD، Symmetry-corrected RMSD، PoseBusters، Clash، Strain، Hydrogen Bonds، Interaction Fingerprints، Calibration و Dataset-level generalization.

```
Top-k success = تعداد کمپلکس‌هایی که در k Pose اول حداقل یک RMSD ≤2Å دارند / کل کمپلکس‌ها
```
RMSD بدون هم‌ترازی مستقل لیگاند پس از هم‌ترازی گیرنده و با نگاشت اتمی/تقارن انجام شود.

## ۳۹. پروژه مقایسه‌ای دو DHFR
پروتکل A: Known-site Vina/GNINA با Grid حول لیگاند بلوری. پروتکل B: Blind Vina/GNINA/DiffDock-L در حد پشتیبانی ابزار. پروتکل C: Sensitivity به آب/کوفاکتور در موتورهای پشتیبانی‌شده. برای ۲ گیرنده × ۳ موتور × ۵ تکرار = ۳۰ اجرای برنامه‌ریزی‌شده در پروتکل B. شکست‌ها نیز در مخرج موفقیت کل Pipeline باقی بمانند.

نتیجه واقعی بدون اجرای محاسبات و بررسی Log و Pose گزارش نمی‌شود.

## ۴۰. تفسیر پژوهشی و گزارش
پنج Seed روی یک گیرنده، پنج نمونه مستقل زیستی ایجاد نمی‌کند (Pseudoreplication). Affinity/IC50/Ki/Kd و Confidence مترادف نیستند. `ΔG°=RT ln(Kd/C°)` با حالت استاندارد مناسب، رابطه ترمودینامیکی است و نباید روی Vina Score خام اعمال شود. آزمون زوجی، CI، Multiple-testing adjustment و Sensitivity Analysis برای Benchmarkهای بزرگ‌تر لازم‌اند.

### بخش‌های تکمیلی 40.A تا 40.H
- **40.A Flexible Receptor:** انتخاب Residueها با Pocket و Rotamer evidence؛ مقایسه Rigid و Flexible با بودجه جست‌وجوی کنترل‌شده. اختلاف زاویه: `abs((b-a+180)%360-180)`.
- **40.B Ensemble Lab:** MD pocket clustering و Conformer selection؛ مقایسه جمعیت خوشه‌ها با Score خام معادل محاسبه ΔG نیست.
- **40.C Crystal Reference:** CCD ligand template، AssignBondOrdersFromTemplate، عدم جابه‌جایی مختصات و کنترل Microstate.
- **40.D Pipeline:** Manifest، Adapterهای جدا، ثبت Seed/Runtime/Return Code/Output Integrity.
- **40.E Validation:** Chemical identity، PoseBusters، Ligand strain، Interaction precision/recall، ligand–cofactor clash.
- **40.F Statistics:** Overall vs Conditional Success، Wilson CI، Paired Bootstrap، Holm adjustment و Sensitivity.
- **40.G Worked exercises:** پاسخ‌های منتخب در EXERCISES.md.
- **40.H Final assessment:** معیارهای تسلط و چک‌لیست عملی در EXERCISES.md.

> یادداشت انتقال: درس‌های ۲۸ تا ۳۳ و بخشی از ۳۴ تا ۳۶ در این فایل از خلاصه‌های در دسترس بازسازی شده‌اند؛ متن کامل اولیه این درس‌ها به‌صورت لفظ‌به‌لفظ منتقل نشده است. به‌همین دلیل این فایل نباید به‌عنوان آرشیو کامل گفتگو معرفی شود.
