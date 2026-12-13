# G01 — Riset fakta keuangan (DISETUJUI Farhan 2026-12-13)

> **STATUS: G01 DISETUJUI Farhan 2026-12-13.** Klaim C08, C12b, C46 (tidak terverifikasi) **tidak dipakai**. Jawaban pertanyaan terbuka ada di bagian paling bawah dan di `DECISIONS_2026-12-13.md`.

- Tanggal akses semua sumber: **2026-12-13**
- Konteks yang dibaca: `story/FINANCE_RESEARCH.md`, `WORLD_RULES.md`, `TREATMENTS.md`, `STORY_BIBLE.md`, `BEAT_TIMELINE.json`, `work/G02_TREATMENT_COMPARE.md` (treatment A direkomendasikan, belum disetujui).
- Metode: setiap URL di bawah dibuka dengan WebFetch di sesi ini. Untuk PDF FDIC/SEC/Philadelphia Fed, file yang diunduh WebFetch diekstrak dengan `pdftotext`, lalu kutipan dicocokkan ke teks hasil ekstraksi. Kutipan ditulis dalam bahasa Inggris aslinya, maksimal 25 kata. Ringkasan sumber diberi tanda **[parafrase]**.
- Hasil pencarian (WebSearch) tidak dipakai sebagai sumber. Hanya halaman yang benar-benar dibuka yang dihitung.
- Status: **TERVERIFIKASI** = halaman dibuka dan memuat teks pendukung. **TIDAK TERVERIFIKASI** = halaman gagal dibuka atau tidak memuat klaimnya.
- Sumber awal dari kit: indeks FDIC Examination Policies Manual dibuka dan dipakai untuk masuk ke Section 2.1, 3.2 dan 6.1. Indeks Fed `supervisionreg.htm` dibuka dan dipakai untuk masuk ke halaman topik Credit Risk dan SR 20-8. Untuk CFPB, saya langsung memakai halaman Ask CFPB yang relevan, tidak membuka indeks `consumer-tools/`-nya.

---

## 1. Pinjaman = aset bagi pemberi pinjaman, kewajiban bagi peminjam

| ID | Klaim | Sumber | Kutipan / parafrase | Penerapan di film | Status |
|---|---|---|---|---|---|
| C01 | Bagi bank, pinjaman yang diberikan adalah aset. | https://www.philadelphiafed.org/-/media/FRBP/Assets/Economy/Articles/economic-insights/2025/q4/bt-how-banks-fund-their-lending.pdf | "A bank's balance sheet is divided into assets and liabilities. For the bank, loans are assets, and anything that funds an asset is a liability." | Boleh: utang Oliver adalah **aset** di neraca bank Ledger. Itu sebabnya bank takut kehilangannya. | TERVERIFIKASI |
| C02 | Uang yang dipinjam dari bank adalah kewajiban (liability) bagi peminjam. | https://www.sec.gov/reportspubs/investor-publications/investorpubsbegfinstmtguidehtm.html | "Liabilities are amounts of money that a company owes to others." … "like money borrowed from a bank to launch a new product," | Boleh: bagi Oliver, angka itu kewajiban, bukan kekayaan. Jangan sebut utang sebagai "uang milik Oliver". | TERVERIFIKASI |

## 2. Pokok vs bunga; akrual/bunga berbunga tergantung kontrak; biaya ≠ bunga

