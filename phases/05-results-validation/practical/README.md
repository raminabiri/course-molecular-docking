# Phase 05 — Practical redocking protocol

<div dir="rtl">

## محدوده

ساختار مرجع 6XG5، لیگاند Trimethoprim و کوفاکتور NADPH. این دستورالعمل هنوز بر ساختار واقعی اجرا نشده است و نیاز به ممیزی دقیق شناسه residue، زنجیره، مدل‌های جایگزین و وضعیت شیمیایی دارد.

## مراحل

1. دانلود نسخه اولیه PDB و mmCIF و ثبت SHA256؛ تغییر ندادن فایل مرجع.
2. استخراج ligand reference با شناسه **تأییدشده در فایل** و حفظ مختصات؛ جداکردن گیرنده از لیگاند مرجع.
3. آماده‌سازی مستقل لیگاند و تعیین microstate/protonation معتبر؛ بازسازی bond orders و بررسی عناصر.
4. ایجاد گیرنده A (DHFR+NADPH)، B (بدون NADPH)، C (A + selected structural water). مدل‌های A و C فقط پس از تهیه شیمی صحیح NADPH قابل اجرا هستند.
5. بررسی Missing atoms، alternate locations، charges، PDBQT atom types و heavy-atom conservation.
6. محاسبه grid مبتنی بر bounding box لیگاند مرجع + padding؛ مرکز و ابعاد را برای هر اجرا ثبت کنید.
7. اجرای Vina با ۸/۱۶/۳۲ Exhaustiveness و Seedهای 101/202/303، ثبت نسخه و پارامترها. نتایج واقعی باید در فایل‌ها ذخیره شوند؛ نمونه عددی به جای آن نگذارید.
8. استخراج SDF با حفظ نگاشت اتمی، محاسبه **direct heavy-atom symmetry-corrected RMSD** در چارچوب ثابت گیرنده؛ در صورت نیاز ابتدا receptor alignment و سپس transformation مشترک.
9. مقایسه Top-1 و best-RMSD، hydrogen-bond geometry، PLIP/ProLIF، steric clashes، strain و interaction recovery.
10. تحلیل Vina، SwissDock و DockThor با معیار ساختاری مشترک؛ Scoreهای خام قابل مقایسه مستقیم نیستند. روش SwissDock مبتنی بر Vina تأیید مستقل محسوب نمی‌شود.
11. تولید گزارش شامل آماده‌سازی، پارامترها، خروجی خام، نتایج منفی، ماتریس آزمایش، محدودیت‌ها و نتیجه‌گیری محتاطانه.

## نمونه فرمان دریافت ساختار

```bash
mkdir -p ~/Docking/Phase05/01_reference
cd ~/Docking/Phase05/01_reference
curl -fL https://files.rcsb.org/download/6XG5.cif -o 6XG5.cif
curl -fL https://files.rcsb.org/download/6XG5.pdb -o 6XG5.pdb
sha256sum 6XG5.* > checksums.sha256
```

## اجرای امن اسکریپت‌های همراه

```bash
python scripts/calculate_grid.py path/to/tmp_reference.pdb --padding 5 --output path/to/grid.txt
python scripts/validate_pdbqt.py path/to/receptor.pdbqt
python scripts/calculate_rmsd.py path/to/reference.sdf path/to/docked.sdf --output path/to/pose_rmsd.csv
python -m unittest discover -s tests -v
```

## هشدارهای علمی

- موضع دقیق TMP و NADPH باید از ساختار اصلی شناسایی شود؛ حذف خودکار تمام HETATM اشتباه است.
- اسکریپت Validate PDBQT صرفاً صحت نحوی و عددی را می‌سنجد؛ صحت شیمیایی را ثابت نمی‌کند.
- RMSDهای داخلی Vina نسبت به Pose شماره یک هستند؛ RMSD با کریستال را خودتان محاسبه کنید.
- `GetBestRMS` لیگاند را هم‌تراز می‌کند؛ **برای معیار اصلی redocking از آن به جای direct RMSD استفاده نکنید**.
- Direct symmetry-aware RMSD مستلزم یک دستگاه مختصات و microstate قابل تطبیق است.
- هیچ داده واقعی/آزمایشگاهی در این شاخه گزارش نشده است.

</div>
