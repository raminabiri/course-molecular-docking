# پروژه C — Aptamer–Protein Docking

<div dir="rtl">

## کمپلکس مرجع
[4I7Y](https://www.rcsb.org/structure/4I7Y): Human thrombin و DNA aptamer **HD22-27mer** در Exosite II. این آپتامر را با توالی ۱۵-نوکلئوتیدی Thrombin aptamer اشتباه نگیرید. HD22 دارای بخش Duplex و Pseudo-quadruplex است؛ حفظ Folding و یون‌ها ضروری است.

## طراحی اعتبارسنجی
- **C1 بازسازی هدایت‌شده:** ساختار جداشده و Restraint مشتق از کمپلکس تجربی؛ معیار تماس استفاده‌شده در Restraint اعتبارسنجی مستقل نیست.
- **C2 بازسازی بدون Restraint مرجع:** همان زنجیره‌های جداشده، اما بدون داده Interface که از بلور استخراج شده؛ هنوز ساختار Holo است.
- **C3 پیش‌بینی:** ساختار مستقل Apo و Aptamer پشتیبانی‌شده با شواهد ساختاری/بیوشیمیایی؛ دشوارتر اما منصفانه‌تر برای عملکرد پیش‌بینی.

## تحلیل ساختاری
```bash
mkdir -p 01_raw 02_structure_analysis 03_protein 04_aptamer 05_restraints 06_docking 07_validation 08_analysis 09_reports
curl -fL --retry 3 https://files.rcsb.org/download/4I7Y.cif -o 01_raw/4I7Y.cif
sha256sum 01_raw/4I7Y.cif > 09_reports/checksums.sha256
```

PyMOL (پس از بازکردن فایل):
```python
load 01_raw/4I7Y.cif, complex
hide everything
show cartoon, polymer.protein
color gray70, polymer.protein
show sticks, polymer.nucleic
color marine, polymer.nucleic
select interface_protein, byres (polymer.protein within 5 of polymer.nucleic)
select interface_dna, byres (polymer.nucleic within 5 of polymer.protein)
show sticks, interface_protein or interface_dna
```

## برنامه ابزارها
- [HADDOCK3](https://www.bonvinlab.org/haddock3/): توپولوژی، docking، پالایش انعطاف‌پذیر، clustering و اطلاعات AIR. تنظیمات مخصوص DNA را بر اساس Documentation نسخه اجرایی اعمال کنید؛ قیود DNA دوبلکس الزاماً برای Quadruplex کافی نیستند.
- [HDOCK](http://hdock.phys.hust.edu.cn/): مقایسه Hybrid/Template؛ پیش از ادعای blind docking، بررسی شود Template از 4I7Y یا ساختار همولوگ نزدیک استفاده نشده باشد.
- [DockQ](https://github.com/bjornwallner/DockQ): معیار Protein–protein که انتقال آستانه‌های آن به Protein–DNA باید با احتیاط گزارش شود.

## کمیت‌های تحلیل
پس از هم‌ترازی **پروتئین‌ها**، ماتریس همان تبدیل را روی DNA مدل اعمال کنید: L-RMSD؛ هم‌ترازی مستقل DNA جایز نیست. برای I-RMSD، اتم‌های متناظر Interface؛ برای Fnat، تماس‌های مرجع مستقل؛ برای BSA سطح در کمپلکس منهای سطوح منفرد در **همان Conformation**. برای BSA بعضی منابع نصف مجموع سطح مدفون را گزارش می‌کنند؛ قرارداد باید صریح باشد. DockQ بدون کنترل اتم‌ها و آستانه‌های کاربردی به‌تنهایی کفایت ندارد.

## خطرهای پژوهشی
انتخاب DNA فقط با بیشترین بار مکمل، استنتاج محل اتصال از مدل سه‌بعدی بی‌اعتبار، تفسیر کاهش Affinity یک Mutant به عنوان تماس مستقیم، و استناد به RMSD پایدار MD به عنوان اثبات اتصال همگی خطا هستند.

**وضعیت:** طراحی علمی و کدهای ارزیابی عمومی تهیه شده، اما Configuration کامل HADDOCK، پارامترهای یون‌ها و اجرای واقعی مدل 4I7Y هنوز اعتبارسنجی نشده‌اند.

</div>