| ID | Klaim | Sumber | Kutipan / parafrase | Penerapan di film | Status |
|---|---|---|---|---|---|
| C03 | Pokok adalah jumlah yang dipinjam; bunga adalah biaya meminjam. | https://www.consumerfinance.gov/ask-cfpb/is-it-better-to-pay-off-the-interest-or-principal-on-my-auto-loan-en-845/ | "The amount of money you're borrowing is known as your principal." / "The interest is the cost you pay for borrowing money." | Ledger di layar harus memisahkan baris **Principal** dan **Interest**. | TERVERIFIKASI |
| C04 | Pembayaran umumnya dipakai dulu untuk biaya dan bunga, baru sisanya mengurangi pokok. | (sama, en-845) | "Interest and fees are generally paid before your payments go towards your loan's principal." | Boleh dipakai sebagai gag: Oliver membayar, tapi pokoknya tidak bergerak. Kata "generally" penting, urutannya tergantung kontrak. | TERVERIFIKASI |
| C05 | Suku bunga tidak mencakup biaya lain. APR mencakup bunga plus biaya-biaya. | https://www.consumerfinance.gov/ask-cfpb/what-is-the-difference-between-a-mortgage-interest-rate-and-an-apr-en-135/ | "It does not reflect fees or any other charges you may have to pay for the loan." | Mendukung aturan WORLD_RULES: **biaya pemakaian (fee) dan bunga = dua entri terpisah**. | TERVERIFIKASI |
| C06 | Banyak penerbit kartu kredit menghitung bunga harian berdasarkan saldo rata-rata harian (daily periodic rate). Praktiknya berbeda antar penerbit. | https://www.consumerfinance.gov/ask-cfpb/how-does-my-credit-card-company-calculate-the-amount-of-interest-i-owe-en-51/ | "Many credit card companies calculate the interest you owe daily, based on your average daily account balance." | Cara bunga dihitung (harian/bulanan) adalah soal kontrak. Film boleh memilih satu, asal **konsisten** dan ditulis di kontrak fiktif. Halaman ini tidak membahas compounding secara eksplisit. | TERVERIFIKASI (hanya untuk akrual harian, bukan compounding) |
| C07 | Pada amortisasi negatif, bunga yang tidak dibayar ditambahkan ke saldo pinjaman sehingga utang naik. | https://www.consumerfinance.gov/ask-cfpb/what-is-negative-amortization-en-103/ | "The unpaid interest gets added to the amount you borrowed, and the amount you owe increases." | Mekanisme nyata yang bisa membuat utang Oliver **naik walau ia tidak memakai kekuatan**, tapi hanya kalau kontraknya mengatur begitu. | TERVERIFIKASI |
| C08 | Definisi "compound interest" (bunga atas pokok + bunga yang terakumulasi). | https://www.investor.gov/introduction-investing/investing-basics/glossary/compound-interest | Server mengembalikan **HTTP 403**. Halaman kalkulator investor.gov dan halaman guru juga 403. | Jangan kutip definisi compounding dari sumber resmi sampai bisa dibuka. Pakai C06 + C07 saja. | TIDAK TERVERIFIKASI |

## 3. Risiko kredit, risiko konsentrasi, batas pinjaman ke satu peminjam

| ID | Klaim | Sumber | Kutipan / parafrase | Penerapan di film | Status |
|---|---|---|---|---|---|
| C09 | Risiko kredit adalah potensi peminjam gagal memenuhi kewajiban. Bagi kebanyakan bank, pinjaman adalah sumber risiko kredit terbesar. | https://www.federalreserve.gov/supervisionreg/topics/credit_risk.htm | "Credit risk arises from the potential that a borrower or counterparty will fail to perform on an obligation." | Definisi aman untuk dialog Victoria/Oliver. | TERVERIFIKASI |
| C10 | Kualitas portofolio pinjaman sangat menentukan risiko bagi deposan dan dana asuransi FDIC. | https://www.fdic.gov/resources/supervision-and-examinations/examination-policies-manual/section3-2.pdf (Section 3.2 Loans) | "the quality of an institution's loan portfolio determines the risk to depositors and to the FDIC's insurance fund." | Mendukung taruhan klimaks: portofolio hero yang gagal bayar mengancam bank, bukan cuma Ledger. | TERVERIFIKASI |
| C11 | Konsentrasi tidak otomatis buruk, tapi menambah dimensi risiko dan harus dipantau lebih ketat. | (sama, 3.2, bab "Concentrations") | "Concentrations generally are not inherently bad, but do add a dimension of risk which the management of the institution should consider" | Oliver jangan bilang "konsentrasi itu ilegal". Yang tepat: konsentrasi sebesar ini **berbahaya dan tidak dipantau**. | TERVERIFIKASI |
| C12 | 12 CFR 32.3(a) (bank nasional AS): total pinjaman ke satu peminjam maksimal 15% dari modal dan surplus bank, plus tambahan 10% jika kelebihannya dijamin penuh agunan yang mudah dijual. | https://www.law.cornell.edu/cfr/text/12/32.3 | "total outstanding loans and extensions of credit to one borrower may not exceed 15 percent" … "is fully secured by readily marketable collateral" | Dunia film fiktif, tapi di dunia nyata eksposur satu peminjam sebesar ini akan melanggar batas. Ini bahan bukti yang dibawa Oliver ke pengawas (S10). | TERVERIFIKASI (via Cornell LII, lihat C12b) |
| C12b | Teks resmi eCFR untuk 12 CFR Part 32. | https://www.ecfr.gov/current/title-12/chapter-I/part-32 | Dialihkan (302) ke `unblock.federalregister.gov`, isi tidak terbaca. | Pakai Cornell LII (C12, C13) sebagai salinan teks. Cek ulang ke eCFR sebelum dikutip di materi publik. | TIDAK TERVERIFIKASI |
| C13 | Tujuan Part 32 adalah melindungi keamanan dan kesehatan bank, mencegah pinjaman berlebihan ke satu orang atau pihak yang saling terkait, dan mendorong penyebaran pinjaman. | https://www.law.cornell.edu/cfr/text/12/32.1 | "The purpose of this part is to protect the safety and soundness of national banks and savings associations" + **[parafrase]** sisanya | Tema film sejalan: "jangan taruh semua risiko pada satu orang." | TERVERIFIKASI |
| C14 | Basel (LEX20.1): eksposur ke satu counterparty tidak boleh melebihi 25% Tier 1 capital (15% untuk G-SIB ke G-SIB). | https://www.bis.org/basel_framework/chapter/LEX/20.htm?inforce=20191215&published=20191215 | "must not be higher than 25% of the bank's Tier 1 capital at all times." | Analogi internasional untuk batas konsentrasi. | TERVERIFIKASI |
| C15 | Basel (LEX20.4): bank wajib melaporkan eksposur ≥10% Tier 1 capital (= definisi large exposure). | (sama, LEX20) | "equal to or above 10% of the bank's Tier 1 capital." | Boleh: "Eksposur sebesar ini seharusnya sudah dilaporkan ke pengawas." | TERVERIFIKASI |
| C16 | Tujuan batas large exposure adalah membatasi kerugian maksimum saat satu counterparty tiba-tiba gagal, supaya bank tetap going concern. | https://www.bis.org/publ/bcbs283.htm | "The purpose of large exposure limits is to constrain the maximum loss a bank could face" … "to help ensure the bank remains a going concern." | Kalimat inti untuk logika S08: bank ini justru melanggar prinsip tersebut. | TERVERIFIKASI |
| C17 | Untuk rasio konsentrasi kredit, regulator AS memakai penyebut Tier 1 capital + (sebagian/seluruh) allowance for credit losses (sejak 31 Maret 2020). | https://www.federalreserve.gov/supervisionreg/srletters/SR2008.htm | **[parafrase]** Total capital dulu jadi penyebut, kini diganti Tier 1 + ACL. Halaman ini **tidak** memuat definisi "concentration". | Detail teknis, kemungkinan tidak perlu masuk skenario. | TERVERIFIKASI |

