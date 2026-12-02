"""Laporan dan pemeriksaan kualitas data pertahanan.

Fungsi murni (tanpa Streamlit) supaya mudah diuji: memeriksa kesehatan tabel markas, anggaran, dan alutsista;
menyusun laporan Markdown; dan membuat teks ringkas yang siap dibagikan.
"""
from __future__ import annotations

import pandas as pd

from src import anggaran

KEYAKINAN_SAH = {"tinggi", "sedang", "rendah"}
# Kotak kasar wilayah Indonesia; markas TNI di luar kotak hampir pasti salah ketik.
LAT_MIN, LAT_MAX, LON_MIN, LON_MAX = -11.5, 6.5, 94.5, 141.5


def cek_kualitas(df_tni: pd.DataFrame, df_anggaran: pd.DataFrame, df_alutsista: pd.DataFrame) -> pd.DataFrame:
    """Pemeriksaan kualitas markas, anggaran, dan alutsista: kolom pemeriksaan, nilai, status ("ok" / "perhatian")."""
    baris: list[tuple[str, str, str]] = []

    def catat(nama: str, nilai: int | float | str, bermasalah: bool) -> None:
        baris.append((nama, str(nilai), "perhatian" if bermasalah else "ok"))

    catat("Markas TNI", len(df_tni), len(df_tni) == 0)
    if not df_tni.empty:
        dobel = int(df_tni["id"].duplicated().sum())
        catat("ID markas ganda", dobel, dobel > 0)
        lat = pd.to_numeric(df_tni["lat"], errors="coerce")
        lon = pd.to_numeric(df_tni["lon"], errors="coerce")
        luar = int((lat.isna() | lon.isna() | (lat < LAT_MIN) | (lat > LAT_MAX) | (lon < LON_MIN) | (lon > LON_MAX)).sum())
        catat("Markas dengan koordinat di luar Indonesia", luar, luar > 0)
        tanpa_sumber = int(df_tni["url_sumber"].fillna("").astype(str).str.strip().eq("").sum()) if "url_sumber" in df_tni.columns else 0
        catat("Markas tanpa URL sumber", tanpa_sumber, tanpa_sumber > 0)

    catat("Tahun anggaran", len(df_anggaran), len(df_anggaran) == 0)
    if not df_anggaran.empty:
        tahun_dobel = int(df_anggaran["tahun"].duplicated().sum())
        catat("Tahun anggaran ganda", tahun_dobel, tahun_dobel > 0)
        nilai = pd.to_numeric(df_anggaran["anggaran_rp_triliun"], errors="coerce")
        nilai_aneh = int((nilai.isna() | (nilai <= 0)).sum())
        catat("Anggaran kosong atau ≤ 0", nilai_aneh, nilai_aneh > 0)
        pdb = pd.to_numeric(df_anggaran["persen_pdb"], errors="coerce")
        pdb_aneh = int(((pdb < 0) | (pdb > 10)).sum())
        catat("Persen PDB di luar 0–10", pdb_aneh, pdb_aneh > 0)
        keyakinan = df_anggaran["keyakinan"].fillna("").astype(str).str.strip().str.lower()
        keyakinan_asing = int((~keyakinan.isin(KEYAKINAN_SAH)).sum())
        catat("Keyakinan anggaran tidak dikenal", keyakinan_asing, keyakinan_asing > 0)
        tahun = pd.to_numeric(df_anggaran["tahun"], errors="coerce").dropna().sort_values()
        bolong = int((tahun.diff() > 1).sum())
        catat("Tahun anggaran yang terlewat", bolong, bolong > 0)

    catat("Jenis alutsista", len(df_alutsista), len(df_alutsista) == 0)
    if not df_alutsista.empty:
        jumlah = pd.to_numeric(df_alutsista["jumlah_perkiraan"], errors="coerce")
        tanpa_angka = int(jumlah.isna().sum())
        catat("Alutsista tanpa angka jumlah", f"{tanpa_angka} ({tanpa_angka / len(df_alutsista) * 100:.0f}%)", tanpa_angka / len(df_alutsista) > 0.3)
        matra_asing = int((~df_alutsista["matra"].isin(["AD", "AL", "AU", "Gabungan"])).sum())
        catat("Matra alutsista tidak dikenal", matra_asing, matra_asing > 0)

    return pd.DataFrame(baris, columns=["pemeriksaan", "nilai", "status"])
