# منابع، ادعاهای قابل آزمون و ممیزی

## منابع
- AutoDock Vina: https://autodock-vina.readthedocs.io/
- GNINA: https://github.com/gnina/gnina
- Smina: https://sourceforge.net/projects/smina/
- Meeko: https://meeko.readthedocs.io/
- DiffDock: https://github.com/gcorso/DiffDock
- DiffDock paper: https://arxiv.org/abs/2210.01776
- DiffDock-L: https://arxiv.org/abs/2402.18396
- PoseBusters: https://github.com/maabuu/posebusters
- ProLIF: https://prolif.readthedocs.io/
- RDKit: https://www.rdkit.org/docs/
- RCSB 6XG5: https://www.rcsb.org/structure/6XG5
- RCSB 4KM2: https://www.rcsb.org/structure/4KM2
- GROMACS: https://manual.gromacs.org/
- Chemical Component Dictionary: https://www.wwpdb.org/data/ccd

## وضعیت QA این Commit
- متن‌های آموزشی Markdown و تحلیل الگوریتمی ثبت می‌شوند.
- کد Python `scripts/evaluate_benchmark.py` از نظر ساختار ورودی/خروجی نوشته شده اما در اتصال GitHub اجرا نشده است.
- دستورهای GNINA/DiffDock/Meeko تابع نسخه و سخت‌افزارند و نیازمند آزمون محلی‌اند.
- خروجی واقعی Docking و Benchmark و فایل PDB/SDF تولید یا تأیید نشده است.
- مقاله‌سازی بر اساس اعداد فرضی ممنوع است.
- متن کامل درس‌های نخست فاز از آرشیو تمامی گفت‌وگوها در دسترس این نوبت نبوده است؛ خلاصه‌های علمی با برچسب بازسازی ثبت شده‌اند.
- انتخاب فرم خنثی یا پروتون‌دار TMP باید مستند باشد.
- 4KM2 شامل ATR است؛ ATR معادل NADPH کامل نیست.
- GPU قدیمی/جدید نیازمند ماتریس سازگاری مدل و PyTorch است. تغییر خودکار Driver توصیه نمی‌شود.
- main تغییر داده نشده؛ فقط شاخه rewrite/phase-06 هدف است.