**Perhitungan sendiri (bukan kutipan sumber):** dengan batas 25% Tier 1 (C14), eksposur $999.999.999.999 ke satu peminjam butuh Tier 1 capital sekitar **$4 triliun**. Dengan batas 15% (C12), butuh modal dan surplus sekitar **$6,7 triliun**. Angka ini hanya aritmetika dari batas persentase. Saya tidak memverifikasi modal bank nyata mana pun.

## 4. Gagal bayar tidak otomatis menghancurkan bank

| ID | Klaim | Sumber | Kutipan / parafrase | Penerapan di film | Status |
|---|---|---|---|---|---|
| C18 | Allowance for credit losses (ACL) adalah akun penilaian yang menyesuaikan nilai aset ke jumlah yang diperkirakan tertagih. | FDIC Section 3.2 (URL di C10) | "The allowance for credit losses or ACL is a valuation account that is deducted from, or added to, the amortized cost basis of financial assets" | Bank yang sehat sudah menyisihkan cadangan untuk kerugian yang diperkirakan. Masalah bank Ledger: kerugian sebesar ini **tidak bisa** ditampung cadangan. | TERVERIFIKASI |
| C19 | Jumlah yang terbukti tidak tertagih segera dihapusbukukan (charged off) terhadap ACL. | (sama, 3.2) | "these amounts are promptly charged off against the related ACL in the period in which the financial assets are deemed uncollectible." | Gagal bayar = kerugian tercatat di bank. Bukan "utangnya hilang begitu saja". | TERVERIFIKASI |
| C20 | Modal memungkinkan bank tetap beroperasi saat menanggung kerugian. | https://www.fdic.gov/resources/supervision-and-examinations/examination-policies-manual/section2-1.pdf (Section 2.1 Capital) | "Absorbs Losses: Capital allows institutions to continue operating as going concerns during periods when operating losses or other adverse financial results are experienced." | Kerugian kecil diserap modal. Bank baru terancam kalau kerugian melebihi modal, seperti di film. | TERVERIFIKASI |
| C21 | Common equity tier 1 adalah modal paling menyerap kerugian karena dana pemegang saham yang pertama berisiko saat insolvensi. | (sama, 2.1) | "it is permanent and places shareholders' funds at risk of loss in the event of insolvency." | Mendukung tuntutan Oliver di STORY_BIBLE: **pemilik (owners) menanggung kerugian lebih dulu**. Ini selaras dengan struktur modal nyata, tapi debitur tidak bisa memaksakannya. | TERVERIFIKASI |
| C22 | Likuiditas adalah kemampuan memenuhi kewajiban kas dan agunan dengan biaya wajar. | https://www.fdic.gov/risk-management-manual-examination-policies/section-61-liquidity-and-funds-management.pdf (Section 6.1) | "Liquidity is the ability to meet cash and collateral obligations at a reasonable cost." | Bedakan "rugi" (solvabilitas) dari "tidak punya kas hari ini" (likuiditas). | TERVERIFIKASI |
| C23 | Perbankan digital dan media sosial bisa mempercepat dan memperparah risiko likuiditas lewat penarikan dana besar-besaran (deposit run). | (sama, 6.1) | "These innovations, in addition to the influence of social media, can accelerate and intensify liquidity risk due to deposit runs and contagion." | Boleh: berita viral soal Oliver memicu antrean/penarikan online. Sangat cocok untuk S04/S08. | TERVERIFIKASI |
| C24 | Bank biasa menjaminkan asetnya (termasuk pinjaman) untuk meminjam dari FHLBank atau discount window The Fed. | (sama, 6.1) | "Management routinely pledges assets when borrowing funds or obtaining credit lines from the Federal Home Loan Bank (FHLBank), the Federal Reserve discount window" | **Twist akhir realistis**: utang Oliver dijaminkan sebagai agunan untuk pendanaan bank sendiri. Mekanisme ini memang ada di dunia nyata. | TERVERIFIKASI |

