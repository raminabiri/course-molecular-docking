# اعتبارسنجی، ترمودینامیک، MD و بازتولیدپذیری — فاز ۰۸

<div dir="rtl">

## ۱. تفسیر Score و RMSD
Docking Scoreها به دلیل تابع امتیازدهی متفاوت، بین rDock، Vina، RLDOCK، HDOCK و HADDOCK قابل مقایسه عددی مستقیم نیستند. حتی Scoreهایی که در kcal/mol گزارش می‌شوند، برابر با انرژی آزاد اتصال تجربی نیستند.

`RMSD=sqrt(sum_i ||r_i(model)-r_i(reference)||² / N)`. RMSD لیگاند کوچک باید **پس از تطبیق شیمیایی اتم‌ها** در چارچوب ثابت گیرنده محاسبه شود؛ Superposition مستقل لیگاند می‌تواند خطای مکان اتصال را پنهان کند. تقارن شیمیایی اتم‌های معادل باید به روش مستند لحاظ شود.

- **Top-1 RMSD:** RMSD رتبه نخست Score؛
- **Top-k minimum RMSD:** کمترین RMSD در میان k رتبه نخست؛
- **Sampling success:** دست‌کم یک Pose نزدیک مرجع تولید شود؛
- **Scoring success:** بهترین Pose به لحاظ RMSD رتبه خوبی بگیرد.

آستانه ۲ Å برای لیگاند کوچک یک معیار مرسوم است، نه قانون مطلق؛ اندازه، انعطاف و اتم‌نگاری لیگاند اهمیت دارند. RMSDهای گزارش‌شده توسط Vina نسبت به Pose بالاترین رتبه داخل همان اجرای محاسبات‌اند، نه ساختار تجربی.

## ۲. هندسه تعامل‌ها
تماس هندسی یک جفت اتم تا ۴ یا ۵ Å، پیوند هیدروژنی تأییدشده نیست. برای H-bond، Donor/Acceptor و زاویه و فاصله باید بررسی شوند. Base stacking به زاویه صفحه بازها، جابجایی جانبی و فاصله وابسته است؛ یون Mg²⁺ ممکن است به صورت Inner-sphere/Outer-sphere عمل کند. تشخیص Clash باید با شعاع واندروالسی و محیط شیمیایی انجام شود.

**Contact recovery:** `Recall=|C_ref∩C_pred|/|C_ref|` و `Precision=|C_ref∩C_pred|/|C_pred|`. مجموعه تماس‌ها و آستانه/اتم‌نگاری باید یکسان باشند. `F1=2PR/(P+R)`.

## ۳. مخصوص پروتئین–آپتامر
برای L-RMSD، ابتدا با اتم‌های متناظر **پروتئین** مدل را روی پروتئین مرجع هم‌تراز کنید و همان تبدیل را بر DNA/RNA اعمال کنید؛ DNA را مستقلاً هم‌تراز نکنید. I-RMSD برای مجموعه اتم‌های متناظر Interface محاسبه می‌شود. `Fnat=NativeContactsRecovered/TotalNativeContacts`؛ قرارداد فاصله تماس ضروری است.

`BSA=SASA_protein+SASA_aptamer-SASA_complex` با مختصات یکسان شرکا در حالت متصل محاسبه شود؛ برخی مراجع نصف آن را Interface Area می‌نامند. DockQ از Fnat، I-RMSD و L-RMSD استفاده می‌کند:
`DockQ=[Fnat+1/(1+(I-RMSD/1.5)^2)+1/(1+(L-RMSD/8.5)^2)]/3`.
آستانه‌های کلاسیک DockQ بر پایه Protein–protein ایجاد شده‌اند؛ انتقال به Protein–DNA بدون بررسی اعتبار درست نیست.

## ۴. نمونه‌های تحلیلی *ساختگی*
| engine | seed | top1 RMSD (Å) | minimum RMSD (Å) |
|---|---:|---:|---:|
| rDock | 42 | 1.4 | 1.0 |
| rDock | 101 | 1.8 | 1.2 |
| Vina | 42 | 3.8 | 1.5 |
| Vina | 101 | 2.9 | 1.8 |

