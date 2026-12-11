# 📒 Kamus data · WebGIS Pertahanan Indonesia

Dibuat otomatis dari isi folder `data/` pada 11 Des 2026 20:06 WIB dengan `python -m src.kamus_data`. 7 berkas data, 54 kolom, 179 baris. Jenis kolom: 6 angka bulat, 12 angka desimal, 17 kategori, 19 teks.

| Berkas | Baris | Kolom | Jenis kolom |
|---|---:|---:|---|
| `alki.csv` | 18 | 5 | 1 angka bulat, 2 angka desimal, 1 kategori, 1 teks |
| `alutsista.csv` | 13 | 5 | 3 kategori, 2 teks |
| `anggaran_indonesia.csv` | 12 | 6 | 1 angka bulat, 2 angka desimal, 3 kategori |
| `anggaran_kawasan.csv` | 10 | 6 | 1 angka bulat, 2 angka desimal, 2 kategori, 1 teks |
| `markas_tni.csv` | 65 | 11 | 1 angka bulat, 2 angka desimal, 4 kategori, 4 teks |
| `pangkalan_asing.csv` | 37 | 11 | 1 angka bulat, 2 angka desimal, 3 kategori, 5 teks |
| `pulau_terluar_perbatasan.csv` | 24 | 10 | 1 angka bulat, 2 angka desimal, 1 kategori, 6 teks |

## `alki.csv`

18 baris · 5 kolom

| Kolom | Jenis | Terisi | Unik | Min | Maks | Contoh |
|---|---|---:|---:|---|---|---|
| `alki` | kategori | 18 | 3 |  |  | ALKI I · ALKI II · ALKI III |
| `urutan` | angka bulat | 18 | 6 | 1 | 6 | 1 · 2 · 3 |
| `lat` | angka desimal | 18 | 15 | -10 | 6.5 | -6.9 · -4.5 · -2 |
| `lon` | angka desimal | 18 | 16 | 105.4 | 128.5 | 105.4 · 106.8 · 108.2 |
| `keterangan` | teks | 18 | 18 |  |  | Selat Sunda · Laut Jawa barat · Selat Karimata |

## `alutsista.csv`

13 baris · 5 kolom

| Kolom | Jenis | Terisi | Unik | Min | Maks | Contoh |
|---|---|---:|---:|---|---|---|
| `matra` | kategori | 13 | 3 |  |  | AL · AU · AD |
| `alutsista` | teks | 13 | 13 |  |  | Tank Leopard 2 (2A4 + Revolution) · Helikopter serang AH-64E Apache · Roket ASTROS II |
| `jumlah_perkiraan` | teks | 13 | 10 |  |  | 103 · 8 · 36 |
| `status` | kategori | 13 | 4 |  |  | aktif · dibangun · dipesan 2022; pengiriman mulai 2026 |
| `sumber` | kategori | 13 | 6 |  |  | Wikipedia: Alutsista TNI AU · Wikipedia: Alutsista TNI AD · Wikipedia: Daftar kapal TNI AL |

## `anggaran_indonesia.csv`

12 baris · 6 kolom

| Kolom | Jenis | Terisi | Unik | Min | Maks | Contoh |
|---|---|---:|---:|---|---|---|
| `tahun` | angka bulat | 12 | 12 | 2015 | 2026 | 2015 · 2016 · 2017 |
| `anggaran_rp_triliun` | angka desimal | 12 | 12 | 102.3 | 335.3 | 102.3 · 108.7 · 117.1 |
| `persen_pdb` | angka desimal | 12 | 5 | 0.6 | 1.3 | 0.9 · 0.7 · 0.8 |
| `keyakinan` | kategori | 12 | 2 |  |  | sedang · rendah |
| `catatan` | kategori | 12 | 4 |  |  | Pagu APBN Kemhan · Pagu APBN Kemhan setelah penambahan · Pagu awal; direvisi turun saat pandemi |
| `sumber` | kategori | 12 | 3 |  |  | Kemenkeu / Nota Keuangan · Kemenkeu / liputan media · Liputan media RAPBN 2026 |

## `anggaran_kawasan.csv`

10 baris · 6 kolom

| Kolom | Jenis | Terisi | Unik | Min | Maks | Contoh |
|---|---|---:|---:|---|---|---|
| `negara` | teks | 10 | 10 |  |  | Indonesia · Singapura · Malaysia |
| `belanja_usd_miliar_2024` | angka desimal | 10 | 10 | 2.7 | 314 | 10.6 · 14.9 · 4.5 |
| `persen_pdb_2024` | angka desimal | 10 | 9 | 0.8 | 3 | 0.8 · 2.8 · 1.1 |
| `personel_aktif_ribu` | angka bulat | 10 | 10 | 51 | 2035 | 400 · 51 · 113 |
| `keyakinan` | kategori | 10 | 2 |  |  | sedang · rendah |
| `sumber` | kategori | 10 | 4 |  |  | SIPRI Milex 2024 (pembulatan) · SIPRI (data terbatas; estimasi) · SIPRI (estimasi) |

## `markas_tni.csv`

65 baris · 11 kolom