## 5. Restrukturisasi / workout: kerugian dibagi, bukan "kekebalan"

| ID | Klaim | Sumber | Kutipan / parafrase | Penerapan di film | Status |
|---|---|---|---|---|---|
| C25 | Modifikasi pinjaman untuk peminjam yang kesulitan bisa berupa pengampunan pokok, penurunan bunga, penundaan pembayaran, atau perpanjangan tenor. | FDIC Section 3.2 (URL di C10) | "principal forgiveness, an interest rate reduction, an other-than insignificant payment delay, or a term extension (or a combination thereof)" | Menu konkret untuk adegan negosiasi S10–S11. | TERVERIFIKASI |
| C26 | Dalam struktur "A/B note", bagian B (yang tidak diharapkan tertagih) dihapusbukukan oleh pemberi pinjaman. | (sama, 3.2) | "The second or "B" note represents the portion of the original loan that has been charged off" | Bukti bahwa restrukturisasi = **bank menelan kerugian nyata**. | TERVERIFIKASI |
| C27 | Utang yang dibatalkan atau diampuni pada umumnya kena pajak sebagai penghasilan bagi peminjam (AS). | https://www.irs.gov/taxtopics/tc431 | "In general, if your debt is canceled, forgiven, or discharged for less than the amount owed, the amount of the canceled debt is taxable." | Peminjam juga menanggung biaya. Restrukturisasi tidak gratis bagi Oliver. Film tidak perlu masuk soal pajak, cukup jangan menggambarkannya "bebas biaya". | TERVERIFIKASI |
| C28 | Penyelesaian utang (debt settlement) bisa merusak skor kredit, memakan biaya mahal, dan sebagian kreditur bisa menolak. | https://www.consumerfinance.gov/ask-cfpb/what-are-debt-settlementdebt-relief-services-and-should-i-use-them-en-1457/ | "Using debt settlement services can have a negative impact on your credit scores." / "Some of your creditors may refuse to work with the company you choose." | Kreditur **tidak wajib** setuju. Kemenangan Oliver harus lewat proses dan pihak pengawas fiktif, bukan karena "dia berutang terlalu besar". | TERVERIFIKASI |

## 6. Leverage

| ID | Klaim | Sumber | Kutipan / parafrase | Penerapan di film | Status |
|---|---|---|---|---|---|
| C29 | Leverage adalah penggunaan uang pinjaman untuk berinvestasi. Leverage memperbesar potensi untung dan rugi. | https://www.sec.gov/files/ib_hedgefunds.pdf | "Leverage is the use of borrowed money to make an investment." / "The use of leverage will magnify both the potential gain and the potential loss from an investment." | Metafora visual: kekuatan dari utang = kekuatan yang diperbesar, kejatuhan juga diperbesar. | TERVERIFIKASI |
| C30 | IMF: leverage berarti teknik seperti meminjam uang untuk memperbesar potensi untung (atau rugi). | https://www.imf.org/external/pubs/ft/fandd/2013/06/basics.htm | "employing techniques such as borrowing money to buy fixed assets to magnify the potential gains (or losses) on an investment" | Sama dengan C29, sumber kedua. | TERVERIFIKASI |

## 7. Agunan dan penarikan agunan (repossession)

| ID | Klaim | Sumber | Kutipan / parafrase | Penerapan di film | Status |
|---|---|---|---|---|---|
| C31 | Menurut prosedur UCC (AS), penarikan agunan bisa lewat pengadilan atau tanpa pengadilan ("self-help") asal tanpa breach of the peace. Debitur punya hak menebus, dan kekurangan hasil penjualan bisa ditagih ke debitur. | FDIC Section 3.2 (URL di C10) | "without judicial process (known as self-help repossession), so long as the creditor commits no breach of the peace." + **[parafrase]** redemption, retention, resale, deficiency | Repossession fiktif di film (kekuatan dibekukan) harus terasa sebagai **proses kontraktual**, bukan kekerasan. Penagih yang memakai kekerasan justru melanggar aturan nyata. | TERVERIFIKASI |
| C32 | Untuk pinjaman yang bergantung pada agunan, bagian saldo di atas nilai wajar agunan (dikurangi biaya jual) yang tidak tertagih segera dihapusbukukan. | (sama, 3.2) | "any portion of the amortized cost basis in excess of the fair value of collateral less estimated costs to sell … should be promptly charged off" | Agunan tidak selalu menutup seluruh utang. Kalau agunannya kurang, bank tetap rugi. | TERVERIFIKASI |

