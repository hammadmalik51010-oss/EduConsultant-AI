# EduConsult AI — Istanbul university fee-source register

**Academic year:** 2026–2027  
**Student category:** International students  
**Coverage:** 42 Istanbul institutions (12 public, 30 private/foundation)  
**Database size:** 584 programme/fee records; 490 numeric fee records across 20 institutions.

## Data quality and interpretation

- Numeric values are stored only when a relevant official university source for 2026–2027 international students was found.
- A university can have partial coverage: a source may publish only undergraduate fees, only graduate fees, or selected programmes. A numeric record does not mean every programme at that university is covered.
- Blank `tuition_amount` means no verified numeric amount was entered. It does not mean free tuition.
- `fee_basis` is critical. Annual fees, semester fees, whole-programme fees, package fees, and fees whose billing basis is not specified are kept distinct. Do not compare them directly without normalizing the period.
- Some sources publish faculty-level group prices rather than individual programme prices. Those rows are explicitly labelled as faculty/programme groups.
- Some universities list a standard price plus advance-payment or scholarship prices. The database generally stores the standard/full price and explains discounts in `notes`; it does not assume a student qualifies for a scholarship.
- Fees may exclude VAT, flight training, preparatory courses, materials, accommodation, insurance, or other costs. Check the source notes and the university's offer letter.
- Official pages can change after this database export. Verify the current amount, currency, fee basis, programme availability, language, and payment schedule with the university before quoting a student.
- This is a curated consultancy directory, not a complete official catalogue of every programme at every Istanbul university.

## Official 2026–2027 sources used for numeric fee records

### Public universities

- **Istanbul Technical University (İTÜ)** — International-quota undergraduate fees for new 2026–2027 entrants by faculty; the page also contains older-cohort graduate fee data, which is not generalized to new graduate entrants. A specific non-thesis second-education graduate programme fee for foreign nationals is recorded separately.
  - International tuition schedule: https://www.sis.itu.edu.tr/EN/student/tuition-fee/fees/20271020/tutionfees.php
  - Specific non-thesis graduate programme fee list: https://lee.itu.edu.tr/docs/librariesprovider66/default-document-library/2026-27-tezsiz-2%27inci-%C3%B6%C4%9Ft-prog-%C3%BCcret-listesi.pdf
- **Boğaziçi University** — International undergraduate faculty-level annual fees and graduate semester fee.
  - https://globalstudents.bogazici.edu.tr/en/pages/tuition-fees/3022
- **Istanbul Medeniyet University** — 2026–2027 international undergraduate annual fees by faculty.
  - https://ogrenciisleri.medeniyet.edu.tr/tr/duyurular/2026-2027-egitim-ogretim-yili-imu-lisans-programlarina-yurtdisindan-ogrenci-basvuru-sonuclari
- **Marmara University** — 2026 international student quota document with programme/faculty-group semester fees.
  - https://muyos.marmara.edu.tr/dosya/muyos/2026%20TR%20Y%C3%96S/2026_Kontenjan_%C4%B0lan.pdf

### Private/foundation universities

- **Acıbadem University** — 2026–2027 international undergraduate and associate fee table. The page lists programme amounts but does not clearly label the billing period for each table amount; database notes require confirmation of the payment basis.
  - https://www.acibadem.edu.tr/en/international-office/international-students/admissions/undergraduate/tuition-fees
- **Bahçeşehir University** — 2026–2027 international undergraduate annual fees and graduate whole-programme fees.
  - https://int.bau.edu.tr/admission/tuition-fees/
- **Beykoz University** — 2026–2027 international associate, bachelor, master and PhD fee schedule, including 50% scholarship columns. Where the page does not explicitly state billing period, the database flags it for confirmation.
  - https://int.beykoz.edu.tr/programmes-and-tuition-fees-2026-2027/
- **İstanbul Kent University** — International undergraduate annual fees and graduate programme fees by programme and language.
  - https://international.kent.edu.tr/programs-tuition-fees/
- **Haliç University** — 2026–2027 international associate and undergraduate programme fees, explicitly per year.
  - https://international.halic.edu.tr/check-out-our-programs/
