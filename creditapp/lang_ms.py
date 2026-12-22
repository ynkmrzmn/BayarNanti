"""Bahasa Melayu for every English string on the pages (see creditapp/i18n.py).

Keys are the English text exactly as written in the templates, dashboard.js and the Python code;
{placeholders} must appear in both. tests/test_i18n.py fails if a page string is missing here.

Terms used throughout: score = skor, pass mark = markah lulus, miss a payment = terlepas bayaran,
default = gagal bayar, scorecard = kad skor, credit limit = had kredit, lender = pemberi pinjaman,
habit = tabiat, keeps the credit = kekal dapat kredit, turned down = ditolak.
"""

MS = {
    # ---------------------------------------------------------------- site frame and menu
    "BayarNanti: a credit risk portfolio project": "BayarNanti: projek portfolio risiko kredit",
    "Credit risk scorecard and lending strategy for BayarNanti, a buy now, pay later product: score customers, run batch files and explore the cutoff trade-off.":
        "Kad skor risiko kredit dan strategi pinjaman untuk BayarNanti, produk beli sekarang, bayar kemudian: skor pelanggan, proses fail pukal dan terokai kesan markah lulus.",
    "Main": "Utama",
    "Overview": "Gambaran keseluruhan",
    "Example": "Contoh",
    "Strategy": "Strategi",
    "Score a customer": "Skor pelanggan",
    "Score checker": "Semak skor",
    "Batch": "Pukal",
    "Currency": "Mata wang",
    "Set": "Tetapkan",
    "More options": "Pilihan lain",
    "More pages": "Halaman lain",
    "Model": "Model",
    "The points table and how it was tested": "Jadual mata dan cara ia diuji",
    "Get decisions from code": "Dapatkan keputusan melalui kod",
    "Language": "Bahasa",
    "Appearance": "Paparan",
    "Light": "Cerah",
    "Dark": "Gelap",
    "Auto": "Auto",
    '<b>Data.</b> UCI "Default of Credit Card Clients" (Yeh &amp; Lien, 2009): credit card customers of a Taiwanese bank, April to September 2005, original amounts in NT$. The model was trained on 60% of the 24,000 customers; dashboard figures are measured on a 20% holdout it never saw.':
        '<b>Data.</b> UCI "Default of Credit Card Clients" (Yeh &amp; Lien, 2009): pelanggan kad kredit sebuah bank di Taiwan, April hingga September 2005, jumlah asal dalam NT$. Model dilatih pada 60% daripada 24,000 pelanggan; angka papan pemuka diukur pada 20% pelanggan yang diasingkan dan tidak pernah dilihat oleh model.',
    "<b>Method.</b> Monotonic WOE binning and a points scorecard ({base} points = {odds}:1 odds, {pdo} points to double the odds), a gradient-boosting challenger, and a break-even cutoff from unit economics. Margin and loss figures are illustrative assumptions, not any lender's real numbers. Model version {version}.":
        "<b>Kaedah.</b> Pembahagian WOE monotonik dan kad skor berasaskan mata ({base} mata = peluang {odds}:1, {pdo} mata untuk menggandakan peluang), model pencabar gradient boosting, dan markah lulus pulang modal daripada ekonomi unit. Angka margin dan kerugian ialah andaian contoh, bukan angka sebenar mana-mana pemberi pinjaman. Versi model {version}.",
    "Currency.": "Mata wang.",
    "Project by Nurul Shazliana Kamaruzaman · code and full write-up:": "Projek oleh Nurul Shazliana Kamaruzaman · kod dan penerangan penuh:",
    "What this means:": "Maksudnya:",

    # ---------------------------------------------------------------- currencies and rates
    "New Taiwan dollar": "Dolar Baharu Taiwan",
    "Malaysian ringgit": "Ringgit Malaysia",
    "US dollar": "Dolar AS",
    "Taiwan: banks pay a 5% gross business receipts tax on core income.":
        "Taiwan: bank membayar cukai penerimaan perniagaan kasar 5% atas pendapatan teras.",
    "Malaysia: 8% service tax on fee-based financial services; interest itself is exempt.":
        "Malaysia: cukai perkhidmatan 8% atas perkhidmatan kewangan berasaskan yuran; faedah itu sendiri dikecualikan.",
    "US: no sales-type tax on interest income (income tax is not modelled).":
        "AS: tiada cukai jenis jualan atas pendapatan faedah (cukai pendapatan tidak dimodelkan).",
    "Amounts are in New Taiwan dollars (NT$), the currency the model was built in.":
        "Jumlah dalam Dolar Baharu Taiwan (NT$), mata wang yang digunakan untuk membina model.",
    "live rate": "kadar semasa",
    "built-in rate: the live rate service was unavailable": "kadar terbina dalam: perkhidmatan kadar semasa tidak dapat dicapai",
    "Amounts are shown in {name} at NT$1 = {rate} ({kind}{when}). Scoring always happens in NT$, so the currency never changes a score.":
        "Jumlah dipaparkan dalam {name} pada NT$1 = {rate} ({kind}{when}). Pemarkahan sentiasa dibuat dalam NT$, jadi mata wang tidak pernah mengubah skor.",

    # ---------------------------------------------------------------- glossary (the (i) hints)
    "A number from {min} to {max}, made by adding up points for good money habits. Higher means safer.":
        "Nombor dari {min} hingga {max}, hasil campuran mata untuk tabiat kewangan yang baik. Lebih tinggi bermakna lebih selamat.",
    "The pass mark ({cutoff}). Customers at or above it keep their credit; below it, they don't.":
        "Markah lulus ({cutoff}). Pelanggan pada atau melebihi markah ini kekal dapat kredit; di bawahnya, tidak.",
    "Missing a payment: here, not paying the bill that is due next month.":
        "Terlepas bayaran: di sini bermaksud tidak membayar bil yang perlu dibayar bulan depan.",
    "How likely the customer is to miss next month's payment, based on what happened to similar customers before.":
        "Kemungkinan pelanggan terlepas bayaran bulan depan, berdasarkan apa yang berlaku kepada pelanggan yang serupa sebelum ini.",
    "4,800 real customers kept aside while the model was built, so the results show how it does on people it has never seen.":
        "4,800 pelanggan sebenar yang diasingkan semasa model dibina, jadi keputusan menunjukkan prestasinya pada orang yang tidak pernah dilihatnya.",
    "The most a customer is allowed to spend on credit.": "Jumlah maksimum yang boleh dibelanjakan oleh pelanggan secara kredit.",
    "Whether the customer paid on time that month, or how many months behind they were.":
        "Sama ada pelanggan membayar tepat pada masanya bulan itu, atau berapa bulan mereka tertunggak.",
    "What the customer owed on their statement that month.": "Jumlah yang terhutang oleh pelanggan dalam penyata bulan itu.",
    "How much the customer actually paid back that month.": "Jumlah sebenar yang dibayar balik oleh pelanggan bulan itu.",
    "What the lender charges a year on the amount owed, including fees.":
        "Caj setahun yang dikenakan oleh pemberi pinjaman atas jumlah terhutang, termasuk yuran.",
    "Tax the lender pays on its interest and fee income. It reduces profit.":
        "Cukai yang dibayar oleh pemberi pinjaman atas pendapatan faedah dan yurannya. Ia mengurangkan untung.",
    "What it costs the lender to borrow the money it lends out and to run the accounts.":
        "Kos pemberi pinjaman untuk meminjam wang yang dipinjamkannya dan untuk menguruskan akaun.",
    "How much of an unpaid balance is never recovered.": "Bahagian baki tertunggak yang tidak pernah dapat dikutip semula.",
    "The pass mark where approving one more customer stops making money on average.":
        "Markah lulus di mana meluluskan seorang lagi pelanggan tidak lagi menguntungkan secara purata.",
    "A points table: each habit is worth some points and the score is the total. Banks use it because every decision can be explained.":
        "Jadual mata: setiap tabiat bernilai beberapa mata dan skor ialah jumlahnya. Bank menggunakannya kerana setiap keputusan boleh diterangkan.",
    "Gradient boosting: a more complex machine-learning model, used as a challenger to check whether a fancier model earns more.":
        "Gradient boosting: model pembelajaran mesin yang lebih kompleks, digunakan sebagai pencabar untuk menyemak sama ada model yang lebih canggih lebih menguntungkan.",
    "The obvious baseline: say no to anyone who is currently late on a payment.":
        "Asas perbandingan yang paling mudah: tolak sesiapa yang sedang lewat membayar.",
    "The habits that cost the customer the most points. Lenders give these when they say no.":
        "Tabiat yang paling banyak mengurangkan mata pelanggan. Pemberi pinjaman memberikan sebab ini apabila mereka menolak.",
    "A standard measure of how well a model separates people who pay from people who don't: 0 is guessing, 1 is perfect.":
        "Ukuran standard sejauh mana model dapat membezakan orang yang membayar daripada yang tidak: 0 ialah meneka, 1 ialah sempurna.",
    "Checks that scores on new customers look like scores on the customers the model learned from. Below 0.10 means stable.":
        "Menyemak bahawa skor pelanggan baharu menyerupai skor pelanggan yang dipelajari oleh model. Di bawah 0.10 bermakna stabil.",
    "Each group's approval rate divided by the best-treated group's. Below 0.80 is a warning sign.":
        "Kadar kelulusan setiap kumpulan dibahagi dengan kadar kumpulan yang paling baik dilayan. Di bawah 0.80 ialah tanda amaran.",

    # ---------------------------------------------------------------- shared words
    "Score": "Skor",
    "Points": "Mata",
    "points": "mata",
    "Habit": "Tabiat",
    "Approved": "Diluluskan",
    "Declined": "Ditolak",
    "Approve": "Lulus",
    "Decline": "Tolak",
    "✓ Approved": "✓ Diluluskan",
    "✕ Declined": "✕ Ditolak",
    "✓ Keeps the credit": "✓ Kekal dapat kredit",
    "✕ Credit paused": "✕ Kredit digantung",
    "Profit": "Untung",
    "Scorecard": "Kad skor",
    "AI model": "Model AI",
    "Guided example": "Contoh berpandu",
    "Batch scoring": "Pemarkahan pukal",
    "Strategy simulator": "Simulator strategi",
    "How the model works": "Cara model berfungsi",
    "{n} customers": "{n} pelanggan",
    "+{n} pts": "+{n} mata",
    "−{n} pts": "−{n} mata",

    # ---------------------------------------------------------------- overview
    "Portfolio project · credit risk and data science · built on 24,000 real customers":
        "Projek portfolio · risiko kredit dan sains data · dibina daripada 24,000 pelanggan sebenar",
    "Who should keep their BayarNanti credit next month?": "Siapa yang patut kekal dapat kredit BayarNanti bulan depan?",
    'Every month, a "buy now, pay later" company has to decide which customers can keep spending on credit. Say yes to too many and unpaid bills wipe out the profit; say yes to too few and good customers walk away. This project builds the tool that makes that decision: fairly, profitably and with a clear reason every time.':
        'Setiap bulan, syarikat "beli sekarang, bayar kemudian" perlu memutuskan pelanggan mana yang boleh terus berbelanja secara kredit. Terlalu ramai diluluskan, bil tertunggak menghapuskan untung; terlalu sedikit, pelanggan yang baik akan pergi. Projek ini membina alat yang membuat keputusan itu: secara adil, menguntungkan dan dengan sebab yang jelas setiap kali.',
    "See a guided example": "Lihat contoh berpandu",
    "Try the strategy simulator": "Cuba simulator strategi",
    "{money} profit": "Untung {money}",
    "instead of a {money} loss, tested on {n} real customers {h}": "berbanding rugi {money}, diuji pada {n} pelanggan sebenar {h}",
    "{k} in 100": "{k} daripada 100",
    "customers who would have missed a payment are spotted before it happens":
        "pelanggan yang akan terlepas bayaran dikesan sebelum ia berlaku",
    'Every "no"': 'Setiap "tidak"',
    "comes with the reasons behind it, and age and gender are never used":
        "disertakan dengan sebabnya, dan umur serta jantina tidak pernah digunakan",
    "The problem in one minute": "Masalahnya, dalam satu minit",
    "Think of lending money to 100 friends. Most pay you back with a small thank-you; a few never do. The question is who you keep lending to. Below is what each choice would have made or lost on {n} real customers ({symbol}M = millions).":
        "Bayangkan anda meminjamkan wang kepada 100 orang kawan. Kebanyakannya membayar balik dengan sedikit tanda terima kasih; segelintir tidak pernah membayar. Persoalannya, kepada siapa anda terus meminjamkan wang? Di bawah ialah untung atau rugi setiap pilihan pada {n} pelanggan sebenar ({symbol}M = juta).",
    "Lend to everyone": "Beri pinjam kepada semua",
    "Loses money": "Rugi",
    "a loss: the few who never pay back cost more than everyone else earns":
        "rugi: segelintir yang tidak membayar balik menelan kos lebih besar daripada untung daripada orang lain",
    "Lend to no one": "Tidak beri pinjam kepada sesiapa",
    "Earns nothing": "Tiada pendapatan",
    "no risk, but no income either, and good customers leave": "tiada risiko, tetapi tiada pendapatan, dan pelanggan yang baik pergi",
    "Lend wisely": "Beri pinjam dengan bijak",
    "This project": "Projek ini",
    "a profit: keep lending to the {k} in 100 customers most likely to pay back":
        "untung: terus meminjamkan kepada {k} daripada 100 pelanggan yang paling mungkin membayar balik",
    "How it works, in four steps": "Cara ia berfungsi, dalam empat langkah",
    "Learn from the past": "Belajar daripada masa lalu",
    "Look at 24,000 real credit card customers: how they paid over six months, and who missed their next payment.":
        "Kaji 24,000 pelanggan kad kredit sebenar: cara mereka membayar selama enam bulan, dan siapa yang terlepas bayaran seterusnya.",
    "Turn habits into points": "Tukar tabiat kepada mata",
    "Paying on time, paying the full bill and not maxing out the card each earn points. Add them up to get a score {h}.":
        "Membayar tepat pada masanya, membayar bil penuh dan tidak menggunakan had kad sepenuhnya masing-masing memberi mata. Jumlahkan untuk mendapat skor {h}.",
    "Set a pass mark with money maths": "Tetapkan markah lulus dengan kiraan wang",
    "One unpaid bill costs about as much as {k} good customers earn, which puts the pass mark at {cutoff} {h}.":
        "Satu bil tertunggak menelan kos lebih kurang sama dengan untung daripada {k} pelanggan yang baik, jadi markah lulus ialah {cutoff} {h}.",
    "Explain and check every decision": "Terangkan dan semak setiap keputusan",
    "Customers who are turned down get the reasons {h}, and approval rates are checked across age and gender groups.":
        "Pelanggan yang ditolak diberi sebabnya {h}, dan kadar kelulusan disemak mengikut kumpulan umur dan jantina.",
    "Try it": "Cuba sendiri",
    "Each page answers one question. Start with the guided example if you only have two minutes.":
        "Setiap halaman menjawab satu soalan. Mulakan dengan contoh berpandu jika anda hanya ada dua minit.",
    "Meet Aina and Ben": "Kenali Aina dan Ben",
    "Two customers, one approved and one turned down, and exactly why": "Dua pelanggan, seorang diluluskan dan seorang ditolak, serta sebabnya",
    "How strict should we be?": "Sejauh mana kita perlu berhati-hati?",
    "Move the pass mark and watch profit and missed payments change": "Ubah markah lulus dan lihat perubahan untung serta bayaran terlepas",
    "Check one person": "Semak seorang pelanggan",
    "Enter six months of history and get a decision with reasons": "Masukkan sejarah enam bulan dan dapatkan keputusan beserta sebab",
    "What does 538 mean?": "Apa maksud skor 538?",
    "Turn any score into a chance of missing a payment": "Tukar sebarang skor kepada peluang terlepas bayaran",
    "Check thousands at once": "Semak ribuan sekali gus",
    "Upload a spreadsheet and download every decision": "Muat naik hamparan dan muat turun setiap keputusan",
    "See the points table": "Lihat jadual mata",
    "Every habit and its points, so anyone can check a decision by hand": "Setiap tabiat dan matanya, supaya sesiapa pun boleh menyemak keputusan secara manual",
    "Skills this project demonstrates": "Kemahiran yang ditunjukkan oleh projek ini",
    "Data and modelling": "Data dan pemodelan",
    "Python, pandas and scikit-learn; cleaning real data; a bank-style credit scorecard {h1} built from scratch; a machine-learning challenger {h2}; testing on customers the model never saw.":
        "Python, pandas dan scikit-learn; membersihkan data sebenar; kad skor kredit gaya bank {h1} yang dibina dari awal; model pencabar pembelajaran mesin {h2}; ujian pada pelanggan yang tidak pernah dilihat oleh model.",
    "Business thinking": "Pemikiran perniagaan",
    "Choosing the pass mark from profit, not accuracy; comparing against a simple rule {h}; showing how interest, tax and costs change the decision.":
        "Memilih markah lulus berdasarkan untung, bukan ketepatan; membandingkan dengan peraturan mudah {h}; menunjukkan bagaimana faedah, cukai dan kos mengubah keputusan.",
    "Responsible lending": "Pinjaman bertanggungjawab",
    "No age or gender in the score; reasons for every decline; a fairness check {h} on who gets approved.":
        "Tiada umur atau jantina dalam skor; sebab untuk setiap penolakan; semakan keadilan {h} tentang siapa yang diluluskan.",
    "Engineering": "Kejuruteraan",
    "A Flask web app and JSON API, live currency conversion, strict input checks and security headers, and an automated test suite that checks the app scores exactly like the analysis.":
        "Aplikasi web Flask dan API JSON, penukaran mata wang semasa, semakan input yang ketat dan pengepala keselamatan, serta ujian automatik yang memastikan aplikasi memberi skor sama seperti analisis.",

    # ---------------------------------------------------------------- guided example
    "Guided example · two made-up customers, scored live by the real model":
        "Contoh berpandu · dua pelanggan rekaan, diskor secara langsung oleh model sebenar",
    "Both have a BayarNanti account. At the end of the month the app looks at their last six months and decides whether they keep their credit. Follow the three steps below to see how.":
        "Kedua-duanya mempunyai akaun BayarNanti. Pada hujung bulan, aplikasi melihat enam bulan terakhir mereka dan memutuskan sama ada mereka kekal dapat kredit. Ikuti tiga langkah di bawah untuk melihat caranya.",
    "What the app sees": "Apa yang dilihat oleh aplikasi",
    "Their money habits over six months": "Tabiat kewangan mereka selama enam bulan",
    "Aina uses her BayarNanti account for groceries and bills, and clears it every month.":
        "Aina menggunakan akaun BayarNantinya untuk barang dapur dan bil, dan menjelaskannya setiap bulan.",
    "Paid in full and on time every month for six months": "Bayar penuh dan tepat pada masanya setiap bulan selama enam bulan",
    "Uses only a small part of her credit limit": "Hanya menggunakan sebahagian kecil had kreditnya",
    "Pays back what she owes, not just the minimum": "Membayar balik apa yang terhutang, bukan sekadar bayaran minimum",
    "Ben has been struggling lately: his balance is close to his limit and he has fallen behind.":
        "Ben sedang bergelut kebelakangan ini: bakinya hampir mencecah had dan dia sudah tertunggak.",
    "Two months behind on his payments right now": "Tertunggak dua bulan bayaran sekarang",
    "Paid nothing last month": "Tidak membayar apa-apa bulan lepas",
    "Uses almost all of his credit limit": "Menggunakan hampir semua had kreditnya",
    "Catch up on the overdue payments first: that is worth the most points": "Jelaskan bayaran tertunggak dahulu: itu paling banyak mata",
    "Pay something every month, even if it is small": "Bayar sesuatu setiap bulan, walaupun sedikit",
    "Bring the balance down below the limit": "Kurangkan baki supaya di bawah had",
    "The score": "Skor",
    "Points for each habit, added up": "Mata untuk setiap tabiat, dijumlahkan",
    "Good habits earn more points. The total is the score {h1}; at or above {cutoff} {h2} the customer keeps their credit.":
        "Tabiat yang baik memberi lebih banyak mata. Jumlahnya ialah skor {h1}; pada atau melebihi {cutoff} {h2} pelanggan kekal dapat kredit.",
    "chance of missing next month's payment {h}": "peluang terlepas bayaran bulan depan {h}",
    "points from the pass mark": "mata berbanding markah lulus",
    "The decision": "Keputusan",
    "Why, in plain words": "Kenapa, dalam bahasa mudah",
    "{name} is {n} points above the pass mark. People with habits like these rarely miss a payment, so the credit stays open.":
        "{name} berada {n} mata melebihi markah lulus. Orang dengan tabiat seperti ini jarang terlepas bayaran, jadi kreditnya kekal dibuka.",
    "The habits that earned full points:": "Tabiat yang mendapat mata penuh:",
    "Still a few points short on: {habit} ({level}, −{n} pts). Nothing to worry about.":
        "Masih kurang beberapa mata pada: {habit} ({level}, −{n} mata). Tidak perlu risau.",
    "{name} is {n} points below the pass mark. The habits that cost the most points {h}:":
        "{name} berada {n} mata di bawah markah lulus. Tabiat yang paling banyak mengurangkan mata {h}:",
    "What {name} can do": "Apa yang {name} boleh lakukan",
    "Open {name} in Score a customer": "Buka {name} dalam Skor pelanggan",
    "What does {score} mean?": "Apakah maksud {score}?",
    "Every habit, side by side": "Perbandingan setiap tabiat",
    "The full points table for both customers. The best possible points for each habit are shown after the slash.":
        "Jadual mata penuh untuk kedua-dua pelanggan. Mata terbaik yang mungkin untuk setiap tabiat ditunjukkan selepas garis miring.",
    "Now try it yourself": "Sekarang cuba sendiri",
    "Open Ben and change last month's payment to “Paid in full”, then score him again to see how much one habit matters.":
        "Buka Ben dan tukar bayaran bulan lepas kepada “Bayar penuh”, kemudian skor semula untuk melihat betapa pentingnya satu tabiat.",
    "Change Ben's habits": "Tukar tabiat Ben",
    "See the whole business": "Lihat keseluruhan perniagaan",

    # ---------------------------------------------------------------- strategy page
    "Strategy simulator · results on {n} test customers the model never saw {h}":
        "Simulator strategi · keputusan pada {n} pelanggan ujian yang tidak pernah dilihat oleh model {h}",
    "How strict should the lender be?": "Sejauh mana pemberi pinjaman perlu berhati-hati?",
    'Saying yes to everyone loses money. A simple "no to anyone already late" rule fixes most of that, and the scorecard does slightly better while explaining every decision. A more complex AI model only earns more when the company wants to approve almost everyone.':
        'Meluluskan semua orang mendatangkan rugi. Peraturan mudah "tolak sesiapa yang sudah lewat" membetulkan kebanyakannya, dan kad skor lebih baik sedikit sambil menerangkan setiap keputusan. Model AI yang lebih kompleks hanya lebih menguntungkan apabila syarikat mahu meluluskan hampir semua orang.',
    "Profit if we approve everyone, compared with the scorecard at your pass mark": "Untung jika semua diluluskan, berbanding kad skor pada markah lulus anda",
    "The scorecard's extra profit over the simple rule {h}, at your pass mark": "Untung tambahan kad skor berbanding peraturan mudah {h}, pada markah lulus anda",
    "These figures follow the pass mark and settings below.": "Angka ini berubah mengikut markah lulus dan tetapan di bawah.",
    "Extra profit from the AI model {h} when approving 90% of customers": "Untung tambahan daripada model AI {h} apabila meluluskan 90% pelanggan",
    "Choose the pass mark, see what happens": "Pilih markah lulus, lihat apa yang berlaku",
    "Everyone with a score {h} at or above the pass mark keeps their credit. Customers who pay back earn the lender interest; customers who don't cost it part of what they owe. Move the sliders to see the trade-off, or press the button to find the pass mark that earns the most.":
        "Sesiapa yang skornya {h} pada atau melebihi markah lulus kekal dapat kredit. Pelanggan yang membayar balik memberi faedah kepada pemberi pinjaman; yang tidak membayar menyebabkan kerugian sebahagian daripada hutang mereka. Gerakkan peluncur untuk melihat kesannya, atau tekan butang untuk mencari markah lulus yang paling menguntungkan.",
    "Pass mark (score cutoff) {h}": "Markah lulus (had skor) {h}",
    "Interest charged (APR) {h}": "Faedah dikenakan (APR) {h}",
    "A year, as a share of what the customer owes": "Setahun, sebagai peratus daripada hutang pelanggan",
    "Tax on interest and fees {h}": "Cukai atas faedah dan yuran {h}",
    "Default for {code}: {note} Check current rules.": "Lalai untuk {code}: {note} Semak peraturan semasa.",
    "Cost of lending {h}": "Kos pinjaman {h}",
    "Lost if unpaid {h}": "Hilang jika tidak dibayar {h}",
    "Share of the unpaid balance never recovered": "Bahagian baki tertunggak yang tidak dapat dikutip semula",
    "Find the best pass mark": "Cari markah lulus terbaik",
    "Reset": "Set semula",
    "Customers approved": "Pelanggan diluluskan",
    "Of those, how many miss a payment {h}": "Daripada mereka, berapa ramai terlepas bayaran {h}",
    "Missed payments avoided": "Bayaran terlepas yang dielakkan",
    "Profit on the test customers": "Untung daripada pelanggan ujian",
    "Approving more people earns more, up to a point": "Lebih ramai diluluskan, lebih untung, tetapi hanya sehingga satu tahap",
    "Read it left to right. On the left the lender is strict and only the safest customers get credit; on the right almost everyone does. Profit rises at first, peaks, then falls once the extra customers cost more in unpaid bills than they bring in. Below the zero line the lender is losing money.":
        "Baca dari kiri ke kanan. Di sebelah kiri pemberi pinjaman ketat dan hanya pelanggan paling selamat dapat kredit; di sebelah kanan hampir semua orang dapat. Untung naik pada mulanya, memuncak, kemudian turun apabila pelanggan tambahan menyebabkan bil tertunggak lebih besar daripada pendapatan yang dibawa. Di bawah garis sifar, pemberi pinjaman sedang rugi.",
    "Your pass mark": "Markah lulus anda",
    "Profit for each share of customers approved, for the scorecard and the AI model":
        "Untung untuk setiap peratus pelanggan yang diluluskan, bagi kad skor dan model AI",
    "Lower scores miss more payments": "Lebih rendah skor, lebih kerap terlepas bayaran",
    "Each bar is a group of customers with similar scores. Its height shows how many in every 100 of them missed a payment. Grey bars are turned down at your pass mark; orange bars keep their credit. Move the pass mark to see the line shift.":
        "Setiap bar ialah sekumpulan pelanggan dengan skor yang hampir sama. Ketinggiannya menunjukkan berapa daripada setiap 100 orang yang terlepas bayaran. Bar kelabu ditolak pada markah lulus anda; bar oren kekal dapat kredit. Gerakkan markah lulus untuk melihat garisnya beralih.",
    "Keep their credit": "Kekal dapat kredit",
    "Turned down": "Ditolak",
    "How many in every 100 customers missed a payment, for each score group, with the pass mark":
        "Berapa daripada setiap 100 pelanggan yang terlepas bayaran, bagi setiap kumpulan skor, dengan markah lulus",
    "Profit for each way of deciding, at these settings": "Untung bagi setiap cara membuat keputusan, pada tetapan ini",
    "Is it fair?": "Adakah ia adil?",
    "Gender, age, education and marital status are never used to score anyone. They are used only here, to check who gets approved. Bars show each group's approval rate at the pass mark above; underneath is how often approved people in that group miss a payment, and how the group compares with the best-treated one {h}.":
        "Jantina, umur, pendidikan dan status perkahwinan tidak pernah digunakan untuk memberi skor. Ia hanya digunakan di sini, untuk menyemak siapa yang diluluskan. Bar menunjukkan kadar kelulusan setiap kumpulan pada markah lulus di atas; di bawahnya ialah kekerapan orang yang diluluskan dalam kumpulan itu terlepas bayaran, dan perbandingan kumpulan itu dengan kumpulan yang paling baik dilayan {h}.",
    "At the pass mark of {cutoff}, every group is approved at least 90% as often as the best-treated group, well above the 80% warning line. Customers under 30 are approved least often: in this data they have much lower credit limits (typically {young} against {mid} for 30 to 44) and are more often behind on payments, both of which the scorecard does see. Once approved, every group misses payments at a similar rate.":
        "Pada markah lulus {cutoff}, setiap kumpulan diluluskan sekurang-kurangnya 90% sekerap kumpulan yang paling baik dilayan, jauh melebihi garis amaran 80%. Pelanggan bawah 30 tahun paling jarang diluluskan: dalam data ini had kredit mereka jauh lebih rendah (biasanya {young} berbanding {mid} bagi umur 30 hingga 44) dan mereka lebih kerap tertunggak, dan kedua-duanya memang dilihat oleh kad skor. Selepas diluluskan, setiap kumpulan terlepas bayaran pada kadar yang hampir sama.",
    # dashboard.js
    "Most profit": "Untung tertinggi",
    "Profit ({symbol} million)": "Untung ({symbol} juta)",
    "Share of customers who get credit": "Peratus pelanggan yang dapat kredit",
    "Loss": "Rugi",
    "Approve {pct} of customers": "Luluskan {pct} pelanggan",
    "Scorecard: {money}": "Kad skor: {money}",
    "AI model: {money}": "Model AI: {money}",
    "Pass mark {cutoff}": "Markah lulus {cutoff}",
    "Out of 100 customers, how many missed a payment": "Daripada 100 pelanggan, berapa yang terlepas bayaran",
    "Scores {from} to {to}": "Skor {from} hingga {to}",
    "{k} in 100 missed a payment": "{k} daripada 100 terlepas bayaran",
    "turned down at this pass mark": "ditolak pada markah lulus ini",
    "keep their credit at this pass mark": "kekal dapat kredit pada markah lulus ini",
    "Say yes to everyone": "Luluskan semua",
    "Simple rule: no to anyone already late": "Peraturan mudah: tolak sesiapa yang sudah lewat",
    "Scorecard, pass mark {cutoff}": "Kad skor, markah lulus {cutoff}",
    "AI model, approving the same number": "Model AI, meluluskan bilangan yang sama",
    "AI model (gradient boosting)": "Model AI (gradient boosting)",
    "{rate} approved · {bad} miss a payment": "{rate} diluluskan · {bad} terlepas bayaran",
    "Gender": "Jantina",
    "Age": "Umur",
    "Female": "Perempuan",
    "Male": "Lelaki",
    "Under 30": "Bawah 30",
    "30 to 44": "30 hingga 44",
    "45 and over": "45 ke atas",
    "{badA} of those approved miss a payment ({base} of the whole group) · {ratio} vs best-treated group · {n} customers":
        "{badA} daripada yang diluluskan terlepas bayaran ({base} daripada seluruh kumpulan) · {ratio} berbanding kumpulan yang paling baik dilayan · {n} pelanggan",
    "So each good customer earns the lender {pct} of what they owe (interest after tax, minus costs)":
        "Jadi setiap pelanggan yang baik memberi untung {pct} daripada hutangnya kepada pemberi pinjaman (faedah selepas cukai, tolak kos)",
    "Best pass mark at these settings: {cut} (approve anyone with less than a {pct} chance of missing a payment)":
        "Markah lulus terbaik pada tetapan ini: {cut} (luluskan sesiapa yang peluang terlepas bayarannya kurang daripada {pct})",
    "At these settings interest after tax doesn't cover the costs, so no customer is worth approving.":
        "Pada tetapan ini faedah selepas cukai tidak menampung kos, jadi tiada pelanggan yang berbaloi diluluskan.",
    "{k} of {n} customers": "{k} daripada {n} pelanggan",
    "compared with {pct} if everyone is approved": "berbanding {pct} jika semua diluluskan",
    "of the {n} customers who did miss a payment": "daripada {n} pelanggan yang memang terlepas bayaran",
    "{money} compared with saying yes to everyone": "{money} berbanding meluluskan semua",

    # ---------------------------------------------------------------- score a customer
    "Check one customer · pass mark {cutoff} points": "Semak seorang pelanggan · markah lulus {cutoff} mata",
    "Fill in six months of a customer's history, or load a real one, and the app tells you whether they keep their credit, their chance of missing a payment, and the reasons.":
        "Isikan sejarah enam bulan seorang pelanggan, atau muatkan pelanggan sebenar, dan aplikasi akan memberitahu sama ada mereka kekal dapat kredit, peluang mereka terlepas bayaran, dan sebabnya.",
    'Load a real test customer {h}, or Aina and Ben from the <a href="{url}">guided example</a>:':
        'Muatkan pelanggan ujian sebenar {h}, atau Aina dan Ben daripada <a href="{url}">contoh berpandu</a>:',
    "Real test customer, score {score}": "Pelanggan ujian sebenar, skor {score}",
    "Customer {n}": "Pelanggan {n}",
    "Please fix {n} field below.": "Sila betulkan {n} medan di bawah.",
    "Please fix {n} fields below.": "Sila betulkan {n} medan di bawah.",
    "Credit limit ({sym}) {h}": "Had kredit ({sym}) {h}",
    "Last six months": "Enam bulan terakhir",
    "Month": "Bulan",
    "Paid on time? {h}": "Bayar tepat masa? {h}",
    "Bill ({sym}) {h}": "Bil ({sym}) {h}",
    "Paid back ({sym}) {h}": "Dibayar balik ({sym}) {h}",
    "Bill ({sym})": "Bil ({sym})",
    "Paid ({sym})": "Dibayar ({sym})",
    "Bill": "Bil",
    "Paid": "Dibayar",
    "Score this customer": "Skor pelanggan ini",
    "A negative bill means the customer has a credit balance. Nothing you enter is stored.":
        "Bil negatif bermaksud pelanggan mempunyai baki kredit. Tiada apa yang anda masukkan disimpan.",
    "Amounts in {code} are converted to NT$ at {rate} per NT$1 before scoring, because the scorecard was built in NT$.":
        "Jumlah dalam {code} ditukar kepada NT$ pada {rate} bagi setiap NT$1 sebelum diskor, kerana kad skor dibina dalam NT$.",
    "Chance of missing next month's payment {h1}: {pct} (pass mark {cutoff} {h2})":
        "Peluang terlepas bayaran bulan depan {h1}: {pct} (markah lulus {cutoff} {h2})",
    "Habits that cost the most points {h}": "Tabiat yang paling banyak mengurangkan mata {h}",
    "What really happened to this customer: missed the next payment.": "Apa yang sebenarnya berlaku kepada pelanggan ini: terlepas bayaran seterusnya.",
    "What really happened to this customer: paid on time.": "Apa yang sebenarnya berlaku kepada pelanggan ini: membayar tepat pada masanya.",
    "Points for each habit": "Mata untuk setiap tabiat",
    "This customer": "Pelanggan ini",
    "Fix the highlighted fields to see the score.": "Betulkan medan yang ditandakan untuk melihat skor.",
    # months, repayment status and field names
    "month 1 (latest)": "bulan 1 (terkini)",
    "month 2": "bulan 2",
    "month 3": "bulan 3",
    "month 4": "bulan 4",
    "month 5": "bulan 5",
    "month 6 (oldest)": "bulan 6 (paling lama)",
    "No spending": "Tiada perbelanjaan",
    "Paid in full": "Bayar penuh",
    "Paid the minimum": "Bayar minimum",
    "Credit limit": "Had kredit",
    "Repayment status": "Status bayaran balik",
    "Bill amount": "Jumlah bil",
    "Amount paid": "Jumlah dibayar",

    # ---------------------------------------------------------------- habits (the model's features) and their levels
    "Repayment status last month": "Status bayaran balik bulan lepas",
    "Worst payment delay in 6 months": "Kelewatan bayaran paling teruk dalam 6 bulan",
    "Average share of bills paid": "Purata peratus bil yang dibayar",
    "Amount paid last month": "Jumlah dibayar bulan lepas",
    "Average utilisation over 6 months": "Purata penggunaan had dalam 6 bulan",
    "Balance growth over 6 months (share of limit)": "Pertambahan baki dalam 6 bulan (peratus had)",
    "Average monthly payment as share of limit": "Purata bayaran bulanan sebagai peratus had",
    "up to date": "tiada tunggakan",
    "2+ months late": "lewat 2+ bulan",
    "no late payment": "tiada bayaran lewat",
    "2 or more months": "2 bulan atau lebih",
    "none": "tiada",

    # ---------------------------------------------------------------- score checker
    "Score checker · scores run from {lo} to {hi}": "Semak skor · skor dari {lo} hingga {hi}",
    "What does a score mean?": "Apa maksud sesuatu skor?",
    "Type any score {h1} to see the chance that the customer won't pay back next month, and whether it passes the pass mark of {cutoff} {h2}.":
        "Taip sebarang skor {h1} untuk melihat peluang pelanggan tidak membayar balik bulan depan, dan sama ada ia melepasi markah lulus {cutoff} {h2}.",
    "Type a score, e.g. 538": "Taip skor, cth. 538",
    "Check": "Semak",
    "{pct} chance of not paying back next month": "{pct} peluang tidak membayar balik bulan depan",
    "{n} points above the cutoff of {cutoff}, so the customer keeps their credit.": "{n} mata melebihi markah lulus {cutoff}, jadi pelanggan kekal dapat kredit.",
    "1 point above the cutoff of {cutoff}, so the customer keeps their credit.": "1 mata melebihi markah lulus {cutoff}, jadi pelanggan kekal dapat kredit.",
    "Exactly on the cutoff of {cutoff}, so it just passes.": "Tepat pada markah lulus {cutoff}, jadi ia cukup-cukup lulus.",
    "1 point below the cutoff of {cutoff}, so the credit is paused.": "1 mata di bawah markah lulus {cutoff}, jadi kredit digantung.",
    "{n} points below the cutoff of {cutoff}, so the credit is paused.": "{n} mata di bawah markah lulus {cutoff}, jadi kredit digantung.",
    "Type a score on the left to see what it means.": "Taip skor di sebelah kiri untuk melihat maksudnya.",
    "Every 20 points halves the risk": "Setiap tambahan 20 mata, risiko berkurang separuh",
    "The scorecard is scaled so that each extra 20 points doubles the odds of paying back. These are scores 20 points apart, with the chance of not paying back at each one.":
        "Kad skor diskalakan supaya setiap 20 mata tambahan menggandakan peluang membayar balik. Ini ialah skor yang berbeza 20 mata, dengan peluang tidak membayar balik bagi setiap satu.",
    "Score {score}": "Skor {score}",
    "lowest possible score": "skor paling rendah",
    "highest possible score": "skor paling tinggi",
    "the cutoff": "markah lulus",
    "{n} points from the cutoff": "{n} mata dari markah lulus",
    "Why the pass mark is {cutoff}": "Kenapa markah lulus ialah {cutoff}",
    "The cutoff comes from money, not from the model: it is the score where a customer stops being worth the risk.":
        "Markah lulus datang daripada kiraan wang, bukan daripada model: ia ialah skor di mana pelanggan tidak lagi berbaloi dengan risikonya.",
    "A customer who pays back": "Pelanggan yang membayar balik",
    "of their balance earned": "daripada baki menjadi untung",
    "A customer who doesn't": "Pelanggan yang tidak membayar",
    "of their balance lost": "daripada baki hilang",
    "So one bad customer cancels out": "Jadi seorang pelanggan yang gagal bayar menghapuskan untung",
    "good customers": "pelanggan yang baik",
    "Break-even": "Pulang modal",
    "chance of default, which is a score of {cutoff}": "peluang gagal bayar, iaitu skor {cutoff}",
    'Want to see where a score comes from? <a href="{score}">Score a customer</a> shows the points for every habit; the <a href="{strategy}">Strategy</a> page lets you change the interest, tax and costs and watch the cutoff move.':
        'Mahu tahu dari mana datangnya skor? <a href="{score}">Skor pelanggan</a> menunjukkan mata untuk setiap tabiat; halaman <a href="{strategy}">Strategi</a> membolehkan anda menukar faedah, cukai dan kos serta melihat markah lulus berubah.',
    "Type a whole number, like 538.": "Taip nombor bulat, seperti 538.",
    "Scores on this scorecard run from {lo} to {hi}.": "Skor pada kad skor ini adalah dari {lo} hingga {hi}.",

    # ---------------------------------------------------------------- batch
    "Up to {rows} customers and {mb} MB per file · processed in memory, never stored":
        "Sehingga {rows} pelanggan dan {mb} MB setiap fail · diproses dalam memori, tidak pernah disimpan",
    "Check thousands of customers at once": "Semak ribuan pelanggan sekali gus",
    "Upload a spreadsheet of customers (Excel or CSV) and get a decision and the reasons for every one, ready to download. If the file also says who really missed a payment, you'll see how well the decisions would have worked.":
        "Muat naik hamparan pelanggan (Excel atau CSV) dan dapatkan keputusan serta sebab untuk setiap seorang, sedia untuk dimuat turun. Jika fail juga menyatakan siapa yang benar-benar terlepas bayaran, anda akan lihat sejauh mana keputusan itu tepat.",
    "Spreadsheet (Excel .xlsx or CSV)": "Hamparan (Excel .xlsx atau CSV)",
    "Not sure what to upload? Use a sample file: 200 real customers. In Excel, only the first sheet is read. Columns: LIMIT_BAL, PAY_1 to PAY_6 (PAY_0 also works), BILL_AMT1 to BILL_AMT6, PAY_AMT1 to PAY_AMT6. Optional: ID, default.":
        "Tidak pasti apa yang perlu dimuat naik? Gunakan fail contoh: 200 pelanggan sebenar. Dalam Excel, hanya helaian pertama dibaca. Lajur: LIMIT_BAL, PAY_1 hingga PAY_6 (PAY_0 juga boleh), BILL_AMT1 hingga BILL_AMT6, PAY_AMT1 hingga PAY_AMT6. Pilihan: ID, default.",
    "Amounts in the file are in": "Jumlah dalam fail adalah dalam",
    "The sample file is in NT$. Other currencies are converted to NT$ before scoring.":
        "Fail contoh dalam NT$. Mata wang lain ditukar kepada NT$ sebelum diskor.",
    "Check this file": "Semak fail ini",
    "Sample file:": "Fail contoh:",
    "Results for {name}": "Keputusan untuk {name}",
    "Amounts read as {name} and converted at {rate} per NT$1; reasons are worded in {code}.":
        "Jumlah dibaca sebagai {name} dan ditukar pada {rate} bagi setiap NT$1; sebab ditulis dalam {code}.",
    "Customers scored": "Pelanggan diskor",
    "{n} row skipped": "{n} baris dilangkau",
    "{n} rows skipped": "{n} baris dilangkau",
    "Keep their credit (pass mark {cutoff}) {h}": "Kekal dapat kredit (markah lulus {cutoff}) {h}",
    "Average score {h}": "Purata skor {h}",
    "Average chance of missing a payment {h}": "Purata peluang terlepas bayaran {h}",
    "predicted, next month": "ramalan, bulan depan",
    "How these decisions would have played out": "Apa hasilnya jika keputusan ini digunakan",
    "Your file says who really missed a payment: {pct} of these customers did.":
        "Fail anda menyatakan siapa yang benar-benar terlepas bayaran: {pct} daripada pelanggan ini terlepas.",
    "Of the people the app approved, only {pct} missed a payment": "Daripada orang yang diluluskan oleh aplikasi, hanya {pct} terlepas bayaran",
    ", compared with {pct} of the people it turned down": ", berbanding {pct} daripada orang yang ditolaknya",
    "In total it caught {pct} of the people who went on to miss a payment.":
        "Secara keseluruhan ia mengesan {pct} daripada orang yang kemudiannya terlepas bayaran.",
    "Most common reason for saying no {h}": "Sebab paling biasa untuk menolak {h}",
    "First {k} of {n} rows": "{k} baris pertama daripada {n}",
    "Download all results (Excel)": "Muat turun semua keputusan (Excel)",
    "Chance of default": "Peluang gagal bayar",
    "Decision": "Keputusan",
    "Main reasons": "Sebab utama",
    "Skipped rows": "Baris yang dilangkau",
    "and {n} more.": "dan {n} lagi.",
    "Choose a CSV or Excel file to upload.": "Pilih fail CSV atau Excel untuk dimuat naik.",
    "Only .csv and .xlsx files are accepted.": "Hanya fail .csv dan .xlsx diterima.",
    "Old .xls files can't be read: in Excel, choose File > Save As > Excel Workbook (.xlsx).":
        "Fail .xls lama tidak boleh dibaca: dalam Excel, pilih File > Save As > Excel Workbook (.xlsx).",
    "The file must be UTF-8 encoded text (save it from Excel as 'CSV UTF-8', or upload the .xlsx file itself).":
        "Fail mestilah teks berkod UTF-8 (simpan dari Excel sebagai 'CSV UTF-8', atau muat naik fail .xlsx itu sendiri).",
    "The file is empty.": "Fail ini kosong.",
    "The file could not be read as CSV.": "Fail ini tidak dapat dibaca sebagai CSV.",
    "No valid customer rows were found.": "Tiada baris pelanggan yang sah dijumpai.",
    "The file is not a valid Excel (.xlsx) file.": "Fail ini bukan fail Excel (.xlsx) yang sah.",
    "The Excel file is too large once unpacked.": "Fail Excel ini terlalu besar selepas dinyahmampat.",
    "The Excel file is missing a part it needs.": "Fail Excel ini tidak lengkap.",
    "The Excel file could not be read.": "Fail Excel ini tidak dapat dibaca.",
    "The Excel file has no sheets.": "Fail Excel ini tiada helaian.",

    # ---------------------------------------------------------------- model page
    "{n} money habits · learned from 14,400 customers · tested on 4,800 it never saw {h}":
        "{n} tabiat kewangan · dipelajari daripada 14,400 pelanggan · diuji pada 4,800 yang tidak pernah dilihatnya {h}",
    "How the scorecard works": "Cara kad skor berfungsi",
    "Each money habit is split into a few levels, and each level is worth a fixed number of points. A customer's score is simply the total, so anyone can check a decision by hand and explain it in plain words.":
        "Setiap tabiat kewangan dibahagikan kepada beberapa tahap, dan setiap tahap bernilai bilangan mata yang tetap. Skor pelanggan hanyalah jumlahnya, jadi sesiapa pun boleh menyemak keputusan secara manual dan menerangkannya dalam bahasa mudah.",
    "How well it tells good from risky customers: Gini {h} on the test customers (AI model: {gb})":
        "Sejauh mana ia membezakan pelanggan baik daripada yang berisiko: Gini {h} pada pelanggan ujian (model AI: {gb})",
    "Stability check {h}: new customers score like the ones it learned from (below 0.10 is stable)":
        "Semakan kestabilan {h}: pelanggan baharu mendapat skor seperti pelanggan yang dipelajarinya (di bawah 0.10 bermakna stabil)",
    "The pass mark {h}, worked out from profit; trying every pass mark on separate data also landed on {best}":
        "Markah lulus {h}, dikira daripada untung; mencuba setiap markah lulus pada data berasingan juga memberi {best}",
    "Four ways of deciding, compared on the test customers": "Empat cara membuat keputusan, dibandingkan pada pelanggan ujian",
    "Profit assumes the lender earns {margin} of what a good customer owes and loses {lgd} of what a customer who doesn't pay owes. So a customer is worth approving when their chance of missing a payment is below {be}.":
        "Untung mengandaikan pemberi pinjaman memperoleh {margin} daripada hutang pelanggan yang baik dan kehilangan {lgd} daripada hutang pelanggan yang tidak membayar. Jadi pelanggan berbaloi diluluskan apabila peluang mereka terlepas bayaran di bawah {be}.",
    "Way of deciding": "Cara membuat keputusan",
    "Of those, miss a payment": "Daripada mereka, terlepas bayaran",
    "Miss a payment": "Terlepas bayaran",
    "Avoided": "Dielakkan",
    "At this pass mark the simple rule, the scorecard and the AI model earn about the same: the differences are small enough to be chance. The AI model pulls ahead when the company approves almost everyone: at 90% approved it earns about {money} more.":
        "Pada markah lulus ini, peraturan mudah, kad skor dan model AI memberi untung yang hampir sama: perbezaannya cukup kecil untuk berlaku secara kebetulan. Model AI mendahului apabila syarikat meluluskan hampir semua orang: pada 90% diluluskan ia memberi kira-kira {money} lebih.",
    "The points table": "Jadual mata",
    "Every {pdo} extra points roughly halves the risk. Within each habit, better behaviour always earns at least as many points, never fewer. When a customer is turned down, the reasons {h} are the habits where they lost the most points compared with the best level. The bars show how often customers at each level missed a payment.":
        "Setiap {pdo} mata tambahan lebih kurang mengurangkan risiko separuh. Dalam setiap tabiat, tingkah laku yang lebih baik sentiasa mendapat sekurang-kurangnya mata yang sama, tidak pernah kurang. Apabila pelanggan ditolak, sebabnya {h} ialah tabiat di mana mereka paling banyak kehilangan mata berbanding tahap terbaik. Bar menunjukkan kekerapan pelanggan pada setiap tahap terlepas bayaran.",
    "Level": "Tahap",
    "Default rate (training)": "Kadar gagal bayar (latihan)",

    # ---------------------------------------------------------------- API page
    "JSON over HTTPS · no key needed · nothing is stored": "JSON melalui HTTPS · tiada kunci diperlukan · tiada apa yang disimpan",
    "Score customers from code": "Skor pelanggan melalui kod",
    "For developers. The same engine behind this site is available as a small JSON API, so another system, like a lender's mobile app, can ask for a decision and its reasons in one call. Requests and responses are always in English.":
        "Untuk pembangun. Enjin yang sama di sebalik laman ini tersedia sebagai API JSON kecil, supaya sistem lain, seperti aplikasi mudah alih pemberi pinjaman, boleh meminta keputusan dan sebabnya dalam satu panggilan. Permintaan dan jawapan sentiasa dalam bahasa Inggeris.",
    'Send one customer’s credit limit and six months of history. Optionally add <code>"cutoff"</code> (a whole number from 300 to 800) to override the default of {cutoff}, and <code>"currency"</code> ({codes}; default <code>TWD</code>) to send amounts in that currency and get the reasons worded in it. Invalid fields come back with status 400 and a message for each field.':
        'Hantar had kredit dan sejarah enam bulan seorang pelanggan. Secara pilihan, tambah <code>"cutoff"</code> (nombor bulat dari 300 hingga 800) untuk menggantikan nilai lalai {cutoff}, dan <code>"currency"</code> ({codes}; lalai <code>TWD</code>) untuk menghantar jumlah dalam mata wang itu dan mendapat sebab yang ditulis dalamnya. Medan yang tidak sah dikembalikan dengan status 400 dan mesej untuk setiap medan.',
    "Request": "Permintaan",
    "Response": "Jawapan",
    "The full response also includes <code>attributes</code>: the value, bin and points for every attribute.":
        "Jawapan penuh juga mengandungi <code>attributes</code>: nilai, tahap dan mata bagi setiap atribut.",
    "Fields": "Medan",
    "Month 1 is the most recent month. Repayment status uses the codes from the source data: −2 no spending, −1 paid in full, 0 paid the minimum, 1 to 8 months late. <code>PAY_0</code> is accepted as another name for <code>PAY_1</code>.":
        "Bulan 1 ialah bulan terkini. Status bayaran balik menggunakan kod daripada data asal: −2 tiada perbelanjaan, −1 bayar penuh, 0 bayar minimum, 1 hingga 8 bulan lewat. <code>PAY_0</code> diterima sebagai nama lain untuk <code>PAY_1</code>.",
    "Field": "Medan",
    "Meaning": "Maksud",
    "Allowed values (amounts in NT$)": "Nilai yang dibenarkan (jumlah dalam NT$)",
    "Allowed": "Dibenarkan",
    "whole number, {lo} to {hi}": "nombor bulat, {lo} hingga {hi}",
    "number, {lo} to {hi}": "nombor, {lo} hingga {hi}",
    "Returns the model name, version, number of attributes and cutoff, for uptime checks.":
        "Memulangkan nama model, versi, bilangan atribut dan markah lulus, untuk semakan masa aktif.",
    "The exchange rates the app is using right now, as units of each currency per NT$1, with whether each is a live rate (refreshed from open.er-api.com every few hours) or the built-in fallback.":
        "Kadar pertukaran yang sedang digunakan oleh aplikasi, sebagai unit setiap mata wang bagi NT$1, berserta sama ada setiap satu ialah kadar semasa (dikemas kini dari open.er-api.com setiap beberapa jam) atau kadar sandaran terbina dalam.",

    # ---------------------------------------------------------------- errors
    "Error {status}": "Ralat {status}",
    "Back to the start": "Kembali ke halaman utama",
    "Page not found": "Halaman tidak dijumpai",
    "That page doesn't exist.": "Halaman itu tidak wujud.",
    "Method not allowed": "Kaedah tidak dibenarkan",
    "That address doesn't accept this kind of request.": "Alamat itu tidak menerima permintaan jenis ini.",
    "File too large": "Fail terlalu besar",
    "Uploads are limited to {mb} MB.": "Muat naik dihadkan kepada {mb} MB.",
    "Something went wrong": "Berlaku ralat",
    "The server hit an unexpected error. Please try again.": "Pelayan mengalami ralat yang tidak dijangka. Sila cuba lagi.",
}