## 8. Servicing, penjualan dan pengalihan pinjaman vs novasi

| ID | Klaim | Sumber | Kutipan / parafrase | Penerapan di film | Status |
|---|---|---|---|---|---|
| C33 | Loan participation adalah berbagi atau menjual kepemilikan atas satu pinjaman antar lembaga. Ini memungkinkan pinjaman besar di atas batas pinjaman bank dan menyebar risiko. | FDIC Section 3.2 (URL di C10) | "A loan participation is a sharing or selling of ownership interests in a loan between two or more financial institutions." | Cara nyata bank menyebar risiko. Ini yang **tidak** dilakukan Ledger. | TERVERIFIKASI |
| C34 | Jika KPR dijual, pemilik baru wajib memberi tahu peminjam dalam 30 hari dan tidak boleh mengubah syarat perjanjian. | https://www.consumerfinance.gov/ask-cfpb/what-happens-if-my-mortgage-is-sold-is-my-loan-safe-en-199/ | "the new owner of your loan is required to notify you within 30 days of the effective date of transfer." / "They cannot change the terms of your agreement" | Penjualan pinjaman mengganti **kreditur**, bukan debitur, dan syaratnya tetap. | TERVERIFIKASI |
| C35 | Saat servicing dialihkan, servicer lama umumnya memberi tahu ≥15 hari sebelumnya dan servicer baru ≤15 hari sesudahnya. | https://www.consumerfinance.gov/ask-cfpb/what-happens-if-the-company-that-i-send-my-mortgage-payments-to-changes-en-215/ | "Your old servicer generally should send this notice at least 15 days before" | Detail untuk kertas pemberitahuan di S02 (folded notice). | TERVERIFIKASI |
| C36 | Pemegang pinjaman, termasuk FDIC, rutin menjual pinjaman lancar maupun bermasalah, dan penjualan tidak mengubah syarat pinjaman. | https://www.fdic.gov/bank-failures/borrowers-guide-fdic-insured-bank-failure | "Holders of loans, including the FDIC, routinely sell performing and non-performing loans in the financial markets." / "The sale does not affect the terms of your loan." | Sama dengan C34. | TERVERIFIKASI |
| C37 | UCC 9-406(a): debitur boleh melunasi dengan membayar kreditur asal (assignor) sampai menerima pemberitahuan pengalihan. Setelah itu ia harus membayar assignee. | https://www.law.cornell.edu/ucc/9/9-406 | "may discharge its obligation by paying the assignor until, but not after, the account debtor receives a notification" | Pengalihan **hak tagih** umumnya cukup dengan pemberitahuan, tidak perlu persetujuan debitur (dengan pengecualian). | TERVERIFIKASI |
| C38 | UCC 9-406(d): klausul yang melarang pengalihan atau mensyaratkan persetujuan debitur pada umumnya tidak berlaku. Pengecualiannya: 9-406(e) menyatakan (d) tidak berlaku untuk penjualan payment intangible atau promissory note, dan ada pengecualian lain (9-407, 2A-303, ayat (h), utang konsumen menurut hukum lain). | (sama, 9-406) | **[parafrase]** | Karena itu jawabannya "**tidak selalu** perlu persetujuan debitur", bukan "tidak pernah perlu". Aturan detailnya tergantung jenis aset dan yurisdiksi. | TERVERIFIKASI |
| C39 | Novasi adalah perjanjian untuk mengganti salah satu pihak dengan pihak baru, dan kedua pihak asal harus setuju. | https://www.law.cornell.edu/wex/novation | "A novation is an agreement made between two contracting parties to allow for the substitution of a new party for an existing one." / "Both original contracting parties must agree to the novation." | **Inti premis film**: memindahkan utang hero **ke** Oliver adalah penggantian debitur (novasi), dan itu butuh persetujuan. Bank nyata tidak bisa melakukannya diam-diam. Karena itu "emergency transfer clause" harus jelas fiktif. (Catatan: kutipan Wex hanya menyebut kedua pihak asal. Soal persetujuan pihak baru, bahwa ini sebuah "agreement" adalah kesimpulan saya, bukan kutipan.) | TERVERIFIKASI |

## 9. Bank gagal, resolusi, dan asuransi simpanan

