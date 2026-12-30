# گزارش QA فاز سوم — 6XG5
تاریخ: 2026-12-31. محدوده: همین گفت‌وگو، درس‌های ۱۲–۱۶. فایل ورودی کاربر از Library، 352164 بایت، SHA-256:
`cfd594bfbb9df0bf56673ccc7c74369744dade11ba85cdbab2a24e70afed8595`

## روش
متن شش قطعه Python از درس‌نامه در original/ رونویسی شد (بدون تغییر عمدی متن کد). هر کدام مستقل در فرایند Python اجرا شد. دستورات PyMOL طبق متن در دو PML ثبت شده‌اند؛ دستورات وابسته در همان نشست به‌ترتیب اجرا شدند. HOME آزمایشی برای حفظ مسیر اصلی اسکریپت‌ها بدون تغییر کد استفاده شده است. اجرای اولیه با HOME آزمایشی باعث ناپدید شدن user-site شد؛ پس از تنظیم PYTHONUSERBASE، اجرای مستقل ثبت‌شده در python_initial_status.txt معتبر است. کدهای اصلاحی در corrected/ و لاگ واقعی در logs/ است. replay.sh مسیر نهایی را بازسازی می‌کند؛ خود فایل replay به‌صورت یکپارچه اجرا نشده، اما قطعات آن در این نوبت اجرا شده‌اند.

## نتیجه آزمون نسخه اولیه
| آزمون | نتیجه واقعی | شواهد |
|---|---|---|
| inspect_structure.py | PASS | original_inspect_structure.py.log |
| analyze_binding_site.py | PASS | original_analyze_binding_site.py.log؛ CSV |
| calculate_grid.py | PASS | original_calculate_grid.py.log |
| PDBFixer inspection | PASS | original_pdbfixer_inspect.py.log |
| PDBFixer fragment | FAIL مستقل: NameError (fixer تعریف نشده)؛ PASS در context مناسب | original_pdbfixer_repair_fragment.py.log؛ repair_context.log |
| RMSD script | FAIL اولیه: فایل‌ها هنوز تولید نشده؛ PASS پس از تولید | original_compare_coordinates.py.log؛ original_compare_coordinates_retest.log؛ corrected_compare_coordinates.log |
| PyMOL structural commands | PARTIAL: دستور multiline bridge_candidates دارای syntax error حتی با exit 0؛ اصلاح یک‌خطی PASS | original_pymol.log، corrected_pymol.log |
| PyMOL create models | PASS روی intermediate سنگین؛ سپس روی ساختار دارای OXT | original_create_models.log، corrected_create_models.log |
| PROPKA original | PASS اجرایی؛ ورودی دارای AltLoc مخلوط، نتیجه نهایی علمی نیست | original_propka.log، فایل .pka اصلی |
| PROPKA corrected A/B | PASS اجرایی | outputs/dhfr_with_nadph.pka، outputs/dhfr_without_nadph.pka |
| Reduce -BUILD | BLOCKED: executable موجود نیست و apt و mamba ناموفق | original_reduce.log، apt_reduce.log، original_mamba_attempt.log |
| Meeko protein | PASS | original_meeko_protein.log |
| Meeko NDP | PASS؛ template CCD برای NDP | meeko_complex_attempt.log |
| Vina CLI --score_only | BLOCKED: executable در PATH نیست؛ Python Vina 1.2.7 نصب و امتیازدهی اجرا شد | original_vina_cli.log، validate_pair_retest.log |
| دستورات بررسی فایل، نسخه، شمارش | اجرا شده؛ conda/mamba نصب نیستند | original_shell_checks.log، original_pdbqt_shell_checks.log |
| Open Babel | نسخه CLI بررسی شد؛ درس‌نامه دستور مشخص تبدیل نداشت؛ در آماده‌سازی نهایی استفاده نشده | python_version.txt |
دستورات نصب اصلی conda/mamba در محیط حاضر قابل استفاده نبودند؛ نصب جایگزین با pip موفق بود. نصب apt برای چهار بسته خطای Unable to locate package داد. نمونه‌های فرضی متنی و رکوردهای PDB آموزشی اسکریپت اجرایی نیستند؛ فرمان حذف مکانیکی HETATM به عنوان مثال ضدالگو فقط در ممیزی آموزشی مطرح است، نه پروتکل.