| Kolom | Jenis | Terisi | Unik | Min | Maks | Contoh |
|---|---|---:|---:|---|---|---|
| `id` | angka bulat | 65 | 65 | 1 | 65 | 1 · 2 · 3 |
| `nama` | teks | 65 | 65 |  |  | Mabes TNI Cilangkap · Kogabwilhan I · Kogabwilhan II |
| `matra` | kategori | 65 | 4 |  |  | AU · AL · AD |
| `jenis` | kategori | 65 | 8 |  |  | Lanud · Kodam · Lantamal |
| `kota` | teks | 65 | 42 |  |  | Jakarta Timur · Tanjung Pinang · Balikpapan |
| `provinsi` | teks | 65 | 26 |  |  | DKI Jakarta · Kepulauan Riau · Kalimantan Timur |
| `lat` | angka desimal | 65 | 65 | -10.18 | 5.55 | -6.34 · 0.93 · -1.25 |
| `lon` | angka desimal | 65 | 65 | 95.32 | 140.72 | 106.9 · 104.44 · 116.82 |
| `keterangan` | teks | 22 (33.8%) | 22 |  |  | Markas Besar TNI · Komando Gabungan Wilayah Pertahanan I (… · Komando Gabungan Wilayah Pertahanan II… |
| `sumber` | kategori | 65 | 10 |  |  | Wikipedia: Daftar Lanud · Wikipedia: Daftar Kodam · Wikipedia: Daftar Lantamal |
| `url_sumber` | kategori | 65 | 10 |  |  | https://id.wikipedia.org/wiki/Daftar_pa… · https://id.wikipedia.org/wiki/Komando_D… · https://id.wikipedia.org/wiki/Pangkalan… |

## `pangkalan_asing.csv`

37 baris · 11 kolom

| Kolom | Jenis | Terisi | Unik | Min | Maks | Contoh |
|---|---|---:|---:|---|---|---|
| `id` | angka bulat | 37 | 37 | 1 | 37 | 1 · 2 · 3 |
| `nama` | teks | 37 | 37 |  |  | RAAF Base Darwin · Robertson Barracks · RAAF Base Tindal |
| `negara_operator` | teks | 37 | 22 |  |  | Australia (+ AS rotasi) · Australia (+ AS) · Australia |
| `negara_tuan_rumah` | kategori | 37 | 16 |  |  | Australia · Filipina · Kep. Spratly (sengketa) |
| `jenis` | kategori | 37 | 7 |  |  | udara · laut · pos pulau |
| `lat` | angka desimal | 37 | 37 | -32.24 | 18.22 | -12.41 · -12.43 · -14.52 |
| `lon` | angka desimal | 37 | 37 | 72.42 | 147.37 | 130.88 · 130.98 · 132.38 |
| `status` | kategori | 37 | 3 |  |  | aktif · dibangun · siaga (bare base) |
| `keterangan` | teks | 37 | 37 |  |  | Marine Rotational Force-Darwin AS tiap… · Markas 1st Brigade; tuan rumah rotasi M… · Fasilitas untuk pembom B-52 AS dibangun… |
| `sumber` | teks | 37 | 30 |  |  | Wikipedia: RAAF Base Darwin · Wikipedia: Robertson Barracks · Wikipedia: RAAF Base Tindal |
| `url_sumber` | teks | 37 | 34 |  |  | https://en.wikipedia.org/wiki/RAAF_Base… · https://en.wikipedia.org/wiki/Robertson… · https://en.wikipedia.org/wiki/RAAF_Base… |

## `pulau_terluar_perbatasan.csv`

24 baris · 10 kolom

| Kolom | Jenis | Terisi | Unik | Min | Maks | Contoh |
|---|---|---:|---:|---|---|---|
| `id` | angka bulat | 24 | 24 | 1 | 24 | 1 · 2 · 3 |
| `nama` | teks | 24 | 24 |  |  | Pulau Rondo · Pulau Berhala · Pulau Nipa |
| `jenis` | kategori | 24 | 3 |  |  | pulau_terluar · pos_perbatasan_darat · wilayah_rawan |
| `provinsi` | teks | 24 | 13 |  |  | Aceh · Sumatera Utara · Kepulauan Riau |
| `lat` | angka desimal | 24 | 24 | -11.01 | 6.08 | 6.08 · 3.78 · 1.16 |
| `lon` | angka desimal | 24 | 24 | 95.11 | 140.97 | 95.11 · 99.51 · 103.66 |
| `berbatasan_dengan` | teks | 24 | 15 |  |  | India (Kep. Nicobar) · Malaysia (Selat Malaka) · Singapura |
| `keterangan` | teks | 21 (87.5%) | 16 |  |  | Titik paling barat Indonesia; pos TNI AL · Pos pengamanan TNI AL · Direklamasi 2004-2008 agar tidak tengge… |
| `sumber` | teks | 24 | 20 |  |  | Wikipedia: Pulau Rondo · Wikipedia: Pulau Berhala (Sumut) · Wikipedia: Pulau Nipa |
| `url_sumber` | teks | 24 | 20 |  |  | https://id.wikipedia.org/wiki/Pulau_Ron… · https://id.wikipedia.org/wiki/Pulau_Ber… · https://id.wikipedia.org/wiki/Pulau_Nipa |