| ID | Klaim | Sumber | Kutipan / parafrase | Penerapan di film | Status |
|---|---|---|---|---|---|
| C40 | Bank gagal adalah penutupan bank oleh regulator, umumnya karena tidak mampu memenuhi kewajiban kepada deposan dan pihak lain. | https://www.fdic.gov/bank-failures/when-bank-fails-facts-depositors-creditors-and-borrowers | "the closing of a bank by a federal or state banking regulatory agency" / "when it is unable to meet its obligations to depositors and others." | Bank ditutup **regulator**, bukan meledak karena satu orang. | TERVERIFIKASI |
| C41 | FDIC berperan sebagai penjamin (membayar deposan sampai batas) dan sebagai receiver yang menjual/menagih aset bank gagal. | (sama) | "pays insurance to the depositors up to the insurance limit" / "the task of selling/collecting the assets of the failed bank." | "Independent overseer" fiktif di S10 bisa dimodelkan longgar dari peran ini, tanpa memakai nama atau logo FDIC. | TERVERIFIKASI |
| C42 | FDIC menjamin simpanan minimal $250.000 per deposan, per kategori kepemilikan, per bank. | https://www.fdic.gov/resources/deposit-insurance/understanding-deposit-insurance | "deposits to at least $250,000 per depositor, per ownership category at each FDIC-insured bank." | Jangan tunjukkan deposan biasa (di bawah batas, di bank berasuransi) kehilangan simpanan yang dijamin. Simpanan **di atas** batas memang bisa rugi. | TERVERIFIKASI |
| C43 | Sejak 1933 tidak ada deposan yang kehilangan dana yang dijamin FDIC. | (sama) | "no depositor has lost a penny of FDIC-insured funds" | Sama dengan C42. | TERVERIFIKASI |
| C44 | Bank gagal tidak menghapus kewajiban peminjam untuk tetap membayar. | https://www.fdic.gov/bank-failures/borrowers-guide-fdic-insured-bank-failure | "A bank failure does not change your obligation as a borrower to make payments and comply with the terms of your loan." | **Penting**: kalau bank Ledger runtuh, utang Oliver **tidak hilang**. Utangnya pindah ke receiver atau pembeli. Jangan jadikan "bank bangkrut" sebagai jalan keluar Oliver. | TERVERIFIKASI |
| C45 | The Fed mengawasi (memantau, memeriksa) lembaga keuangan tertentu agar patuh aturan dan beroperasi dengan aman dan sehat. | https://www.federalreserve.gov/supervisionreg.htm | "responsible for supervising--monitoring, inspecting, and examining--certain financial institutions" | Pengawas nyata itu ada. Film memakai pengawas **fiktif**. | TERVERIFIKASI |
| C46 | Halaman FDIC "understanding the bank failure process" (URL tebakan awal). | https://www.fdic.gov/resources/resolutions/bank-failures/failed-bank-list/understanding-the-bank-failure-process | **HTTP 404**. Diganti C40/C41. | Tidak dipakai. | TIDAK TERVERIFIKASI |

## 10. Struktur naratif pembanding

| ID | Film | Struktur yang mirip | Yang harus dihindari | Sumber fakta plot | Kutipan | Status |
|---|---|---|---|---|---|---|
| F1 | Brewster's Millions (1985) | Orang biasa mendadak memegang angka uang absurd dengan aturan kontrak yang ketat dan harus dipatuhi, mirip "aturan kekuatan" Oliver. | Jangan pakai premis "wajib menghabiskan uang dalam X hari" atau daftar syarat warisan. | https://en.wikipedia.org/wiki/Brewster%27s_Millions_(1985_film) | "accepts a challenge to spend $30 million in 30 days in order to inherit $300 million from his great-uncle." | TERVERIFIKASI |
| F2 | The Big Short (2015) | Satire yang menerjemahkan istilah keuangan ke penonton awam. | Jangan meniru cameo selebriti yang menjelaskan istilah langsung ke kamera. Jelaskan lewat aksi (ledger, kereta). | https://en.wikipedia.org/wiki/The_Big_Short_(film) | "Several celebrities appear as themselves throughout the film in interstitials to explain different financial aspects" | TERVERIFIKASI |
| F3 | Margin Call (2011) | Satu penemuan analis membuka risiko tersembunyi yang mengancam institusi, mirip Oliver menemukan risiko konsentrasi di arsip (S07). | Jangan meniru resolusi "jual aset beracun ke pihak lain" (fire sale). Resolusi Oliver harus melindungi orang biasa, bukan memindahkan kerugian. | https://en.wikipedia.org/wiki/Margin_Call_(film) | "historical volatility levels in mortgage-backed securities are being exceeded" | TERVERIFIKASI |
| F4 | Trading Places (1983) | Dua orang dari kelas berbeda bertukar posisi karena keputusan elite, mirip bank yang memindahkan utang hero ke petugas kebersihan. | Jangan memakai struktur taruhan dua bersaudara atau balas dendam di pasar komoditas. | https://en.wikipedia.org/wiki/Trading_Places | "an upper-class commodities broker (Aykroyd) and a poor street hustler (Murphy)" | TERVERIFIKASI |
| F5 | It's a Wonderful Life (1946) | Rush/penarikan dana bank kecil yang diselesaikan tokoh utama dengan pengorbanan pribadi, mirip Oliver melepas kekuatannya demi stabilitas kota. | Jangan meniru adegan George membagikan uang bulan madu di loket, atau malaikat. Detail pidato "uangnya ada di rumah tetangga" **tidak terkonfirmasi** dari bagian halaman yang terbaca. Jangan dirujuk. | https://en.wikipedia.org/wiki/It%27s_a_Wonderful_Life | "use the money to keep the company solvent during a run on the bank." | TERVERIFIKASI (detail pidato: TIDAK TERVERIFIKASI) |