## یافته‌های علمی
- 1543 رکورد اتمی؛ 1332 رکورد پروتئینی شامل 65 رکورد A و 65 رکورد B؛ 1267 اتم سنگین پس از انتخاب A. TMP=21، NDP=48، GOL=6، CL=1، HOH=135. PyMOL count_atoms برای پروتئین 1338 گزارش کرد، اما فایل PDB صادرشده 1332 رکورد ATOM دارد؛ شمارش مرجع از mmCIF است.
- HIS160–165 مستقیماً در _struct_ref_seq_dif.details به عنوان expression tag ثبت شده‌اند؛ بازسازی نکردیم. بعد از حذف tag، PDBFixer اتم OXT ترمینال ARG159 را افزود؛ 1268 اتم سنگین. فاقد missing heavy atom دیگر طبق PDBFixer. Meeko نام O/OXT را جابه‌جا کرد؛ آزمون سخت‌گیر اولیه شکست خورد، سپس موقعیت هر دو اکسیژن را مطابق مرجع تأیید کردیم.
- AltLoc A و B اشغال برابر دارند؛ A صرفاً انتخاب آموزشی، B نیز به عنوان intermediate سنگین ذخیره شده و آماده‌سازی شیمیایی و امتیازدهی B انجام نشده. برای استنتاج پژوهشی بررسی هر دو لازم است.
- 12/17/22 residue در شعاع‌های 4/5/6 Å؛ چهار نامزد آب 415، 452، 465، 497. معیار هندسی نه اثبات پیوند H. در دو گیرنده خشک یکسان آب/GOL/CL حذف شده‌اند؛ مدل خشک فقط baseline است، آب‌های حفظ‌شده آزمون نشده‌اند.
- Grid مرکز [-7.3195,28.499,18.303] و ابعاد [16.629,18.642,16.408] Å، حاشیه 5 Å. کد اصلی مرکز X را به -7.319 گرد کرد (اختلاف کمتر از 0.001 Å)؛ همین config به Vina داده شد.
- PROPKA در مدل A: Asp27=6.11؛ His45=5.71، His114=6.49، His124=6.90، His141=7.06، His149=5.97؛ در مدل B: Asp27=5.88؛ His141=7.07. محاسبات pKa پیش‌بینی هستند، نه تعیین قطعی microstate. Meeko template پیش‌فرض را به کار برده؛ پنج Histidine در حالت HIE قرار گرفته‌اند. pH 7.4 فرض آموزشی است؛ pKaهای نزدیک آن، وضعیت فسفات NADPH و tautomer هیستیدین‌ها نیاز به تحلیل جداگانه دارند. Reduce انجام نشد؛ هیدروژن‌ها با Meeko تولید شده‌اند.
- NDP با template CCD، 48 اتم سنگین + 7 H قطبی؛ جمع بار PDBQT = -4.0؛ همه مختصات سنگین NDP مطابق PDB مرجع. شیمی گروه‌های فسفات و بار -4 یک مدل فرضی متعارف است و با وجود پیش‌بینی pKa نزدیک pH آزمایش، نیاز به آزمون microstate مستقل دارد. نام بعضی Hها با اتم والد عدد متفاوت دارد؛ نزدیک‌ترین اتم‌های سنگین و طول پیوند در output_audit.log بررسی شد.
- 1531 رکورد پروتئینی PDBQT در دو مدل دقیقاً برابر (به جز serial که مقایسه نشده). RMSD مرجع پس از تطابق اکسیژن‌های معادل = 0.000 Å، RMSD سنگین NADPH=0.000 Å. فایل A دارای 1586 رکورد، فایل B دارای 1531 رکورد. این دو مدل matched fixed-conformation هستند؛ B ساختار تجربی Apo نیست.
- TMP خنثی مرجع، 21 اتم سنگین، فرمول C14H18N4O3 از پیوندهای ثبت‌شده در همان mmCIF؛ هیدروژن‌ها با RDKit و PDBQT با Meeko. وضعیت پروتون‌دار TMP به صورت جداگانه آزمایش نشده.
- Vina Python score-only برای pose بلوری: A=-7.782، B=-6.640 kcal/mol. اختلاف 1.142 معادل انرژی آزاد واقعی یا اثر قطعی NADPH نیست؛ این صرفاً آزمون خوانایی، map calculation و scoring است. Redocking/search و pose RMSD انجام نشده‌اند و در فاز بعد دنبال می‌شوند.

## نسخه‌ها و محدودیت
Biopython 1.89؛ PDBFixer 1.12.0؛ OpenMM 8.6.1؛ PROPKA 3.5.1؛ Meeko 0.9.0؛ Vina 1.2.7 (Python)؛ PyMOL open-source 3.2.0a0.post5937 (pre-release)؛ Open Babel CLI 3.1.0. این نسخه‌ها واقعاً نصب شدند؛ ادعای آخرین نسخه پایدار نداریم. PDBFixer + Meeko و PROPKA جایگزین Reduce نیستند و رفتار آن آزمایش نشد.

## جمع‌بندی
تحلیل ساختاری، تولید دو PDB/PDBQT کنترل‌شده، تطابق مختصاتی و score-only عملی تأیید شد. اعتبارسنجی شیمیایی جامع microstate، آب‌های ساختاری، وضعیت جایگزین B و Redocking هنوز باز است. مرحله Reduce و Vina CLI عیناً قابل اجرا نبودند. نتیجه به معنای تکمیل همه آزمون‌های علمی نیست.
