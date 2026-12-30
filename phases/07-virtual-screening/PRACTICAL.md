# تکمیل عملی فاز ۰۷ — نمونه مرجع مستقل

<div dir="rtl">

این آزمایش بر مبنای گیرنده انسانی c-Abl (1IEP)، فایل مرجع imatinib از آموزش رسمی Vina و سه ترکیب ساده با CID واقعی PubChem انجام شده است. این نمونه برای آزمودن دریافت داده، استانداردسازی، تولید هندسه، PDBQT، اجرای واقعی موتور و بازیابی صف است؛ نه برای تشخیص مهارکننده‌های DHFR یا ادعای اثربخشی دارویی. مدل 6XG5 همراه NADPH هنوز به صورت مستقل در این فاز اعتبارسنجی نشده است. سه ماده تمرینی کنترل منفی معتبر نیستند و ROC/EF روی آن‌ها قابل محاسبه علمی نیست.

## اجرا

در محیط مجزا با Python 3.12، از ریشه فاز:

</div>

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-demo.txt
python scripts/fetch_demo.py
mkdir -p output outputs
python scripts/prepare.py datasets/library.csv output/prepared.csv
python scripts/prepare.py inputs/library.csv outputs/standardized.csv
python scripts/geometry.py
python scripts/dock_demo.py
python scripts/dock_demo.py
python scripts/analyze.py datasets/mock_scores.csv output/metrics
python scripts/test_phase7.py
```

<div dir="rtl">

فایل گیرنده و ورودی مرجع از انتشار رسمی Vina 1.2.7 با checksum دریافت می‌شوند؛ برای پرهیز از تکثیر بی‌مورد در مخزن قرار نگرفته‌اند. Manifest حاوی منشأ و هش است. دریافت PubChem روی سه CID مشخص صورت می‌گیرد: اتانول، آسپیرین و کافئین؛ مجموعه کوچک برای آموزش است و مطالعه زیست‌فعالی نیست. فایل CSV خام و خروجی واقعی ذخیره شده‌اند.

## شرح ماژول‌ها

fetch_demo: urlopen از URL مشخص داده می‌گیرد؛ سقف حجم و timeout محدودند؛ digest خطای خرابی فایل را تشخیص می‌دهد. fetch فایل مرجع را با هش ثابت تطبیق می‌دهد؛ سپس با DictReader برچسب CID را کنترل می‌کند و ستون‌های SMILES و source را در قالب prepare ثبت می‌کند.

geometry: تابع inspect تعداد تاتومرهای محاسباتی را در سقف ۳۲، وضعیت پایان enumeration، هشدار PAINS و تعداد نقض RO5 ثبت می‌کند؛ وجود یا فقدان هشدار شواهد زیستی نیست. generate هیدروژن صریح اضافه می‌کند و با ETKDG و MMFF هندسه تولید می‌کند؛ عدم همگرایی خطاست. write_pdbqt از Meeko برای پارامتردهی لیگاند و خروجی PDBQT استفاده می‌کند و موفقیت را کنترل می‌کند. run فقط مواد مشخص مجموعه آموزشی را می‌پذیرد؛ هر نتیجه جداگانه ثبت می‌شود. این کد حالت ورودی را حفظ می‌کند و تخمین pKa یا جمعیت حالت‌های پروتون‌گیری نیست.

dock_demo: check_inputs تطابق داده رسمی را بررسی می‌کند؛ run_job موتور Vina را برای هر رکورد ایجاد می‌کند و در صورت نتیجه finite، Pose را ابتدا در فایل موقت و سپس در فایل نهایی ذخیره می‌کند. کلید SHA256 شامل هش ورودی، نسخه، تنظیمات، seed و شماره نسخه گردش کار است. run صف را از SQLite می‌خواند و فقط کارهای ناموفق یا دارای فایل مفقود یا هش نامعتبر دوباره اجرا می‌شوند. ThreadPoolExecutor دو کار هم‌زمان را مدیریت می‌کند؛ writer اتصال پایگاه داده را در thread اصلی نگه می‌دارد. جدول نتیجه و مسیر و هش Pose ثبت می‌شود. در آزمون اجرا شد؛ اجرای دوم pending=0 بود. این یک نمونه محدود آموزشی است و موتور عمومی تولید دارو نیست.

## نتیجه واقعی

۴ از ۴ اجرای Vina موفق؛ سه SDF و سه PDBQT تولید شدند. مقادیر و Poseها در outputs موجودند. این امتیازها تنها خروجی مدل برای 1IEP هستند و هیچ‌یک اندازه‌گیری تجربی affinity یا برچسب فعال/غیرفعال نیستند. مقایسه فرضی با TMP، GNINA یا اعتبارسنجی DHFR انجام نشده است.

تمرین: اگر فایل Pose حذف شود چه رخ می‌دهد؟ پاسخ: شرط is_file شکست می‌خورد، آن job در pending قرار می‌گیرد. اگر نسخه Vina تغییر کند چه؟ پاسخ: digest تنظیمات تغییر می‌کند و کلید جدید ساخته می‌شود. اگر همه نتایج موفق باشند، آیا کیفیت زیستی تأیید شده؟ پاسخ: خیر؛ موفقیت اجرای برنامه با صحت زیستی تفاوت دارد.

[آموزش رسمی Vina](https://autodock-vina.readthedocs.io/en/stable/docking_basic.html) — [Meeko](https://meeko.readthedocs.io/en/develop/lig_overview.html) — [PubChem PUG REST](https://pubchem.ncbi.nlm.nih.gov/docs/pug-rest).

</div>