---

## Ringkasan hitungan

- **Klaim fakta keuangan (C01–C46):** 43 TERVERIFIKASI, 3 TIDAK TERVERIFIKASI (C08 investor.gov 403, C12b eCFR redirect, C46 FDIC 404). Isi C12 tetap terverifikasi lewat Cornell LII.
- **Pembanding naratif (F1–F5):** 5 TERVERIFIKASI. Ada 1 detail sampingan (pidato di F5) yang tidak terverifikasi dan tidak dipakai.
- **Juga gagal dibuka (tidak dihitung sebagai klaim):** studentaid.gov soal kapitalisasi bunga (timeout). Halaman Ask CFPB soal amortisasi auto loan (en-831) dan soal transfer servicer saat bencana (en-1521) terbuka tapi tidak memuat klaim yang dicari, jadi tidak dipakai.

## Bagian premis yang dibantah sumber nyata

1. **Memindahkan utang ke debitur baru tanpa persetujuan.** Di dunia nyata, mengganti debitur adalah novasi dan butuh persetujuan (C39). Yang bisa dialihkan tanpa persetujuan debitur hanyalah **hak tagih** kreditur (C34, C36, C37), dan itu pun hanya pada umumnya (C38). Premis "bank memindahkan utang hero ke Oliver" **tidak mungkin secara hukum nyata**. Ini hanya aman kalau "emergency transfer clause" ditandai jelas sebagai aturan fiktif dunia film (WORLD_RULES sudah menyebutnya fiktif).
2. **Eksposur ~$1T ke satu peminjam.** Akan melanggar batas pinjaman satu peminjam (C12: 15%/+10% modal dan surplus) dan batas large exposure Basel (C14: 25% Tier 1), kecuali modal banknya triliunan dolar (lihat perhitungan sendiri di bagian 3). Di film ini bisa jadi **bukti pelanggaran**, bukan hal normal.
3. **"Gagal bayar mengancam deposan."** Sebagian benar (C10), tapi simpanan yang dijamin (≤$250.000 per kategori, bank berasuransi) dilindungi (C42, C43). Skenario jangan menunjukkan deposan kecil kehilangan simpanan yang dijamin. Yang wajar: antrean panik, layanan terganggu, simpanan di atas batas berisiko, pemegang saham rugi.
4. **Bank runtuh ≠ utang hilang.** Kalau bank gagal, kewajiban peminjam tetap ada (C44) dan pinjaman bisa dijual (C36). Jangan ada dialog atau visual yang menyiratkan Oliver bebas utang karena banknya bangkrut.
5. **Restrukturisasi sebagai kemenangan debitur.** Kreditur tidak wajib setuju (C28), dan restrukturisasi berarti kerugian bagi bank (C26) dan biaya bagi peminjam (C27, C28). STORY_BIBLE sudah menulis "no claim that a real debtor can force those outcomes". Itu harus tetap terasa di layar lewat pengawas fiktif.

Bagian yang **didukung** sumber: utang = aset bank (C01), risiko konsentrasi (C11, C16), pemilik menanggung kerugian pertama (C21), pinjaman dijaminkan untuk pendanaan bank sendiri (C24), media sosial mempercepat rush (C23), fee terpisah dari bunga (C05).

---

## Implikasi untuk skenario

