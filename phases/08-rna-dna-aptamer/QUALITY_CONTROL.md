# گزارش کنترل کیفیت فاز ۰۸

<div dir="rtl">

**تاریخ تدوین:** 2026-12-31. **شاخه:** rewrite/phase-08.

## موجودی
- L37 تا L40: چهار درس تدوین‌شده مستقل.
- پروژه A/B/C: سه راهنمای اجرایی جدا.
- کدها: Inventory 8HB1، Contacts/Grid، NMR ensemble extraction، Geometry/Kabsch، Benchmark summary.
- آزمون‌ها: آزمون‌های طراحی‌شده برای هندسه و خلاصه‌سازی.
- فایل محیط Conda: مشخصات پیشنهادی بدون نسخه‌بندی دقیق همه وابستگی‌ها.
- تمرین‌های دارای پاسخ: ۴۰.
- گزارش MD و اعتبارسنجی: تدوین‌شده.

## شواهد محدودیت و موانع
۱. این کار بازنویسی مستند از محتوای قابل بازیابی گفتگو است، نه انتقال صددرصد کلمه‌به‌کلمه همه پیام‌ها و تصاویر.  
۲. فایل‌های رسمی PDB در این Commit داخل GitHub ذخیره نشده‌اند؛ لینک‌های رسمی و دستور دانلود ارائه شده‌اند.  
۳. کدها داخل GitHub Commit شده‌اند ولی نصب وابستگی‌ها، اجرای PyTest روی محیط هدف، اجرای real-data integration، docking واقعی و MD در ابزار GitHub انجام نشده است.  
۴. هیچ عددی از RMSD یا Score در این درس‌نامه به عنوان نتیجه واقعی اجرای 8HB1/8D28/4I7Y ادعا نشده است.  
۵. CBV و یون‌ها در 8HB1، تطبیق RNA/DNA و Ligand CCD در B، و Topology/Restraint/Force-field آپتامر HD22 در C موانع علمی قابل پیگیری‌اند.  
۶. دستورهای rDock/RLDOCK/Meeko/HADDOCK به نسخه ابزار وابسته‌اند؛ بدون تأیید نسخه دقیق نباید به عنوان Pipeline تضمین‌شده ارائه شوند.

## برنامه آزمون در محیط علمی
```bash
conda env create -f environment.yml
conda activate phase08-docking
python -m pytest tests/ -v
# از پوشه project-A-rna-ligand:
python scripts/inventory.py --input 01_raw/8HB1.cif
python scripts/contacts_grid.py --input 01_raw/8HB1.cif
# از پوشه project-B-aptamer-ligand:
python scripts/extract_nmr_models.py --input 01_raw/1EHT.cif
```

این دستورات در این Commit **اجرای تأییدشده ندارند**. پیش از اعلام آماده‌بودن عملی دوره برای همه دانشجویان، باید خروجی‌ها و Validation با داده واقعی ثبت شوند.

## قواعد پذیرش نهایی
- تمام ورودی‌ها با sha256 و منبع اصلی مشخص.
- هیچ ابزار بدون نسخه یا Commit گزارش نشود.
- Mapping اتم‌ها و زنجیره‌ها تأیید شود.
- هیچ خروجی Docking از فایل با Atom typing غیرمعتبر پذیرفته نشود.
- هیچ تماس استفاده‌شده برای Restraint، «Validation مستقل» نام نگیرد.
- تمام تفاوت‌های میان شبیه‌سازی/آموزش و داده تجربی علامت‌گذاری شوند.

</div>