# ---------------------------------------------------------------- professional wording (creditapp/pro.py)
# Terms: cutoff = markah potong, PD = kebarangkalian gagal bayar (PD), bad rate = kadar gagal bayar,
# approval rate = kadar kelulusan, reason codes = kod sebab, holdout = set holdout, attribute = atribut,
# performing account = akaun berprestasi, capture rate = kadar tangkapan, AIR = nisbah kesan buruk.
MS.update({
    "Wording": "Gaya bahasa",
    "Simple": "Mudah",
    "Professional": "Profesional",
    "Simple wording for everyone, or the terms a credit risk team uses.":
        "Bahasa mudah untuk semua, atau istilah yang digunakan pasukan risiko kredit.",

    # overview
    "Credit line management for a buy now, pay later book": "Pengurusan had kredit untuk portfolio beli sekarang, bayar kemudian",
    "A behavioural scorecard decides each month which existing accounts keep their credit line. It combines monotonic WOE binning, a gradient-boosting challenger and a cutoff set from unit economics, with reason codes on every decline and no protected attributes in the model.":
        "Kad skor tingkah laku menentukan setiap bulan akaun sedia ada yang kekal dengan had kredit. Ia menggabungkan pembahagian WOE monotonik, model pencabar gradient boosting dan markah potong daripada ekonomi unit, dengan kod sebab bagi setiap penolakan dan tiada atribut dilindungi dalam model.",
    "against a {money} loss under approve-all, on a {n}-account holdout {h}":
        "berbanding kerugian {money} jika semua diluluskan, pada set holdout {n} akaun {h}",
    "defaulters declined at the cutoff (capture rate)": "penggagal bayar ditolak pada markah potong (kadar tangkapan)",
    "carries adverse-action reason codes; age and gender are excluded from the model":
        "disertakan kod sebab penolakan; umur dan jantina dikecualikan daripada model",
    "The business problem": "Masalah perniagaan",
    "Profit under three policies on the {n}-account holdout ({symbol}M = millions). Approve-all is loss-making because credit losses on defaulters outweigh the margin on performing accounts.":
        "Keuntungan bagi tiga polisi pada set holdout {n} akaun ({symbol}M = juta). Meluluskan semua mendatangkan kerugian kerana kerugian kredit daripada penggagal bayar melebihi margin akaun berprestasi.",
    "Approve all": "Luluskan semua",
    "Profit assumes a {apr} interest rate, {tax} tax on interest and fees and a {cost} cost of lending: the same starting settings as the Strategy page, where you can change them.":
        "Untung dikira dengan kadar faedah {apr}, cukai {tax} atas faedah dan yuran, dan kos pinjaman {cost}: tetapan permulaan yang sama seperti halaman Strategi, di mana anda boleh mengubahnya.",
    "Profit at the Strategy page's starting assumptions: APR {apr}, tax on interest and fee income {tax}, cost of funds and servicing {cost}.":
        "Keuntungan pada andaian permulaan halaman Strategi: APR {apr}, cukai atas pendapatan faedah dan fi {tax}, kos dana dan perkhidmatan {cost}.",
    "Decline all": "Tolak semua",
    "Scorecard at break-even": "Kad skor pada titik pulang modal",
    "credit losses exceed the margin earned on performing accounts": "kerugian kredit melebihi margin daripada akaun berprestasi",
    "no losses, no revenue, and attrition of good accounts": "tiada kerugian, tiada hasil, dan akaun baik beralih ke tempat lain",
    "{k}% approval rate at the break-even cutoff": "kadar kelulusan {k}% pada markah potong pulang modal",
    "Methodology": "Metodologi",
    "Development data": "Data pembangunan",
    "24,000 credit card accounts with six months of repayment status, bills and payments. The target is default on the following month's payment; the data is split 60/20/20 into development, validation and holdout.":
        "24,000 akaun kad kredit dengan enam bulan status bayaran balik, bil dan bayaran. Sasarannya ialah gagal bayar pada bulan berikutnya; data dibahagi 60/20/20 kepada pembangunan, validasi dan holdout.",
    "WOE scorecard": "Kad skor WOE",
    "Monotonic WOE binning, IV-based attribute selection and a logistic regression on WOE values, scaled to points. The score {h} is the sum of attribute points.":
        "Pembahagian WOE monotonik, pemilihan atribut berdasarkan IV dan regresi logistik pada nilai WOE, diskalakan kepada mata. Skor {h} ialah jumlah mata atribut.",
    "Profit-based cutoff": "Markah potong berasaskan keuntungan",
    "Break-even PD = margin / (margin + LGD). One default costs about the margin of {k} performing accounts, which gives a cutoff of {cutoff} {h}.":
        "PD pulang modal = margin / (margin + LGD). Satu gagal bayar menelan kira-kira margin {k} akaun berprestasi, jadi markah potong ialah {cutoff} {h}.",
    "Reason codes and fairness": "Kod sebab dan keadilan",
    "Every decline carries its top reason codes {h}, and adverse impact ratios are monitored by age and gender.":
        "Setiap penolakan disertakan kod sebab utama {h}, dan nisbah kesan buruk dipantau mengikut umur dan jantina.",
    "Cutoff strategy": "Strategi markah potong",
    "Trade off approval rate, bad rate and profit by moving the cutoff": "Imbangkan kadar kelulusan, kadar gagal bayar dan keuntungan dengan mengubah markah potong",
    "Score one account: PD, decision and reason codes": "Skor satu akaun: PD, keputusan dan kod sebab",
    "Score to PD": "Skor kepada PD",
    "Map any score to its PD and the accept or decline decision": "Tukar mana-mana skor kepada PD dan keputusan lulus atau tolak",
    "Score a portfolio file and back-test it against outcomes": "Skor fail portfolio dan uji balik dengan hasil sebenar",
    "Bins, points and default rates for every attribute": "Bin, mata dan kadar gagal bayar bagi setiap atribut",

    # strategy dashboard
    "Strategy simulator · {n}-account holdout {h}": "Simulator strategi · set holdout {n} akaun {h}",
    "Cutoff strategy and profitability": "Strategi markah potong dan keuntungan",
    'Approve-all is loss-making. A "decline if currently delinquent" rule recovers most of the profit; the scorecard adds a small, statistically insignificant uplift with full explainability. The gradient-boosting challenger only pays off at high approval rates.':
        'Meluluskan semua mendatangkan kerugian. Peraturan "tolak jika sedang tunggak" memulihkan kebanyakan keuntungan; kad skor menambah sedikit keuntungan yang tidak signifikan secara statistik, dengan keputusan yang boleh diterangkan sepenuhnya. Pencabar gradient boosting hanya berbaloi pada kadar kelulusan yang tinggi.',
    "Approve-all profit, against the scorecard at your cutoff": "Keuntungan jika semua diluluskan, berbanding kad skor pada markah potong anda",
    "These figures follow the cutoff and assumptions below.": "Angka ini berubah mengikut markah potong dan andaian di bawah.",
    "Scorecard uplift over the delinquency rule {h}, at your cutoff": "Tambahan keuntungan kad skor berbanding peraturan tunggakan {h}, pada markah potong anda",
    "Gradient-boosting uplift {h} at a 90% approval rate": "Tambahan keuntungan gradient boosting {h} pada kadar kelulusan 90%",
    "Cutoff simulator": "Simulator markah potong",
    "Accounts scoring {h} at or above the cutoff are approved. Performing accounts earn the net margin on their balance; defaulted accounts lose LGD times their balance. Adjust the economics, or solve for the profit-maximising cutoff.":
        "Akaun dengan skor {h} pada atau melebihi markah potong diluluskan. Akaun berprestasi memperoleh margin bersih atas baki; akaun gagal bayar kehilangan LGD darab baki. Ubah andaian ekonomi, atau cari markah potong yang memaksimumkan keuntungan.",
    "Score cutoff {h}": "Markah potong skor {h}",
    "APR {h}": "APR {h}",
    "Annual rate on the outstanding balance": "Kadar tahunan atas baki tertunggak",
    "Tax on interest and fee income {h}": "Cukai atas pendapatan faedah dan fi {h}",
    "Cost of funds and servicing {h}": "Kos dana dan perkhidmatan {h}",
    "Loss given default (LGD) {h}": "Kerugian jika gagal bayar (LGD) {h}",
    "Share of the defaulted balance not recovered": "Bahagian baki gagal bayar yang tidak dapat dipulihkan",
    "Solve for break-even cutoff": "Cari markah potong pulang modal",
    "Approval rate": "Kadar kelulusan",
    "Bad rate among approved {h}": "Kadar gagal bayar dalam kalangan yang diluluskan {h}",
    "Capture rate (defaulters declined)": "Kadar tangkapan (penggagal bayar ditolak)",
    "Holdout profit": "Keuntungan set holdout",
    "Profit by approval rate": "Keuntungan mengikut kadar kelulusan",
    "Profit for the scorecard and the gradient-boosting challenger as the approval rate rises. Profit peaks where the marginal account's PD reaches break-even, then falls once marginal expected losses exceed margin. Below zero the book is loss-making.":
        "Keuntungan kad skor dan pencabar gradient boosting apabila kadar kelulusan meningkat. Keuntungan memuncak apabila PD akaun marginal mencapai titik pulang modal, kemudian jatuh apabila jangkaan kerugian marginal melebihi margin. Di bawah sifar, portfolio rugi.",
    "Bad rate by score band": "Kadar gagal bayar mengikut jalur skor",
    "Observed default rate per score band on the holdout. Bands below the cutoff are declined (grey); bands at or above it are approved (orange). The rank ordering should be monotonic.":
        "Kadar gagal bayar sebenar bagi setiap jalur skor pada set holdout. Jalur di bawah markah potong ditolak (kelabu); jalur pada atau melebihinya diluluskan (oren). Susunan risiko sepatutnya monotonik.",
    "Gradient boosting": "Gradient boosting",
    "Your cutoff": "Markah potong anda",
    "Fairness and adverse impact": "Keadilan dan kesan buruk",
    "Gender, age, education and marital status are excluded from the model and used only for monitoring. Bars show each group's approval rate at the cutoff above, with the bad rate among approved accounts and the adverse impact ratio against the best-treated group {h}.":
        "Jantina, umur, pendidikan dan status perkahwinan dikecualikan daripada model dan hanya digunakan untuk pemantauan. Bar menunjukkan kadar kelulusan setiap kumpulan pada markah potong di atas, bersama kadar gagal bayar akaun yang diluluskan dan nisbah kesan buruk berbanding kumpulan paling baik dilayan {h}.",
    "At a cutoff of {cutoff}, every group's adverse impact ratio is at least 0.90, well above the four-fifths (0.80) threshold. Under-30s have the lowest approval rate, driven by lower credit limits (typically {young} against {mid} for ages 30 to 44) and higher delinquency, both legitimate model inputs. Bad rates among approved accounts are similar across groups.":
        "Pada markah potong {cutoff}, nisbah kesan buruk setiap kumpulan sekurang-kurangnya 0.90, jauh melebihi ambang empat perlima (0.80). Golongan bawah 30 tahun mempunyai kadar kelulusan terendah kerana had kredit lebih rendah (biasanya {young} berbanding {mid} bagi umur 30 hingga 44) dan tunggakan lebih tinggi, kedua-duanya input model yang sah. Kadar gagal bayar akaun yang diluluskan adalah serupa merentas kumpulan.",

    # dashboard.js
    "Max profit": "Untung maksimum",
    "Approval rate {pct}": "Kadar kelulusan {pct}",
    "Gradient boosting: {money}": "Gradient boosting: {money}",
    "Cutoff {cutoff}": "Markah potong {cutoff}",
    "Bad rate (%)": "Kadar gagal bayar (%)",
    "Bad rate {k}%": "Kadar gagal bayar {k}%",
    "declined at this cutoff": "ditolak pada markah potong ini",
    "approved at this cutoff": "diluluskan pada markah potong ini",
    "Rule: decline if currently delinquent": "Peraturan: tolak jika sedang tunggak",
    "Scorecard, cutoff {cutoff}": "Kad skor, markah potong {cutoff}",
    "Gradient boosting, same approval rate": "Gradient boosting, kadar kelulusan yang sama",
    "{rate} approval rate · {bad} bad rate": "kadar kelulusan {rate} · kadar gagal bayar {bad}",
    "Profit by policy at these settings": "Keuntungan mengikut polisi pada tetapan ini",
    "Bad rate {badA} among approved ({base} for the whole group) · AIR {ratio} · {n} accounts":
        "Kadar gagal bayar {badA} dalam kalangan yang diluluskan ({base} bagi seluruh kumpulan) · AIR {ratio} · {n} akaun",
    "Net margin on performing balances: {pct} (APR after tax, less cost of funds and servicing)":
        "Margin bersih atas baki akaun berprestasi: {pct} (APR selepas cukai, tolak kos dana dan perkhidmatan)",
    "Break-even cutoff at these settings: {cut} (approve if PD is below {pct})":
        "Markah potong pulang modal pada tetapan ini: {cut} (luluskan jika PD di bawah {pct})",
    "Net margin is negative at these settings, so no account is profitable to approve.":
        "Margin bersih negatif pada tetapan ini, jadi tiada akaun yang menguntungkan untuk diluluskan.",
    "against {pct} under approve-all": "berbanding {pct} jika semua diluluskan",
    "of the {n} defaulters": "daripada {n} penggagal bayar",
    "{money} against approve-all": "{money} berbanding meluluskan semua",
    "Gradient-boosting challenger": "Pencabar gradient boosting",

    # score checker
    "Score to PD lookup": "Semakan skor kepada PD",
    "Enter a score {h1} to get its probability of default (PD) and the decision at the cutoff of {cutoff} {h2}.":
        "Masukkan skor {h1} untuk mendapatkan kebarangkalian gagal bayar (PD) dan keputusan pada markah potong {cutoff} {h2}.",
    "PD {pct} (default next month)": "PD {pct} (gagal bayar bulan depan)",
    "{n} points above the cutoff of {cutoff}: approve.": "{n} mata melebihi markah potong {cutoff}: lulus.",
    "1 point above the cutoff of {cutoff}: approve.": "1 mata melebihi markah potong {cutoff}: lulus.",
    "On the cutoff of {cutoff}: approve.": "Tepat pada markah potong {cutoff}: lulus.",
    "1 point below the cutoff of {cutoff}: decline.": "1 mata di bawah markah potong {cutoff}: tolak.",
    "{n} points below the cutoff of {cutoff}: decline.": "{n} mata di bawah markah potong {cutoff}: tolak.",
    "Enter a score to see its PD and decision.": "Masukkan skor untuk melihat PD dan keputusannya.",
    "Odds double every 20 points": "Peluang berganda setiap 20 mata",
    "Scaling: score = offset + factor × ln(good:bad odds), with 20 points to double the odds (PDO). PD at scores 20 points apart:":
        "Penskalaan: skor = ofset + faktor × ln(peluang baik:buruk), dengan 20 mata untuk menggandakan peluang (PDO). PD pada skor yang berjarak 20 mata:",
    "Break-even cutoff: {cutoff}": "Markah potong pulang modal: {cutoff}",
    "The cutoff is set from unit economics, not from model accuracy: approve while expected margin exceeds expected loss.":
        "Markah potong ditetapkan daripada ekonomi unit, bukan ketepatan model: luluskan selagi jangkaan margin melebihi jangkaan kerugian.",
    "Performing account": "Akaun berprestasi",
    "net margin on the balance": "margin bersih atas baki",
    "Defaulted account": "Akaun gagal bayar",
    "LGD on the balance": "LGD atas baki",
    "One default offsets": "Satu gagal bayar menghapuskan",
    "performing accounts": "akaun berprestasi",
    "break-even PD = margin / (margin + LGD), a score of {cutoff}": "PD pulang modal = margin / (margin + LGD), iaitu skor {cutoff}",

    # score a customer
    "Enter a credit limit and six months of repayment status, bills and payments, or load a holdout account, to get the score, PD, decision and reason codes.":
        "Masukkan had kredit dan enam bulan status bayaran balik, bil dan bayaran, atau muatkan akaun holdout, untuk mendapatkan skor, PD, keputusan dan kod sebab.",
    "✓ Approve": "✓ Lulus",
    "✕ Decline": "✕ Tolak",
    "PD {h1}: {pct} (cutoff {cutoff} {h2})": "PD {h1}: {pct} (markah potong {cutoff} {h2})",
    "Reason codes {h}": "Kod sebab {h}",
    "Attribute points": "Mata atribut",
    "Attribute": "Atribut",
    "Value": "Nilai",
    "Repayment status {h}": "Status bayaran balik {h}",

    # model
    "{n} attributes · developed on 14,400 accounts · validated on a 4,800-account holdout {h}":
        "{n} atribut · dibangunkan pada 14,400 akaun · divalidasi pada set holdout 4,800 akaun {h}",
    "Scorecard specification": "Spesifikasi kad skor",
    "Each attribute is binned with monotonic WOE, and each bin carries fixed points from a logistic regression on the WOE values. The score is the sum of points, so every decision can be reproduced and explained.":
        "Setiap atribut dibahagi dengan WOE monotonik, dan setiap bin membawa mata tetap daripada regresi logistik pada nilai WOE. Skor ialah jumlah mata, jadi setiap keputusan boleh dihasilkan semula dan diterangkan.",
    "Gini {h} on the holdout (gradient boosting: {gb})": "Gini {h} pada set holdout (gradient boosting: {gb})",
    "PSI {h}, development against holdout (below 0.10 is stable)": "PSI {h}, pembangunan berbanding holdout (di bawah 0.10 stabil)",
    "Break-even cutoff {h}; a cutoff sweep on the validation set also selected {best}":
        "Markah potong pulang modal {h}; imbasan markah potong pada set validasi juga memilih {best}",
    "Policy comparison on the holdout": "Perbandingan polisi pada set holdout",
    "Assumes a net margin of {margin} on performing balances and an LGD of {lgd}, which gives a break-even PD of {be}.":
        "Mengandaikan margin bersih {margin} atas baki akaun berprestasi dan LGD {lgd}, yang memberikan PD pulang modal {be}.",
    "Policy": "Polisi",
    "Bad rate": "Kadar gagal bayar",
    "Capture rate": "Kadar tangkapan",
    "At this cutoff the rule, the scorecard and gradient boosting are within noise of each other. Gradient boosting pulls ahead at high approval rates: at 90% approval it earns about {money} more.":
        "Pada markah potong ini, peraturan, kad skor dan gradient boosting berbeza dalam julat hingar sahaja. Gradient boosting mendahului pada kadar kelulusan tinggi: pada kelulusan 90% ia memperoleh kira-kira {money} lebih.",
    "Points table": "Jadual mata",
    "PDO is {pdo}. Points are monotonic in risk within each attribute. Reason codes {h} are the attributes with the largest points shortfall against their best bin. Bars show the development default rate per bin.":
        "PDO ialah {pdo}. Mata adalah monotonik terhadap risiko dalam setiap atribut. Kod sebab {h} ialah atribut dengan kekurangan mata terbesar berbanding bin terbaiknya. Bar menunjukkan kadar gagal bayar data pembangunan bagi setiap bin.",
    "Bin": "Bin",

    # batch
    "Approval rate (cutoff {cutoff}) {h}": "Kadar kelulusan (markah potong {cutoff}) {h}",
    "Average PD {h}": "Purata PD {h}",
    "Back-test against observed outcomes": "Uji balik dengan hasil sebenar",
    "Top decline reason codes {h}": "Kod sebab penolakan utama {h}",
    "PD": "PD",
    "Reason codes": "Kod sebab",

    # (i) hints
    "Sum of attribute points on a log-odds scale, from {min} to {max}. Higher means lower PD.":
        "Jumlah mata atribut pada skala log-peluang, dari {min} hingga {max}. Lebih tinggi bermakna PD lebih rendah.",
    "Score cutoff ({cutoff}): accounts at or above it are approved, below it declined.":
        "Markah potong skor ({cutoff}): akaun pada atau melebihinya diluluskan, di bawahnya ditolak.",
    "Target event: non-payment of the bill due next month.": "Peristiwa sasaran: tidak membayar bil yang perlu dibayar bulan depan.",
    "Probability of default (PD) next month, from the scorecard's calibrated log-odds.":
        "Kebarangkalian gagal bayar (PD) bulan depan, daripada log-peluang kad skor yang telah ditentukur.",
    "A 20% random holdout of 4,800 accounts, never used in development or cutoff selection.":
        "Set holdout rawak 20% sebanyak 4,800 akaun, tidak pernah digunakan dalam pembangunan atau pemilihan markah potong.",
    "The account's credit line (exposure ceiling).": "Had kredit akaun (siling dedahan).",
    "Monthly delinquency status: paid in full, revolving, or months past due.":
        "Status tunggakan bulanan: bayar penuh, pusingan baki, atau bilangan bulan tertunggak.",
    "Statement balance for the month.": "Baki penyata bagi bulan itu.",
    "Payment received in the month.": "Bayaran yang diterima dalam bulan itu.",
    "Annual percentage rate on the outstanding balance, including fees.": "Kadar peratusan tahunan atas baki tertunggak, termasuk fi.",
    "Tax on interest and fee income; it reduces the net margin.": "Cukai atas pendapatan faedah dan fi; ia mengurangkan margin bersih.",
    "Cost of funds plus servicing cost, as a share of the balance.": "Kos dana ditambah kos perkhidmatan, sebagai bahagian daripada baki.",
    "Loss given default (LGD): share of a defaulted balance not recovered.":
        "Kerugian jika gagal bayar (LGD): bahagian baki gagal bayar yang tidak dapat dipulihkan.",
    "The cutoff where expected margin equals expected loss: PD = margin / (margin + LGD).":
        "Markah potong di mana jangkaan margin sama dengan jangkaan kerugian: PD = margin / (margin + LGD).",
    "Logistic regression on WOE-binned attributes, scaled to points. Fully explainable and easy to govern.":
        "Regresi logistik pada atribut yang dibahagi WOE, diskalakan kepada mata. Boleh diterangkan sepenuhnya dan mudah ditadbir.",
    "HistGradientBoostingClassifier challenger on engineered and raw features, run in shadow mode.":
        "Pencabar HistGradientBoostingClassifier pada ciri terbina dan ciri mentah, dijalankan dalam mod bayangan.",
    "Benchmark policy: decline any account currently past due.": "Polisi penanda aras: tolak mana-mana akaun yang sedang tertunggak.",
    "Adverse-action reason codes: the attributes with the largest points shortfall against their best bin.":
        "Kod sebab penolakan: atribut dengan kekurangan mata terbesar berbanding bin terbaiknya.",
    "Gini = 2 × AUC − 1: rank-ordering power from 0 (random) to 1 (perfect).":
        "Gini = 2 × AUC − 1: keupayaan menyusun risiko dari 0 (rawak) hingga 1 (sempurna).",
    "Population Stability Index of the score distribution. Below 0.10 stable, above 0.25 rebuild.":
        "Indeks Kestabilan Populasi bagi taburan skor. Di bawah 0.10 stabil, melebihi 0.25 perlu bina semula.",
    "Adverse impact ratio: each group's approval rate over the best-treated group's. Below 0.80 fails the four-fifths rule.":
        "Nisbah kesan buruk: kadar kelulusan setiap kumpulan dibahagi kadar kumpulan paling baik dilayan. Di bawah 0.80 gagal peraturan empat perlima.",
})