**LAKUKAN**
- Tampilkan **biaya pemakaian (fee) dan bunga sebagai dua baris ledger terpisah** (C05; WORLD_RULES). Bunga tidak mencakup fee.
- Tampilkan baris **Principal** terpisah dari Interest dan Fees (C03). Pembayaran Oliver dipakai untuk fee dan bunga dulu (C04), jadi pokoknya tidak turun. Gag ini sah.
- Tulis di kontrak fiktif **bagaimana** bunga dihitung (misalnya harian) dan apakah bunga yang tidak dibayar ditambahkan ke pokok (C06, C07). Pakai aturan yang sama di setiap shot.
- Sebut utang Oliver sebagai **aset terbesar bank** (C01) yang **terkonsentrasi** (C11, C16) dan **dijaminkan** untuk pendanaan bank (C24), sesuai late reveal STORY_BIBLE.
- Gambarkan gagal bayar sebagai **kerugian nyata**: kekuatan dibekukan (fiktif), kerugian dihapusbukukan bank (C19), modal tergerus (C20), rush dipercepat media sosial (C23).
- Restrukturisasi di S10–S11: tunjukkan pengurangan pokok/bunga/tenor (C25), **pemilik bank menanggung rugi lebih dulu** (C21), dan Oliver kehilangan sesuatu (kekuatannya). Jangan buat terasa gratis (C26–C28).
- Repossession fiktif harus terasa prosedural dan berdokumen (C31), bukan perampasan dengan kekerasan.
- Tanamkan sejak awal (S02) bahwa transfer darurat itu **klausul fiktif** di kontrak kekuatan. Di dunia nyata pergantian debitur butuh persetujuan (C39).
- Pakai pengawas independen **fiktif**, tanpa nama, logo atau seragam FDIC/Fed/OCC (C41, C45).
- Pasang disclaimer dari kit di end card/deskripsi: “A fictional world inspired by real financial ideas. Not financial advice.”

**JANGAN**
- Jangan tunjukkan gagal bayar atau kebangkrutan sebagai hal tanpa akibat atau "kekebalan" (WORLD_RULES; C19, C27, C28).
- Jangan bilang utang yang besar membuat peminjam bisa memaksa bank. Kalau Oliver punya "leverage" negosiasi, itu karena bukti pelanggaran dan pengawas fiktif, bukan hak hukum debitur.
- Jangan tunjukkan deposan kecil kehilangan simpanan yang dijamin (C42, C43).
- Jangan buat bank runtuh sebagai jalan keluar Oliver dari utang (C44).
- Jangan sebut "jual pinjaman" untuk apa yang dilakukan Ledger. Menjual pinjaman mengganti kreditur (C34). Ledger mengganti **debitur**, dan itu hanya mungkin lewat klausul fiktif.
- Jangan bilang konsentrasi itu ilegal (C11). Katakan konsentrasi sebesar ini melampaui batas dan berbahaya (C12, C14).
- Jangan kutip definisi compound interest sebagai "menurut sumber resmi" sampai C08 terverifikasi.
- Jangan meniru elemen khas film pembanding (F1–F5): cameo yang menjelaskan istilah ke kamera, taruhan dua bersaudara, uang bulan madu di loket, tantangan menghabiskan uang.

---

## Pertanyaan terbuka untuk Farhan

1. **Setting yurisdiksi:** apakah kotanya implisit Amerika (dolar, sehingga FDIC/12 CFR 32 jadi rujukan analogi), atau kota fiktif tanpa negara? Ini menentukan istilah di layar (misalnya "deposit insurance" generik vs. tidak disebut sama sekali).
2. **Compounding:** apakah bunga di kontrak fiktif ditambahkan ke pokok (sehingga utang naik sendiri, C07) atau bunga sederhana? Ini memengaruhi kapan Oliver mendekati batas aman <$1T.
3. **Batas aman (safety covenant) <$1T:** angka pastinya berapa, dan di shot mana ditanam sebelum klimaks? (G02 mencatat ini belum ada di beat timeline.)
4. **Deposan di klimaks:** apakah taruhan S08 cukup berupa layanan kota terganggu dan simpanan besar/bisnis yang berisiko, tanpa menyiratkan simpanan kecil yang dijamin hilang (C42)?
5. **Pengawas independen:** mau dimodelkan longgar dari peran receiver/penjamin (C41) atau dibuat sepenuhnya fiktif dan abstrak?
6. **Detail teknis di layar:** apakah angka batas 15%/25% (C12, C14) boleh muncul sebagai teks dokumen di S07/S10, atau cukup visual "MELEBIHI BATAS" tanpa angka?
7. **Kutipan resmi yang belum terbuka:** perlukah saya coba lagi eCFR (C12b) dan investor.gov (C08) dari jaringan lain sebelum G03, atau cukup Cornell LII + CFPB?

## Jawaban Farhan (2026-12-13)
1. Kota fiktif yang memakai dolar, tanpa nama lembaga nyata (FDIC/OCC/Basel tidak disebut di layar; dipakai hanya sebagai rujukan analogi).
2. Bunga dihitung harian, dikapitalisasi bulanan.
3. Batas aman tepat $1T. Tagihan yang menembus batas langsung jatuh tempo. Ditanam di S05.
4. Deposan kecil aman. Yang berisiko: simpanan besar milik bisnis.
5. Pengawas fiktif dan abstrak.
6. Di layar cukup "OVER LIMIT", tanpa angka 15%/25%.
7. Cornell LII + CFPB cukup.