- **Istanbul Medipol University** — 2026–2027 Graduate School of Social Sciences programme tuition, including international package fees for master's and PhD programmes. This source does not provide a complete undergraduate international fee schedule.
  - https://www.medipol.edu.tr/sites/default/files/document/ingilizce-sosyal-bilimler-enstitusu-af-duyurusu-1_0.pdf
- **Istanbul Okan University** — 2026–2027 international annual undergraduate and associate fees, whole-study master's and PhD fees, and published advance-payment discount amounts.
  - https://study.okan.edu.tr/tuition-2026-2027/
- **Istanbul Sabahattin Zaim University** — 2026–2027 international undergraduate fee page and scholarship tiers.
  - https://www.izu.edu.tr/en/international/prospective-student/tuition-fees
- **Istanbul Ticaret University** — 2026–2027 international fee rates by degree level, language and thesis status; graduate fees are stated as whole-programme amounts.
  - https://international.ticaret.edu.tr/tuition-fees-and-account-information/
- **Istanbul Yeni Yüzyıl University** — Official 2026–2027 international undergraduate fee PDF.
  - https://international.yeniyuzyil.edu.tr/wp-content/uploads/2026/05/2026-2027-Undergeraduate-1.pdf
- **İstinye University** — Official 2026–2027 international fee catalogue; includes programme-level undergraduate and selected graduate amounts. Confirm whether each amount is annual or programme-wide in the catalogue.
  - https://international.istinye.edu.tr/sites/international.istinye.edu.tr/files/docs/2026-01/2026%20U%CC%88cret%20Katalog%CC%86u_0.pdf
- **Kadir Has University** — 2026–2027 international graduate tuition schedule for master's, doctoral and special fee categories.
  - https://sgs.khas.edu.tr/en/tuition-fees/
- **Özyeğin University** — 2026–2027 international annual undergraduate fees and separate graduate annual/programme fees.
  - Undergraduate: https://studentservices.ozyegin.edu.tr/en/fees-and-payment/2026-2027-academic-year-fees/international-students
  - Graduate: https://studentservices.ozyegin.edu.tr/en/fees-and-payment/2026-2027-academic-year-fees/graduate-tuition-fees
- **Piri Reis University** — 2026–2027 international associate, undergraduate, master's and doctoral tuition; source states USD per academic year and excludes VAT. GPA-based discount tiers are also shown.
  - https://international.pirireis.edu.tr/tr/admissions/tuition-fees/
- **Üsküdar University** — 2026–2027 international programme and tuition schedule with annual, term and advance-payment rates.
  - https://international.uskudar.edu.tr/en/tuition-fee
  - PDF: https://cdn.international.uskudar.edu.tr/content/files/uskudar-university-2026-2027-tuition-fees-260403121400.pdf

## Institutions still requiring fee verification

The directory includes other Istanbul public and private universities even when no suitable official 2026–2027 international fee table was confirmed for the database export. Examples include Altınbaş, Beykent, Bezmialem Vakıf, Biruni, Doğuş, Fenerbahçe, Galatasaray, Istanbul Aydın, Istanbul Bilgi, Istanbul Kültür, Istanbul University, Istanbul University-Cerrahpaşa, Koç, Maltepe, MEF, Mimar Sinan Fine Arts, Sabancı, Turkish-German, Turkish-Japanese Science and Technology, University of Health Sciences, Yeditepe and Yıldız Technical. Some may publish fees in dynamic calculators, separate portals, or later announcements; do not infer a price from another year or domestic-student schedule.

## Original sources retained

The database retains its previously verified 2026–2027 fee records for Boğaziçi, Istanbul Medeniyet, Marmara, İTÜ, İstinye, Üsküdar, Istanbul Ticaret, Istanbul Sabahattin Zaim, Istanbul Yeni Yüzyıl and Bahçeşehir. The detailed sources above supplement and expand that original set.


## Added 29 December 2026

- Bezmialem Vakıf University: https://bezmialem.edu.tr/PublishingImages/Lists/Haberler/AllItems/program-ucretleri-2025-2026-15-08-2025.pdf
- Doğuş University: https://www.dogus.edu.tr/en/international/international-relations-office/tuition-fees
- Istanbul Bilgi University: https://bilgi.edu.tr/upload/tuition-and-fees
- Sabancı University: https://sabanciuniv.edu/en/graduate-scholarships
