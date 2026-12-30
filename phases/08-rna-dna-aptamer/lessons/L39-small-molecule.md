# درس ۳۹ — اتصال مولکول کوچک به RNA و آپتامر

<div dir="rtl">

## ۱. Molecular recognition
Binding صرفاً تشکیل کمپلکس است؛ Recognition به انتخاب‌پذیری و شبکه تعامل‌ها اشاره دارد. DNA/RNA می‌توانند از بازها، ریبوز، فسفات، stacking، پیوند H، الکترواستاتیک، آب و یون‌ها استفاده کنند. تعامل الکترواستاتیکِ قوی به‌تنهایی نشانگر اختصاصیت نیست.

## ۲. Aptamer و SELEX
آپتامر یک الیگونوکلئوتید DNA/RNA با توانایی شناسایی هدف است. SELEX چرخه انتخاب، تقویت و غنی‌سازی توالی‌ها را به کار می‌گیرد؛ توالی منتخب ساختار سه‌بعدی یا موقعیت Binding site را به‌تنهایی ثابت نمی‌کند. اصلاحات شیمیایی، شرایط یونی، دما و Truncation باید گزارش شوند. مدل‌های پیش‌بینی‌شده فقط فرضیه‌اند.

## ۳. دو پروژه متفاوت
**A: Small molecule–RNA.** سامانه آزمایشی 8HB1 (NAD-II riboswitch–NMN) با شواهد ساختاری تجربی و دو جایگاه پیشنهادی، که باید مستقل شناسه‌گذاری شوند.

**B: Small molecule–aptamer.** ساختار 8D28 (RNA–theophylline) برای Redocking، 1EHT برای NMR ensemble و 8D29 برای آزمون محدودیت Apo/Cross-docking. ساختار 8K0T نمونه DNA aptamer–theophylline است. تفاوت RNA و DNA نباید به تغییر T/U تقلیل یابد.

## ۴. آماده‌سازی لیگاند
هویت مولکولی، وضعیت یونیزاسیون، tautomer، بار رسمی، stereochemistry، bond order و conformers باید از CCD/منابع معتبر بررسی شود. تفاوت گراف شیمیایی و مختصات بلوری مهم است: Ligand ideal SDF برای تعریف شیمیایی مفید است؛ برای RMSD باید مختصات نمونه بلوری همان جایگاه حفظ شود.

## ۵. الگوریتم‌ها
rDock/RxDock برای داکینگ اسیدهای نوکلئیک طراحی/گسترش یافته‌اند؛ RLDOCK روشی RNA-specific است؛ AutoDock Vina موتور عمومی‌تر است و عملکرد آن روی RNA نیازمند اعتبارسنجی است. تابع‌های Score موتورهای مختلف قابل مقایسه عددی مستقیم نیستند. جامدفرض‌کردن RNA، نوع پارامتردهی یون و نحوه نمونه‌برداری، نتیجه را تغییر می‌دهند.

## ۶. طراحی معتبر Redocking
۱. استخراج لیگاند بلوری با مختصات اصلی. ۲. آماده‌سازی مستقل لیگاند با حفظ هویت شیمیایی. ۳. تعریف Pocket بدون استفاده از اطلاعات نتیجه برای رتبه‌بندی. ۴. چند seed مستقل. ۵. RMSD بدون هم‌ترازی مستقل لیگاند، پس از تطبیق صحیح اتم‌ها و دستگاه مختصات. ۶. تفکیک Top-1، Minimum RMSD، Contact Recovery، Sampling vs Scoring failure. ۷. تحلیل حساسیت به یون/آب/حالت گیرنده.

## ۷. تفسیر محدودیت
امتیاز داکینگ `K_D`، `K_i` یا `ΔG` تجربی نیست. Redocking موفق به معنی غربالگری مجازی معتبر نیست. پایداری RMSD طی MD نیز اثبات‌کننده اتصال اختصاصی نیست.

## منابع
- [8HB1](https://www.rcsb.org/structure/8HB1)
- [8D28](https://www.rcsb.org/structure/8D28)
- [1EHT](https://www.rcsb.org/structure/1EHT)
- [Comparative RNA docking](https://doi.org/10.1021/acs.jcim.3c01533)
- [rDock documentation](https://rdock.github.io/)
- [Vina documentation](https://autodock-vina.readthedocs.io/)

</div>
