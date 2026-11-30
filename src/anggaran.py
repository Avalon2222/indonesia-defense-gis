"""
anggaran.py - Hitungan kecil untuk tab Stats: pertumbuhan anggaran pertahanan dan belanja per personel.

Fungsi murni (pandas), tanpa Streamlit, supaya bisa diuji.
"""

from __future__ import annotations

import math

import pandas as pd


def cagr_persen(awal: float, akhir: float, tahun: float) -> float:
    """Pertumbuhan majemuk per tahun (%): (akhir / awal) ^ (1 / tahun) - 1.

    Contoh: 100 -> 121 dalam 2 tahun = 10% per tahun. Nilai awal/akhir tidak positif atau tahun <= 0 -> NaN.
    """
    if not (awal > 0 and akhir > 0 and tahun > 0) or not all(map(math.isfinite, (awal, akhir, tahun))):
        return float("nan")
    return ((akhir / awal) ** (1 / tahun) - 1) * 100


def pertumbuhan_anggaran(df: pd.DataFrame, kolom: str = "anggaran_rp_triliun",
                         hanya_keyakinan: tuple[str, ...] | None = ("sedang", "tinggi")) -> dict:
    """CAGR anggaran dari tahun pertama ke tahun terakhir yang datanya cukup yakin.

    Tahun berkeyakinan rendah (mis. usulan RAPBN yang belum disahkan) tidak dipakai sebagai titik akhir,
    supaya satu angka usulan tidak membuat pertumbuhan tampak berlipat.
    """
    d = df.dropna(subset=["tahun", kolom])
    if hanya_keyakinan is not None and "keyakinan" in d.columns:
        d = d[d["keyakinan"].isin(hanya_keyakinan)]
    d = d.sort_values("tahun")
    if len(d) < 2:
        return {"tahun_awal": None, "tahun_akhir": None, "cagr_persen": float("nan")}
    awal, akhir = d.iloc[0], d.iloc[-1]
    return {
        "tahun_awal": int(awal["tahun"]),
        "tahun_akhir": int(akhir["tahun"]),
        "cagr_persen": cagr_persen(float(awal[kolom]), float(akhir[kolom]), float(akhir["tahun"] - awal["tahun"])),
    }