در این مثال فرضی، موتور دوم Pose نزدیک به مرجع دارد اما امتیازدهی Pose برتر ضعیف است. این داده واقعی 8HB1 نیست. Seedها نمونه زیستی مستقل نیستند.

## ۵. ترمودینامیک انتخاب‌پذیری
برای نسبت ثابت‌های تفکیک دو لیگاند:
`ΔΔG°=RT ln[K_D(competitor)/K_D(target)]`. در 298 K و نسبت 1000، اختلاف انرژی آزاد استاندارد حدود 4.09 kcal/mol است. جایگزین‌کردن Docking Score در این فرمول از نظر فیزیکی قابل دفاع نیست.

## ۶. MD: دستور کار علمی
۱. پارامتردهی تمام اجزای کمپلکس (RNA/DNA، پروتئین، لیگاند، یون‌ها، اصلاحات شیمیایی) با Force field سازگار.
۲. تعیین box، Solvation، افزودن یون با توجه به بار کل و غلظت؛ مدیریت ویژه Mg²⁺ و K⁺.
۳. Energy minimization، سپس Equilibrationهای NVT/NPT و Production با پارامترهای مستند.
۴. بررسی کیفیت پایستگی انرژی، دما، فشار، چگالی، عدم ناپایداری و تکرارهای مستقل.
۵. تحلیل RMSD/RMSF/Rg، شبکه H-bond، تماس‌ها، Contact Occupancy، SASA/BSA، clustering، جابه‌جایی یون/آب، و حفظ Folding نوکلئیک اسید.

`Occupancy=FramesWithContact/TotalFrames`. پایداری RMSD یا تعداد تماس‌ها نشان‌دهنده Affinity تجربی نیست. MM/PBSA و MM/GBSA تخمین‌های مدل‌وابسته با محدودیت‌های Entropy و Solvation هستند؛ برای نتیجه قطعی کافی نیستند.

**نکته:** فایل‌های GROMACS MDP، Topology و Force field لازم برای سه پروژه در مخزن اعتبارسنجی نشده‌اند؛ بنابراین اجرای دستور عمومی `gmx mdrun` نباید به عنوان پروتکل آماده اجرا ارائه شود.

## ۷. ماتریس آزمون پروژه‌ها
A: دو سایت NMN × مدل‌های گیرنده × conformerهای ligand × seed × engine.  
B: RNA 8D28، NMR 1EHT، Apo 8D29، DNA 8K0T × theophylline/caffeine × cross-docking ligands TAL.  
C: 4I7Y با سه سناریوی Guided / Unrestrained Holo / Independent Apo، شامل آزمون نشتی داده ساختاری.

## ۸. گزارش علمی حداقل
شناسه ساختار/assembly، DOI مقاله، تاریخ دریافت، Checksum، نسخه ابزارها/commit، environment lock، CCD، زنجیره‌ها و Mapping، حالت پروتوناسیون، نوع بار، اجزای حذف‌شده/نگه‌داشته‌شده، پارامترهای box/seed/scoring، روش تحلیل، خروجی خام، جدول خطاهای preparation و محدودیت‌ها ثبت شوند.

**تفاوت آموزش و آزمایش:** هیچ نتیجه آزمایشی از سه پروژه حاضر تولید یا تأیید نشده است؛ برای اثبات قابلیت اجرا باید dependency checks و real-data integration tests با فایل‌های ساختاری واقعی پاس شوند.

## منابع
- [RCSB](https://www.rcsb.org/)
- [DockQ](https://doi.org/10.1371/journal.pone.0161879)
- [RNA docking comparison](https://doi.org/10.1021/acs.jcim.3c01533)
- [GROMACS](https://manual.gromacs.org/)
- [HADDOCK3](https://www.bonvinlab.org/haddock3/)

</div>
