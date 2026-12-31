# 🛡️ WebGIS Pertahanan Indonesia

[![tests](https://github.com/Avalon2222/indonesia-defense-gis/actions/workflows/tests.yml/badge.svg)](https://github.com/Avalon2222/indonesia-defense-gis/actions/workflows/tests.yml) [![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)](https://www.python.org/) [![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE) [![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://indonesia-defense-gis.streamlit.app)

> Peta interaktif **markas TNI**, **pulau terluar & perbatasan**, **ALKI**, dan **pangkalan militer asing di
> kawasan**, dilengkapi lingkaran jarak, analisis markas TNI terdekat, dan tab statistik anggaran pertahanan.
> Dibangun dengan Python, pandas, Folium (Leaflet), Plotly, dan Streamlit.

## 🇬🇧 In English

**Indonesia's defense geography, on one map.** A WebGIS of TNI bases, outermost islands and border posts, the three archipelagic sea lanes (ALKI), and foreign military bases across the region, with range rings and nearest-base analysis. How far is the Spratlys from Natuna? Which TNI base is closest to Darwin? The map answers in seconds.

- **Layer** five toggleable map layers with 250 to 1,500 km range rings.
- **Analyze** distance and bearing from every foreign base to the nearest Indonesian island and TNI base (haversine).
- **Read** the defense budget 2015–2026, % of GDP, and regional military spending (SIPRI).

**Built with:** Python, pandas, Folium (Leaflet), Plotly, Streamlit  
**Data:** Public sources only: Wikipedia, official sites, CSIS AMTI, SIPRI. Coordinates are approximate, not operational  
**Engineering:** Tested geo-calculation module, CI on GitHub Actions, and a learning mode that walks through the GIS concepts

**Sequel:** [Eye of Garuda](https://eye-of-garuda.vercel.app), the same data on a WebGL globe with live aircraft, satellites and ships ([code](https://github.com/Avalon2222/eye-of-garuda)).

*The rest of this README is in Indonesian.*

**🚀 Coba langsung di browser:** [indonesia-defense-gis.streamlit.app](https://indonesia-defense-gis.streamlit.app)

> 🦅 **Versi baru: [Eye of Garuda](https://eye-of-garuda.vercel.app).** Semua lapisan di proyek ini kini ada di konsol globe
> WebGL yang lebih sinematik, plus pesawat militer live, satelit, kapal AIS, ZEE vs sembilan garis putus, radius tempur,
> busur impor senjata, dan lini masa insiden. Kode di [Avalon2222/eye-of-garuda](https://github.com/Avalon2222/eye-of-garuda).
> Proyek ini tetap dipelihara sebagai versi Streamlit yang ringan dan ramah belajar.

![Peta utama](docs/screenshots/01_peta.png)

> ℹ️ **Disclaimer.** Seluruh titik dalam proyek ini berasal dari **sumber publik** (Wikipedia, situs resmi, media, laporan
> lembaga kajian seperti CSIS AMTI dan SIPRI). Koordinat merupakan perkiraan lokasi umum, bukan data operasional.
> Proyek ini bersifat edukatif dan merupakan portofolio pribadi, bukan dokumen resmi, serta tidak berafiliasi dengan instansi mana pun.

## Latar belakang

Proyek ini berangkat dari pertanyaan sederhana: jika seluruh markas TNI, pulau terluar, dan pangkalan militer negara
lain di sekitar Indonesia ditempatkan pada satu peta, pola apa yang terlihat? Seberapa jauh pos China di Kepulauan
Spratly dari Natuna? Markas TNI mana yang paling dekat dengan pangkalan AS di Darwin? Pertanyaan semacam ini jauh
lebih mudah dijawab lewat peta daripada lewat teks. Sekaligus, proyek ini menjadi latihan membangun **Sistem Informasi
Geografis berbasis web (WebGIS)** dengan Python: koordinat, lapisan peta, buffer radius, dan pencarian tetangga terdekat.

## 🚀 Mulai dari sini

**Seberapa dekat pangkalan militer asing dengan wilayah Indonesia?** Buka aplikasinya, lalu coba tiga langkah ini:

1. **🗺️ Map**: Lihat markas TNI dan pangkalan asing, lalu nyalakan Lingkaran jarak di sidebar.
2. **📏 Distance analysis**: Cek jarak lurus antara markas TNI, pangkalan asing, dan pulau terluar.
3. **📊 Stats**: Bandingkan anggaran pertahanan Indonesia dengan negara lain di kawasan.

Langkah yang sama juga tampil di aplikasi, di expander **🚀 Mulai dari sini** di atas deretan tab.

## Fitur

| Tab | Isi |
|---|---|
| 🗺️ Map | Peta Folium dengan 5 lapisan yang dapat diaktifkan/dinonaktifkan: markas TNI (warna per matra), pulau terluar & pos perbatasan, ALKI I/II/III, pangkalan asing (warna per negara), lingkaran jarak 250/500/1.000/1.500 km. Memilih satu pangkalan asing akan menarik garis ke markas TNI dan batas Indonesia terdekat |
| 📏 Distance analysis | Untuk setiap pangkalan asing: jarak ke pulau terluar terdekat, markas TNI terdekat, arah kompas, serta jumlah markas TNI dalam radius 500 / 1.000 km. Disajikan dalam grafik dan tabel yang dapat diurutkan |
| 📊 Stats | Anggaran Kemhan 2015–2026, persentase PDB, belanja militer kawasan (SIPRI 2024) dalam skala logaritmik, dan alutsista utama per matra |
| 📋 Data & Sources | Seluruh tabel beserta tautan sumber per baris, download CSV, dan catatan keterbatasan data |
| 🧭 How it works | Diagram alur data → rumus → peta, beserta konsep GIS yang digunakan |
| 🎓 Learning mode | Toggle di sidebar: setiap bagian menampilkan expander berisi rumus (haversine), potongan kode, dan penjelasan |

![Analisis jarak](docs/screenshots/02_jarak.png)
![Statistik kawasan](docs/screenshots/03b_kawasan.png)

## Cara menjalankan

```bash
git clone https://github.com/Avalon2222/indonesia-defense-gis.git
cd indonesia-defense-gis
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Buka `http://localhost:8501`. Jalankan pengujian dengan `python -m pytest tests/ -v` (11 tes).
Peta dasar diambil dari server tile Esri / OpenStreetMap sehingga memerlukan koneksi internet.

## Cara kerja (ringkas)

```mermaid
flowchart LR
    A[data/*.csv<br/>7 file, setiap baris memiliki sumber] --> B[src/muat_data.py<br/>baca + validasi koordinat]
    B --> C[src/geo.py<br/>haversine · titik terdekat · radius · arah]
    B --> D[src/peta.py<br/>Folium: lapisan, marker, lingkaran, garis]
    S[Sidebar: lapisan, filter, pilih pangkalan] --> E
    C --> E[app.py]
    D --> E
    E --> F[Peta interaktif]
    E --> G[Grafik Plotly & tabel]
```

Rumus inti berada di `src/geo.py` (murni Python, dilengkapi docstring dan contoh angka):

| Fungsi | Yang dihitung |
|---|---|
| `haversine_km(lat1, lon1, lat2, lon2)` | Jarak great-circle dua koordinat (bumi dianggap bola, R = 6.371 km) |
| `titik_terdekat(lat, lon, df)` | Baris DataFrame yang paling dekat beserta jaraknya (nearest neighbour) |
| `jumlah_dalam_radius(lat, lon, df, r)` | Jumlah titik dalam radius r km (buffer sederhana) |
| `arah_kompas(...)` | Bearing → 8 mata angin (U, TL, T, TG, S, BD, B, BL) |
| `tabel_jarak(asing, tni, pulau)` | Gabungan seluruh fungsi di atas untuk setiap pangkalan asing |

## Data

Tujuh file CSV di `data/`, seluruhnya dari sumber publik dengan kolom `sumber` dan `url_sumber` pada setiap baris:

| File | Isi | Baris |
|---|---|---|
| `markas_tni.csv` | Mabes TNI, 3 Kogabwilhan, 15 Kodam, Kostrad, 3 Koarmada, 14 Lantamal, Lanal Ranai, 27 Lanud | 65 |
| `pulau_terluar_perbatasan.csv` | 15 pulau terluar, 6 PLBN darat, 3 wilayah rawan (Natuna Utara, Ambalat, Selat Malaka) | 24 |
| `pangkalan_asing.csv` | Pangkalan militer asing di kawasan: Australia, AS (Guam, Diego Garcia, Darwin), China (Spratly, Paracel, Hainan, Ream), Singapura, Malaysia, Filipina/EDCA, Vietnam, India (Nicobar), PNG, Inggris (Brunei), Thailand | 37 |
| `alki.csv` | Titik-titik ilustrasi ALKI I, II, III | 18 |
| `anggaran_indonesia.csv` | Pagu APBN Kemhan 2015–2026 beserta persentase PDB | 12 |
| `anggaran_kawasan.csv` | Belanja militer 2024 (SIPRI) 10 negara kawasan | 10 |
| `alutsista.csv` | Alutsista utama per matra (perkiraan publik) | 13 |

Catatan keterbatasan data tersedia di [`data/SUMBER_DATA.md`](data/SUMBER_DATA.md): koordinat adalah perkiraan, ALKI
bersifat ilustratif, daftar markas mengikuti Wikipedia dan dapat tertinggal dari reorganisasi terbaru, serta angka
anggaran merupakan pembulatan dengan kolom `keyakinan`.

## Catatan analisis (pendapat pribadi)

Label pada peta sengaja dibuat netral, yaitu **"pangkalan asing di kawasan"**, bukan "ancaman". Sebagian besar justru
milik negara mitra (Singapura, Malaysia, Australia, India). Dari angka pada tab Analisis Jarak, beberapa hal yang
menarik untuk dicermati:

1. **Yang paling dekat secara geografis belum tentu yang paling perlu diwaspadai.** Pangkalan Singapura hanya 27–45 km
   dari Pulau Nipa, dan INS Baaz (India) 166 km dari Pulau Rondo, tetapi keduanya adalah mitra dekat Indonesia.
2. **Pos China di Spratly berjarak 530–860 km dari Natuna** dan tidak ada markas TNI dalam radius 500 km dari pos-pos
   tersebut; dalam radius 1.000 km hanya ada Natuna dan Kalimantan Utara. Ini sejalan dengan penguatan Natuna oleh TNI
   sejak 2016.
3. **Sisi selatan dan timur** relatif "kosong": Darwin dan Tindal (Australia, dengan rotasi Marinir AS dan rencana
   fasilitas B-52) berjarak 475–720 km dari Pulau Selaru, sementara Lombrum (Manus) dan Port Moresby (PNG, didukung
   AS/Australia) berjarak sekitar 700 km dari Papua. Pangkalan TNI terdekat di sisi ini adalah Lanud El Tari Kupang dan Merauke.
4. **Selat Malaka adalah titik temu**: pangkalan Malaysia, Singapura, India, dan Thailand (dengan akses AS) seluruhnya
   berada dalam 1.000 km dari pantai timur Sumatera. Pemindahan Koarmada I ke Tanjung Pinang menjadi masuk akal.

Jarak hanya satu faktor. Niat politik, jenis alutsista, jangkauan rudal/pesawat, dan aliansi jauh lebih menentukan.
Angka di sini dimaksudkan sebagai bahan diskusi, bukan kesimpulan.

## Struktur repositori

```
indonesia-defense-gis/
├── app.py                  # tampilan Streamlit (dibaca dari atas ke bawah)
├── src/
│   ├── muat_data.py        # baca & validasi CSV
│   ├── geo.py              # haversine, titik terdekat, radius, arah (murni Python, diuji)
│   └── peta.py             # membangun peta Folium per lapisan
├── data/                   # 7 CSV + SUMBER_DATA.md
├── tests/test_geo.py       # 11 tes pytest
├── docs/
│   ├── BELAJAR.md          # panduan belajar bertahap (GIS, Folium, haversine)
│   ├── LATIHAN.md          # latihan beserta kunci jawaban
│   └── screenshots/
└── requirements.txt
```

## Belajar dari proyek ini

Bagi yang baru mengenal GIS, mulailah dari [`docs/BELAJAR.md`](docs/BELAJAR.md) (koordinat, lapisan, haversine, cara
Folium bekerja di dalam Streamlit), lalu kerjakan [`docs/LATIHAN.md`](docs/LATIHAN.md). Aktifkan **Mode belajar** di
sidebar agar setiap bagian menampilkan kode di baliknya.

## Rencana pengembangan

- [ ] Menambahkan poligon ZEE Indonesia dan garis sembilan putus China (GeoJSON) agar tumpang tindih klaim terlihat.
- [ ] Menambahkan lapisan jangkauan alutsista (misalnya radius tempur pesawat dari setiap Lanud).
- [ ] Mengganti CSV dengan GeoJSON + GeoPandas untuk operasi spasial yang sesungguhnya (buffer, intersect).
- [ ] Versi Leaflet.js murni + API FastAPI agar dapat disematkan di situs web mana pun.
- [ ] Deploy ke Streamlit Community Cloud.

## 📒 Kamus data

Setiap kolom di berkas CSV dan JSON folder `data/` dirangkum otomatis: jenis (angka bulat, angka desimal, tanggal,
boolean, kategori, atau teks), jumlah baris terisi, nilai unik, nilai terkecil dan terbesar, serta beberapa contoh.
Bagian **📒 Kamus data** di tab penjelasan menampilkannya per berkas dan bisa diunduh sebagai Markdown; salinan
yang sudah dibuat tersimpan di [`docs/KAMUS_DATA.md`](docs/KAMUS_DATA.md). Jenisnya ditebak dari isinya, jadi
kolom berisi `ya/tidak` tercatat sebagai boolean dan kolom tanggal berformat ISO 8601 tercatat sebagai tanggal.

Setelah data berubah, perbarui kamusnya:

```bash
python -m src.kamus_data          # tulis ulang docs/KAMUS_DATA.md
python -m src.kamus_data --cek    # pastikan berkas dan kolomnya masih sama (keluar 1 kalau beda)
```

## 📐 Sebaran & pencilan

Di tab penjelasan ada ekspander **📐 Sebaran & pencilan**. Pilih satu berkas data dan satu kolom angka; ringkasannya
memakai minimum, kuartil 1, median, kuartil 3, dan maksimum, yang tidak mudah tergeser satu nilai ekstrem seperti
rata-rata. Baris yang nilainya di bawah `Q1 - k × IQR` atau di atas `Q3 + k × IQR` (aturan Tukey, `k` = 1,5 untuk
pencilan umum atau 3 untuk pencilan ekstrem) ditandai sebagai pencilan, diurutkan dari yang paling jauh dari median,
dan bisa diunduh sebagai CSV untuk dicek satu per satu. Histogramnya menandai median dan kedua pagar.

Dari terminal:

```bash
python -m src.sebaran                                   # berkas dan kolom contoh
python -m src.sebaran data/anggaran_kawasan.csv belanja_usd_miliar_2024   # kolom lain di berkas mana pun
python -m src.sebaran data/anggaran_kawasan.csv belanja_usd_miliar_2024 --pengali 3
```

Semua logikanya murni di `src/sebaran.py` dan diuji di `tests/test_sebaran.py`. Kuartil dihitung dengan interpolasi
linear seperti bawaan pandas, nilai yang tepat di pagar tidak dihitung sebagai pencilan, dan sel yang kosong atau bukan
angka tidak ikut dihitung tetapi jumlahnya selalu disebut di ringkasan. Pencilan bukan berarti salah: bisa salah ketik,
kejadian luar biasa, atau memang begitu datanya.

## 🧮 Tabel silang

Di tab penjelasan ada ekspander **🧮 Tabel silang**. Pilih satu berkas data lalu dua kolom kategori, satu untuk baris
dan satu untuk kolom; tiap sel berisi jumlah baris, total, atau rata-rata satu kolom angka untuk pasangan kategori itu.
Kolom tanggal ikut ditawarkan sebagai sumbu tahun. Paling banyak 6, 12, atau 25 kategori per sumbu yang dipertahankan;
sisanya dilipat menjadi satu baris atau kolom "lainnya" supaya jumlah di tepi tabel tetap utuh. Angkanya bisa dibaca
sebagai persen dari total, per baris, atau per kolom, digambar sebagai peta panas, dan diunduh sebagai CSV.

Dari terminal:

```bash
python -m src.tabel_silang                      # berkas contoh dengan pasangan kolom contoh
python -m src.tabel_silang data/pangkalan_asing.csv negara_operator jenis  # jumlah baris per pasangan kategori
python -m src.tabel_silang data/pangkalan_asing.csv negara_operator jenis --persen baris
```

Semua logikanya murni di `src/tabel_silang.py` dan diuji di `tests/test_tabel_silang.py`. Sumbu kategori memakai
aturan yang sama dengan 🏆 Klasemen, ditambah kolom angka bulat dengan sedikit nilai berbeda (tahun, kuartal). Sumbu
angka diurutkan menaik dan yang dilipat adalah nilai-nilai paling awal; sumbu lain diurutkan dari jumlah terbesar.
Baris yang salah satu kategorinya kosong tidak dihitung, tetapi jumlahnya selalu disebut di ringkasan.

## 🎛️ Saring tabel per kolom

Di tab penjelasan ada ekspander **🎛️ Saring tabel per kolom**. Pilih satu berkas data lalu kolom yang ingin disaring:
kolom angka disaring dengan penggeser rentang, kolom kategori dengan daftar nilai, dan kolom teks dengan potongan kata.
Semua syarat berlaku sekaligus, jumlah baris yang lolos selalu dilaporkan (juga kalau nol), dan hasilnya bisa diunduh
sebagai CSV lengkap walau layar hanya menampilkan 200 baris pertama.

Dari terminal, syarat ditulis sebagai teks pendek: `kolom=a..b` (rentang angka), `kolom=a|b` (salah satu nilai), dan
`kolom~kata` (mengandung potongan teks):

```bash
python -m src.penyaring                           # berkas contoh dengan syarat contoh
python -m src.penyaring data/pangkalan_asing.csv  # tanpa syarat: jenis dan isi tiap kolom
python -m src.penyaring data/pangkalan_asing.csv "status=aktif" "jenis=udara"
```

Semua logikanya murni di `src/penyaring.py` dan diuji di `tests/test_penyaring.py`. Jenis kolom dikenali dari isinya
(angka kalau 80 % selnya terbaca sebagai angka, kategori kalau nilai berbedanya 30 atau kurang, selebihnya teks), sel
kosong tidak pernah lolos syarat, dan pencocokan teks tidak peka huruf besar maupun aksen, sama seperti pencarian
global.

## ⚖️ Konsentrasi

Di tab penjelasan ada ekspander **⚖️ Konsentrasi**. Klasemen menunjukkan siapa yang terbesar, bagian ini menjawab
seberapa besar kendalinya: berapa negara_operator yang cukup untuk mencapai 80 % dari total (targetnya bisa diganti 50 atau 90 %),
lengkap dengan diagram Pareto dan unduh CSV. Sebarannya dirangkum dengan indeks Herfindahl-Hirschman (HHI), yaitu jumlah
kuadrat pangsa, dari mendekati 0 (tersebar) sampai 10.000 (semuanya milik satu kategori).

Dari terminal:

```bash
python -m src.konsentrasi                                # berkas dan ukuran bawaan
python -m src.konsentrasi data/pangkalan_asing.csv negara_operator   # menurut jumlah baris
python -m src.konsentrasi data/pangkalan_asing.csv --target 50
```

Semua logikanya murni di `src/konsentrasi.py` dan diuji di `tests/test_konsentrasi.py`. Sebutan "tersebar" (di bawah
1.000), "cukup terpusat", dan "terpusat" (1.800 ke atas) mengikuti patokan pedoman merger Amerika Serikat edisi 2023,
jadi untuk data selain pasar anggap sebagai gambaran kasar. Angkanya hanya menggambarkan isi berkas data di repo ini:
kategori yang tidak tercatat tentu tidak ikut terhitung.

## 🏆 Klasemen

Di tab penjelasan ada ekspander **🏆 Klasemen**. Pilih satu berkas data, kolom kategorinya (misalnya negara atau
provinsi), dan ukurannya: total, rata-rata, atau maksimum satu kolom angka, atau sekadar jumlah baris. Kategori lalu
diurutkan dari yang terbesar (atau terkecil) dalam grafik batang dan tabel, lengkap dengan pangsanya terhadap total;
kategori di luar daftar dilipat menjadi satu baris supaya totalnya tetap utuh.
Bawaannya `negara_operator` menurut jumlah baris pada `pangkalan_asing.csv`, sepuluh teratas.

Dari terminal:

```bash
python -m src.klasemen                       # berkas contoh, kategori dan ukuran bawaan, 10 teratas
python -m src.klasemen data/pangkalan_asing.csv negara_operator "jumlah baris" - 5 terbawah
```

Semua logikanya murni di `src/klasemen.py` dan diuji di `tests/test_klasemen.py`. Kolom kategori dikenali dari isinya
(teks dengan 2–500 nilai berbeda; tautan, pengenal, dan keterangan panjang dilewati), peringkat memakai aturan
kompetisi (nilai sama berbagi posisi dan posisi berikutnya dilompati), dan baris tanpa kategori dihitung lalu
dilaporkan, bukan dibuang diam-diam.

## 📈 Tren per periode

Di tab penjelasan ada ekspander **📈 Tren per periode**. Membandingkan dua periode bisa menyesatkan kalau salah satunya
kebetulan ekstrem, jadi bagian ini menampilkan seluruh perjalanannya: total, rata-rata, atau jumlah baris untuk setiap
tahun, bulan, minggu, hari, atau jam, lengkap dengan rata-rata bergerak dan unduh CSV. Datanya bisa dipersempit ke satu
kelompok saja. Bawaannya total `anggaran_rp_triliun` per tahun pada `anggaran_indonesia.csv`.

Dari terminal:

```bash
python -m src.tren_periode                     # berkas dan ukuran bawaan
python -m src.tren_periode data/anggaran_indonesia.csv tahun --ukuran "jumlah baris" --jendela 5
python -m src.tren_periode data/anggaran_indonesia.csv --hanya "keyakinan=sedang"
```

Semua logikanya murni di `src/tren_periode.py` dan diuji di `tests/test_tren_periode.py`. Periode tanpa baris tetap
ditampilkan: nilainya 0 untuk total dan jumlah baris, kosong untuk rata-rata. Kalau data periode terakhir belum sampai
ujung periodenya, periode itu digambar pucat dan tidak ikut dibandingkan, supaya tahun yang baru berjalan tidak terbaca
sebagai penurunan. Untuk kolom yang hanya berisi tahun, penuh tidaknya tahun terakhir tidak bisa diketahui dari datanya.

## 📆 Bandingkan dua periode

Di tab penjelasan ada ekspander **📆 Bandingkan dua periode**. Pilih satu berkas data, kolom waktunya, dan satuan
periode (tahun, bulan, minggu, hari, atau jam), lalu dua periode ditampilkan berdampingan: jumlah baris serta total
dan rata-rata tiap kolom angka, dengan selisih dan persentase perubahannya. Bawaannya dua periode terakhir yang ada
datanya, misalnya `2025` dan `2026` pada `anggaran_indonesia.csv`.

Dari terminal:

```bash
python -m src.dua_periode                      # berkas contoh, dua periode terakhir
python -m src.dua_periode data/anggaran_indonesia.csv tahun tahun 2025 2026
```

Semua logikanya murni di `src/dua_periode.py` dan diuji di `tests/test_dua_periode.py`. Kolom waktu dikenali dari
isinya (tanggal ISO, tahun, atau stempel waktu Unix), kolom pengenal seperti id, kode, IMO, dan MMSI serta koordinat
sengaja tidak dijumlahkan, dan periode yang kosong tidak ditawarkan supaya perbandingannya selalu punya isi.

## 🔍 Cari di semua data

Pertanyaan yang paling sering muncul saat membuka folder `data/` adalah "kata ini ada di berkas mana?". Bagian
**🔍 Cari di semua data** di tab penjelasan menjawabnya dengan satu kotak: ketik kata atau angka (minimal 2
karakter), lalu semua berkas CSV dan JSON di `data/` diperiksa sekaligus tanpa peka huruf besar maupun aksen.
Hasilnya berupa tabel berkas yang cocok (jumlah baris cocok, total baris, kolom tempat kata itu muncul) dan
beberapa contoh baris dengan kata kuncinya ditebalkan.

Logikanya ada di `src/pencarian.py` dan bisa dipakai langsung dari Python:

```python
from src import pencarian

for cocokan in pencarian.cari_di_data("Jakarta"):
    print(cocokan.berkas, cocokan.baris_cocok, cocokan.nama_kolom)
```

## 🔄 Apa yang berubah sejak cuplikan terakhir

Berkas di `data/` bisa berubah tanpa terasa, apalagi yang diperbarui otomatis. `data/cuplikan_data.json`
menyimpan cuplikan setiap berkas data pada satu titik waktu: jumlah baris, daftar kolom, ukuran, dan sidik
SHA-256 isinya. Bagian **🔄 Apa yang berubah sejak cuplikan terakhir** di tab penjelasan membandingkan data
yang sedang dipakai aplikasi dengan cuplikan itu, lalu menandai berkas yang baru, hilang, bertambah atau
berkurang baris, dan kolom yang berubah.

Setelah data baru diperiksa, perbarui cuplikannya:

```bash
python -m src.cuplikan          # tulis cuplikan baru
python -m src.cuplikan --cek    # hanya tampilkan perbedaan (keluar 1 kalau ada yang berubah)
```

## 🖨️ Halaman cetak

Mencetak aplikasinya langsung dari peramban ikut membawa menu dan tombol. Bagian **🖨️ Halaman cetak** menyusun satu
berkas data menjadi halaman A4 yang bersih: ringkasan setiap kolom, tabel dengan judul kolom yang berulang di setiap
lembar, dan sumber datanya. Kolom dan jumlah barisnya bisa dipilih, dan kertasnya otomatis mendatar untuk tabel lebar.
Unduh berkas `.html`-nya, buka di peramban, lalu cetak atau simpan sebagai PDF.

Dari terminal:

```bash
python -m src.halaman_cetak data/anggaran_indonesia.csv
python -m src.halaman_cetak data/anggaran_indonesia.csv --kolom "tahun,anggaran_rp_triliun,persen_pdb" --baris 50 --keluar cetak.html
```

Kalau hanya sebagian baris atau kolom yang dicetak, halamannya menyebutkan berapa dari keseluruhannya. Logikanya ada di
`src/halaman_cetak.py` dan diuji di `tests/test_halaman_cetak.py`.

## 📗 Ekspor ke Excel

Lebih nyaman mengolah angka di spreadsheet? Bagian **📗 Ekspor ke Excel** di aplikasi menyediakan satu buku kerja
`.xlsx` berisi semua berkas tabel di `data/`: lembar **Daftar isi** di depan (nama lembar, berkas asal, jumlah baris
dan kolom, lengkap dengan tautan ke tiap lembar), lalu satu lembar per berkas dengan baris judul yang dibekukan dan
lebar kolom yang disesuaikan. Isi JSON bersarang ditulis sebagai teks, dan tabel yang melebihi batas baris Excel
dipotong dengan catatan di daftar isi. Isi yang sama selalu menghasilkan berkas yang sama persis.

Buku kerja yang sama bisa dibuat dan diperiksa dari terminal:

```bash
python -m src.ekspor_excel                       # tulis indonesia-defense-gis-semua-tabel.xlsx
python -m src.ekspor_excel --cek indonesia-defense-gis-semua-tabel.xlsx   # cocokkan isi lembar dengan data/ saat ini
```

## 📦 Paket data lengkap

Ingin mengolah ulang angkanya sendiri? Bagian **📦 Paket data lengkap** di aplikasi menyediakan satu ZIP berisi
semua berkas di `data/`, ditambah `docs/KAMUS_DATA.md`, `data/SUMBER_DATA.md`, `CITATION.cff`, dan `LICENSE`.
Di dalamnya ada `BACA_DULU.txt` dan `MANIFEST.csv` yang mencatat jumlah baris, ukuran, dan sidik SHA-256 setiap
berkas. Isi yang sama selalu menghasilkan ZIP yang sama persis, jadi dua unduhan mudah dibandingkan.

Paket yang sama bisa dibuat dan diperiksa dari terminal:

```bash
python -m src.paket_data                     # tulis indonesia-defense-gis-paket-data.zip
python -m src.paket_data --cek indonesia-defense-gis-paket-data.zip   # cocokkan isi ZIP dengan MANIFEST.csv
```

## 📚 Cara mengutip

Kalau angka, grafik, atau kode dari proyek ini kamu pakai di tulisan, presentasi, atau laporan, kutip seperti ini (gaya APA):

> Avalon2222. (2026). WebGIS Pertahanan Indonesia [Perangkat lunak]. GitHub. https://github.com/Avalon2222/indonesia-defense-gis. Aplikasi web: https://indonesia-defense-gis.streamlit.app.

Versi BibTeX, kutipan untuk setiap sumber data, dan tombol unduh `.bib` ada di aplikasi, bagian **📚 Cara mengutip** (satu tempat dengan glosarium). GitHub juga membaca [`CITATION.cff`](CITATION.cff), jadi tombol **Cite this repository** di sidebar repo langsung memberi format APA dan BibTeX.

Yang paling penting tetap sumber aslinya. Sebutkan juga:

- [Wikipedia bahasa Indonesia dan Inggris (koordinat dan daftar lokasi)](https://www.wikipedia.org/), Wikimedia Foundation. Lisensi: CC BY-SA 4.0
- [SIPRI Military Expenditure Database](https://www.sipri.org/databases/milex), Stockholm International Peace Research Institute
- [Markas TNI, pulau terluar, ALKI, pangkalan asing, dan anggaran pertahanan](https://github.com/Avalon2222/indonesia-defense-gis/blob/main/data/SUMBER_DATA.md), Avalon2222. Lisensi: MIT

## 🔢 Format angka ringkas

Angka besar lebih enak dibaca dalam bentuk ringkas. Modul `src/angka_singkat.py` menyediakan helper kecil
yang bisa dipakai di mana saja:

| Fungsi | Contoh | Hasil |
|---|---|---|
| `singkat(nilai)` | `singkat(2_500_000)` | `2,5 jt` |
| `ribuan(nilai, desimal)` | `ribuan(1234.5, 2)` | `1.234,50` |
| `persen_dari(bagian, total)` | `persen_dari(25, 200)` | `12,5%` |
| `format_tabel(df)` | semua kolom angka | teks siap tampil |

Satuan yang dipakai: `rb` (ribu), `jt` (juta), `M` (miliar), `T` (triliun). Nilai kosong ditampilkan sebagai `–`.
Coba langsung dari terminal:

```bash
python -m src.angka_singkat 1234567
# 1,2 jt	1.234.567
```

## Lisensi

Kode: MIT. Data: kompilasi dari sumber publik yang disebutkan pada setiap baris; gunakan dengan menyebut sumber aslinya.
