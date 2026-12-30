# تمرین‌های تکمیلی حل‌شده و آزمون پایان فاز ششم

1. **DOF:** لیگاند ۷ Torsion و گیرنده ۴ Residue با ۲ χ: `3+3+7+8=21`.
2. **Rotamer:** χ از 175° به -165°: اختلاف تناوبی `20°`.
3. **Ensemble:** پنج گونه متفاوت یک Ensemble یک Receptor واحد نیستند.
4. **Pose ranking:** Pose A score -9.8/RMSD4.1/PB pass؛ B -8.7/0.9/PB fail؛ C -8.2/1.3/PB pass. در Redocking بر مبنای RMSD+Validity، C بهترین گزینه است.
5. **Sampling failure:** هر ۴۰ RMSD>3 Å، با معیار ۲ Å شکست Sampling است.
6. **Ranking failure:** Best RMSD 0.7 و Top1 5.1 Å یعنی Sampling موفق ولی Ranking ناموفق.
7. **GNINA:** CNNscore و Vina Score را مستقیم جمع نمی‌کنند.
8. **DiffDock:** Confidence=0.8 به معنای Probability=80% نیست.
9. **Top-k:** ۳۰ موفق Top1 و ۴۰ موفق Top5 از ۵۰ کمپلکس ⇒ 60% و 80%.
10. **Sampling probability:** `1-0.95**20≈0.642` با فرض استقلال نمونه‌ها.
11. **Fingerprint:** TP=8,FP=2,FN=4 ⇒ precision=.8, recall=.667, F1=.727, Jaccard=.571.
12. **RMSD:** جابه‌جایی ۱،۲،۳ Å ⇒ `sqrt((1+4+9)/3)≈2.16 Å`.
13. **Strain:** Energy pose=35 و locally relaxed=22 ⇒ 13 kcal/mol در همان Force Field؛ Global ΔG نیست.
14. **Cofactor clash:** Pose Protein-only که با NADPH تداخل شدید دارد، برای کمپلکس هولو معتبر نیست.
15. **Overall vs conditional:** از ۱۰۰ Run، ۲۰ خطای اجرایی و ۶۰ موفق ⇒ 60% overall و 75% conditional.
16. **Pseudoreplication:** سه موتور×دو کمپلکس×۱۰ تکرار = ۶۰ Run، نه ۶۰ کمپلکس مستقل.
17. **Thermodynamics:** Kd=100 nM، T=298.15 K ⇒ ΔG°≈-9.55 kcal/mol برای C°=1M.
18. **Leakage:** حضور کمپلکس آزمایشی در Training، تست تعمیم مستقل نیست.
19. **Consensus:** P1 رتبه‌های ۱/۳/۲ ⇒ ۲؛ P2 ۲/۱/۱ ⇒ ۱٫۳۳؛ P3 ۳/۲/۳ ⇒ ۲٫۶۷؛ بهترین P2، در صورت متناظر بودن Poseها.
20. **Multiobjective:** RMSD بهتر و Clash بیشتر، برتری کلی موتور را اثبات نمی‌کند.

## آزمون مفهومی — پاسخ کلیدی
1. Best RMSD بیانگر Sampling است.
2. Confidence انرژی آزاد اتصال نیست.
3. 6XG5 و 4KM2 Ensemble یک گونه نیستند.
4. Ligand-only superposition قبل از RMSD جایگاهی نادرست است.
5. Flexible Residues فضای جست‌وجو را افزایش می‌دهند.
6. PoseBusters برای اعتبارسنجی Pose است.
7. حضور Test Complex در Training، Leakage است.
8. Failureهای اجرایی باید در Overall Success منظور شوند.
9. Reverse-Diffusion sampling time معادل MD time نیست.
10. Docking Score تخمین وابسته به مدل است.
11. مقایسه موتورهای متفاوت روی همان کمپلکس‌ها Paired است.
12. RMSD پایین به‌تنهایی کافی نیست.

## چک‌لیست عملی (۱۵ معیار)
- [ ] ثبت نسخه Vina/GNINA/DiffDock-L
- [ ] بررسی دو DHFR
- [ ] اصلاح Bond Order مرجع
- [ ] کنترل Protonation و Cofactor
- [ ] Rigid Docking
- [ ] Flexible Docking
- [ ] Ensemble Docking
- [ ] GNINA Rescoring
- [ ] DiffDock-L
- [ ] Symmetry-corrected RMSD
- [ ] PoseBusters
- [ ] Interaction Fingerprint
- [ ] Sampling/Ranking failure analysis
- [ ] Statistical/Sensitivity analysis
- [ ] Manifest, logs, reproducibility package

## ارزیابی پیشنهادی ۱۰۰ نمره‌ای
مبانی نظری ۱۵؛ آماده‌سازی ۱۵؛ Flexible/Ensemble ۱۵؛ GNINA/DiffDock ۱۵؛ Validation ۲۰؛ آمار ۱۰؛ گزارش و بازتولیدپذیری ۱۰. حدنصاب آموزشی پیشنهادی ۸۵؛ خطای روش‌شناختی بحرانی باید مستقل از نمره اصلاح شود.

**وضعیت:** تکلیف‌های بالا دارای پاسخ مفهومی‌اند؛ اجرای آزمایش‌ها و نمره‌دهی واقعی در این شاخه انجام نشده است.
