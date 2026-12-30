# اعتبارسنجی و تحلیل آماری

## تعریف موفقیت
```text
RMSD_success = (symmetry_corrected_pose_RMSD <= 2 Å)
Joint_success = RMSD_success AND PoseBusters_valid
```
آستانه ۲ Å قراردادی رایج در Benchmark است، نه قانون طبیعت. Ligand Atom Mapping و تقارن باید کنترل شوند. گیرنده‌ها ابتدا به یک چارچوب مرجع برده می‌شوند؛ نباید لیگاند پیش‌بینی‌شده به‌تنهایی روی لیگاند بلوری superpose شود.

## Sampling در برابر Ranking
- Sampling failure: هیچ نمونه‌ای به RMSD موفق نمی‌رسد.
- Ranking failure: نمونه موفق موجود است ولی Top-1 ناموفق است.
- `Best RMSD = min(RMSD of generated poses)`
- `Top-k success`: سهم کمپلکس‌های دارای حداقل یک Pose موفق در k رتبه اول.

## Pose Validity
PoseBusters: connectivity، bond length/angle، aromaticity، chirality، clashes، strain و سایر آزمون‌های شیمیایی. با برچسب `PB-valid` نتیجه باید به نسخه Config و Rule Set ارجاع داشته باشد. Clash با NADPH/ATR و آب‌هایی که موتور نادیده گرفته، Post-hoc جدا بررسی شود.

## Interaction Fingerprints
اگر TP=8، FP=2 و FN=4 باشد:
```
precision = 8 / (8+2) = 0.80
recall = 8 / (8+4) = 0.667
F1 = 16 / (16+2+4) = 0.727
Jaccard = 8 / (8+2+4) = 0.571
```
Interaction اضافه الزاماً نادرست نیست؛ تعریف و Cutoff تعاملات باید ثابت باشد.

## شفافیت شکست اجرا
`overall_success = valid_successes / planned_runs`
`conditional_success = valid_successes / runs_with_valid_output`

مثال: ۲۰ اجرای برنامه‌ریزی‌شده، ۱۶ خروجی و ۱۲ موفق ⇒ Overall=60%، Conditional=75%. حذف اجراهای شکست‌خورده از مخرج بدون گزارش Survivorship Bias می‌آورد.

## آماره مستقل
۵ Seed × یک کمپلکس = ۵ تکرار محاسباتی، نه ۵ کمپلکس مستقل. برای مقایسه سه موتور روی همان مجموعه کمپلکس‌ها، آزمون‌های Paired / Repeated Measures و کنترل Multiplicity مناسب‌اند. اگر آزمون روی فقط دو DHFR باشد، نتیجه عمومی درباره برتری موتور توجیه ندارد.

## Calibration
DiffDock Confidence خام را احتمال ۰ تا ۱ تعبیر نکنید. برای Brier Score ابتدا Calibration روی Validation Data مستقل لازم است:
`BS = mean((p-y)^2)`.

## Affinity
`ΔG° = RT ln(Kd/C°)` با تعریف Standard State. Docking Score خام و CNN Confidence معادل ΔG تجربی نیستند. Ki، Kd و IC50 یکسان نیستند. ادعای اثر ضدباکتریایی یا Selectivity نیازمند Validation آزمایشگاهی است.

## Data Leakage
کمپلکس یکسان، Homolog نزدیک، Scaffold مشابه، Pocket مشابه و Temporal Leakage را بررسی کنید. PDBهای آموزشی DHFR بدون ممیزی Training Set، Benchmark کور و مستقل برای Generalization محسوب نمی‌شوند.

## نمودارها
تمام شکل‌های نتایج تجربی باید از فایل‌های واقعی `all_poses.csv` و `manifest.csv` تولید شوند. نمودارهای عددی موجود در چت آموزشی فرضی بودند و اینجا به‌عنوان داده واقعی منتقل نشده‌اند.
