# AI Skill Library

Perpustakaan web untuk **111 skill AI agent** — karya **Nuvio Azka x Davians**.
Setiap skill punya repository privat sendiri (`skill-<slug>`) di akun
[NubiOmega-Lab](https://github.com/NubiOmega-Lab); repo ini adalah katalognya:
satu halaman web untuk mencari, memfilter berdasarkan kategori penggunaan,
dan membuka repository tiap skill.

## Fungsi

- **Cari** skill berdasarkan nama, deskripsi, atau sumber upstream.
- **Filter** berdasarkan kategori penggunaan, status lisensi, dan sumber.
- **Urutkan** berdasarkan nama, kategori, atau ukuran.
- Tiap kartu skill berisi deskripsi, kategori, lisensi, sumber upstream,
  tombol **Repository**, dan tombol **Salin perintah pasang**
  (`git clone https://github.com/NubiOmega-Lab/skill-<slug>.git`).

## Cara membuka

Buka `index.html` langsung di browser (klik dua kali file-nya). Data katalog
tertanam di dalam file, jadi berfungsi **offline** tanpa server dan tanpa
internet — tombol Repository saja yang butuh internet dan login GitHub.

Alternatif baca tanpa browser: [KATALOG.md](KATALOG.md) (terkelompok per
kategori) dan [manifest.csv](manifest.csv) (data tabular + ukuran + commit sumber).

## Struktur repo

```text
index.html                 # web library mandiri (data tertanam)
KATALOG.md                 # katalog Markdown per kategori penggunaan
manifest.csv               # manifest tabular 111 skill
data/skills.json           # data katalog terstruktur
tools/index.template.html  # template halaman (jangan edit index.html langsung)
tools/build_catalog.py     # generator katalog dari CSV audit + klasifikasi
```

## Memperbarui data

Satu perintah dari folder repo ini:

```bash
python3 tools/build_catalog.py
```

Generator membaca `audit-skill-pc.csv` dan, bila ada,
`klasifikasi-skill.csv` (klasifikasi kategori penggunaan final) dari folder
laporan skill-library, lalu membangun ulang `data/skills.json`, `KATALOG.md`,
`manifest.csv`, dan menyuntik data terbaru ke `index.html`. Path lain bisa
diberikan lewat `--audit PATH` dan `--klasifikasi PATH`. Bila klasifikasi
final belum ada, kategori sementara diturunkan dari sumber/grup skill dan
ditandai `category_source: "sementara"` di `data/skills.json`.

## Catatan

- Repo skill sementara **privat**. Web library ini disiapkan **Pages-ready**
  untuk server GitHub Pages: `index.html` di root, file `.nojekyll`, semua
  aset relatif dan data tertanam tanpa dependensi server.
- Mengaktifkan GitHub Pages: buka repo di GitHub → **Settings → Pages →
  Build and deployment → Deploy from a branch → Branch: `main`, folder
  `/ (root)` → Save**. URL hasilnya:
  https://nubiomega-lab.github.io/ai-skill-library/
- Catatan visibilitas: GitHub Pages dari repository privat membutuhkan
  paket berbayar (Pro/Team/Enterprise); di paket gratis repo library harus
  publik agar Pages bisa aktif. Katalog ini hanya memuat metadata skill
  (nama, deskripsi, kategori, lisensi, sumber) — isi skill tetap di repo
  privat masing-masing. Keputusan publik khusus katalog vs tetap privat
  ada di Nuvio.
- Skill yang berasal dari repository GitHub orang lain mencantumkan sumber
  upstream-nya di README repo masing-masing, lengkap dengan `ORIGIN.md` dan
  lisensi asalnya. Skill Kantor YT adalah karya Nuvio sendiri.
- Pola katalog (kotak cari + `KATALOG.md` + `manifest.csv`) terinspirasi
  katalog arsip perpustakaan pribadi Nuvio.

AI Skill Library — karya **Nuvio Azka x Davians**.
