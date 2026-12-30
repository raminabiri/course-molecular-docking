# پروژه B — Small Molecule–Aptamer Docking

<div dir="rtl">

**پروژه مستقل آپتامر–مولکول کوچک:** RNA aptamer–Theophylline به عنوان مرجع؛ DNA aptamer مقایسه‌ای.

## ساختارهای واقعی و کارکرد
| PDB | کاربرد | هشدار |
| --- | --- | --- |
| [8D28](https://www.rcsb.org/structure/8D28) | مرجع بلوری RNA–theophylline؛ Redocking | لیگاند TEP و زنجیره‌های مستقل باید بررسی شوند |
| [1EHT](https://www.rcsb.org/structure/1EHT) | Ensemble ساختار NMR | مدل‌های NMR نمونه مستقل ترمودینامیکی نیستند |
| [8D29](https://www.rcsb.org/structure/8D29) | Apo / cross-docking | اثر Fab و تفاوت توالی نسبت به Holo را کنترل کنید |
| [8K0T](https://www.rcsb.org/structure/8K0T) | DNA aptamer–Theophylline | تغییر نوع قند/ساختار، مقایسه مستقیم Affinity را پیچیده می‌کند |
| [8D5L](https://www.rcsb.org/structure/8D5L) | لیگاند جایگزین TAL1 | هویت شیمیایی CCD کنترل شود |
| [8D2A](https://www.rcsb.org/structure/8D2A) | TAL3 | کنترل فرمت و هندسه |
| [8D5O](https://www.rcsb.org/structure/8D5O) | TAL4 | کنترل کیفیت بلوری |

## آموزش نظری Selectivity
تئوفیلین C7H8N4O2 و کافئین C8H10N4O2 هستند؛ گروه N7-methyl اضافی کافئین می‌تواند پیوند H، ازدحام فضایی و الکترونیک لیگاند را تغییر دهد. تمایز آپتامر با `K_D` تجربی بررسی می‌شود. نسبت انتخاب‌پذیری `K_D(competitor)/K_D(target)` است، نه اختلاف دو Docking Score. رابطه ترمودینامیکی:
`ΔΔG° = RT ln[K_D(competitor)/K_D(target)]` با دما و حالت استاندارد سازگار.

## مراحل اجرایی
۱. دانلود ساختارها، checksum و بررسی ligand ID در `_atom_site` و CCD.
۲. برای هر نمونه تجربی، ligand crystal و ligand ideal مستقل نگهداری شود؛ تطبیق گراف و اتم‌ها تأیید گردد.
۳. تست Redocking تئوفیلین در 8D28 با چند seed و ارزیابی RMSD نسبت به بلور.
۴. Docking کافئین با همان روش آماده‌سازی؛ کنترل شیمیایی و بار.
۵. استخراج ۱۰ مدل 1EHT، تطبیق توالی با 8D28، و هم‌ترازی ساختاری؛ هر مدل جداگانه آزمایش شود.
۶. Cross-docking در 8D29 فقط پس از بررسی تفاوت توالی، اثر Fab و تغییر Folding.
۷. مقایسه DNA/RNA روی ساختارهای مستقل 8K0T و 8D28، با ثبت Confounderها.
۸. اجرای ماتریس Cross-docking ۴×۴ با 8D28/8D5L/8D2A/8D5O. قطر ماتریس Redocking و ۱۲ خانه دیگر Cross-docking است؛ آلودگی مرجع (data leakage) را کنترل کنید.

## داده و دستورات
```bash
mkdir -p 01_raw 02_structure_analysis 03_receptor 04_ligand 05_binding_sites 06_docking 07_validation 08_analysis 09_reports
for pdb in 8D28 1EHT 8D29 8K0T 8D5L 8D2A 8D5O; do
  curl -fL --retry 3 "https://files.rcsb.org/download/${pdb}.cif" -o "01_raw/${pdb}.cif" || exit 1
done
sha256sum 01_raw/*.cif > 09_reports/checksums.sha256
```

### ردیف‌های جدول خروجی
`receptor_pdb,ligand_pdb,ligand_id,model_id,seed,engine,pose_rank,score,rmsd_A,contact_f1,notes`.

**نکته:** NMR ensemble، حالت Apo و ساختار DNA از لحاظ توالی/ساختار باید جداگانه تحلیل شوند. ادعای اعتبارسنجی اختصاصیت بر اساس صرفاً Score نادرست است. داده تجربی برای `K_D` باید از مطالعه اصلی استخراج شود.

## تمرین‌ها
۱. تفاوت تئوفیلین و کافئین را در H-bonding توضیح دهید. ۲. طرح مقایسه blind/templated docking بنویسید. ۳. نقش Fab در ساختار Apo را نقد کنید. ۴. ۴ redocking و ۱۲ cross-docking را تعریف کنید. ۵. علت عدم تبدیل خودکار RNA به DNA را شرح دهید.

</div>
