"""
geo.py - Rumus jarak & analisis spasial sederhana
==================================================
Semua fungsi di sini murni Python + pandas: tidak ada Streamlit, tidak ada peta.
Tujuannya agar mudah diuji (lihat tests/test_geo.py) dan dapat dipakai ulang
di proyek lain.

Istilah:
- Haversine : rumus jarak dua titik di permukaan bola (bumi dianggap bola).
- Great-circle distance : jarak terpendek di permukaan bumi ("jarak terbang lurus").
"""

from __future__ import annotations

import math
import re

import numpy as np
import pandas as pd

RADIUS_BUMI_KM = 6371.0  # jari-jari rata-rata bumi (km)


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Jarak great-circle (km) antara dua koordinat derajat desimal.

    Contoh: Jakarta (-6.21, 106.85) ke Singapura (1.35, 103.82) ≈ 900 km.

    >>> round(haversine_km(-6.21, 106.85, 1.35, 103.82))
    900

    Koordinat kosong (None/pd.NA) menghasilkan NaN, sama seperti NaN biasa, bukan TypeError.
    """
    try:
        lat1, lon1, lat2, lon2 = (float(v) for v in (lat1, lon1, lat2, lon2))
    except (TypeError, ValueError):
        return math.nan
    if math.isinf(lat1) or math.isinf(lon1) or math.isinf(lat2) or math.isinf(lon2):
        return math.nan   # math.cos(inf) melempar "math domain error"
    # 1. derajat -> radian, karena fungsi trigonometri Python pakai radian
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lambda = math.radians(lon2 - lon1)

    # 2. rumus haversine
    a = math.sin(d_phi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2) ** 2
    # Galat pembulatan bisa membuat a sedikit di atas 1 untuk titik yang hampir berseberangan
    # (antipoda), dan sqrt(1 - a) lalu gagal dengan "math domain error".
    a = min(max(a, 0.0), 1.0)
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    # 3. sudut pusat (radian) x jari-jari = panjang busur
    return RADIUS_BUMI_KM * c


def arah_kompas(lat1: float, lon1: float, lat2: float, lon2: float) -> str:
    """Arah dari titik 1 ke titik 2 dalam 8 mata angin (U, TL, T, TG, S, BD, B, BL).

    >>> arah_kompas(0, 100, 5, 100)   # ke utara
    'U'

    Koordinat kosong (NaN/None) menghasilkan string kosong, bukan ValueError dari int(NaN).
    Dua titik yang sama menghasilkan "-".
    """
    # float() juga menolak pd.NA, yang tidak bisa dipakai di perbandingan "v != v".
    try:
        lat1, lon1, lat2, lon2 = (float(v) for v in (lat1, lon1, lat2, lon2))
    except (TypeError, ValueError):
        return ""
    if not all(math.isfinite(v) for v in (lat1, lon1, lat2, lon2)):
        return ""   # NaN dan tak hingga (math.sin(inf) melempar error) sama-sama tidak punya arah
    if lat1 == lat2 and lon1 == lon2:
        return "-"   # titik yang sama tidak punya arah; atan2(0, 0) akan keliru memberi "U"
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    d_lambda = math.radians(lon2 - lon1)
    x = math.sin(d_lambda) * math.cos(phi2)
    y = math.cos(phi1) * math.sin(phi2) - math.sin(phi1) * math.cos(phi2) * math.cos(d_lambda)
    bearing = (math.degrees(math.atan2(x, y)) + 360) % 360
    arah = ["U", "TL", "T", "TG", "S", "BD", "B", "BL"]
    return arah[int((bearing + 22.5) // 45) % 8]


def jarak_ke_semua(lat: float, lon: float, df: pd.DataFrame) -> pd.Series:
    """Jarak (km) dari satu titik ke SETIAP baris df (df harus punya kolom lat & lon).

    Mengembalikan Series dengan index sama seperti df, jadi bisa langsung
    dijadikan kolom baru: df["jarak_km"] = jarak_ke_semua(...).
    """
    # Versi vektor (numpy) dari haversine_km: semua baris dihitung sekaligus,
    # jauh lebih cepat daripada df.apply baris per baris.
    # Sel teks yang bukan angka jadi NaN (jaraknya kosong), bukan ValueError untuk seluruh tabel.
    lat2 = np.radians(pd.to_numeric(df["lat"], errors="coerce").to_numpy(dtype=float))
    lon2 = np.radians(pd.to_numeric(df["lon"], errors="coerce").to_numpy(dtype=float))
    # Titik asal teks angka ("-6.2") diterima seperti di haversine_km; yang kosong/rusak membuat semua jarak NaN.
    try:
        lat, lon = float(lat), float(lon)
    except (TypeError, ValueError):
        lat = lon = math.nan
    phi1 = math.radians(lat)
    a = np.sin((lat2 - phi1) / 2) ** 2 + math.cos(phi1) * np.cos(lat2) * np.sin((lon2 - math.radians(lon)) / 2) ** 2
    a = np.clip(a, 0.0, 1.0)  # sama seperti haversine_km: cegah NaN di titik antipoda
    jarak = 2 * RADIUS_BUMI_KM * np.arctan2(np.sqrt(a), np.sqrt(1 - a))
    return pd.Series(jarak, index=df.index, dtype=float)


def titik_terdekat(lat: float, lon: float, df: pd.DataFrame) -> tuple[pd.Series, float]:
    """Baris df yang paling dekat ke (lat, lon), beserta jaraknya (km)."""
    if df.empty:
        raise ValueError("DataFrame kosong, tidak ada titik untuk dibandingkan")
    if math.isnan(haversine_km(lat, lon, lat, lon)):
        # Tanpa cek ini semua jarak jadi NaN dan pesannya keliru menyalahkan isi df.
        raise ValueError(f"Koordinat asal kosong atau bukan angka: ({lat}, {lon})")
    jarak = jarak_ke_semua(lat, lon, df)
    if jarak.isna().all():
        raise ValueError("Tidak ada titik dengan koordinat lengkap untuk dibandingkan")
    idx = jarak.idxmin()
    return df.loc[idx], float(jarak.loc[idx])


def jumlah_dalam_radius(lat: float, lon: float, df: pd.DataFrame, radius_km: float) -> int:
    """Berapa baris df yang berada dalam jarak <= radius_km dari (lat, lon)."""
    return int((jarak_ke_semua(lat, lon, df) <= radius_km).sum())


def tabel_jarak(df_asing: pd.DataFrame, df_tni: pd.DataFrame, df_pulau: pd.DataFrame) -> pd.DataFrame:
    """Untuk tiap pangkalan asing: markas TNI terdekat + pulau terluar terdekat.

    Hasil: satu baris per pangkalan asing dengan kolom
    nama, negara_operator, tni_terdekat, jarak_tni_km, arah_ke_tni,
    pulau_terdekat, jarak_pulau_km, jumlah_tni_500km, jumlah_tni_1000km.
    Diurutkan dari yang paling dekat ke pulau terluar.
    """
    hasil = []
    # Pangkalan tanpa koordinat lengkap dilewati supaya satu baris rusak tidak menggagalkan seluruh tabel.
    for _, p in df_asing.dropna(subset=["lat", "lon"]).iterrows():
        tni, jarak_tni = titik_terdekat(p["lat"], p["lon"], df_tni)
        pulau, jarak_pulau = titik_terdekat(p["lat"], p["lon"], df_pulau)
        hasil.append(
            {
                "nama": p["nama"],
                "negara_operator": p["negara_operator"],
                "jenis": p["jenis"],
                "tni_terdekat": tni["nama"],
                "jarak_tni_km": round(jarak_tni),
                "arah_ke_tni": arah_kompas(p["lat"], p["lon"], tni["lat"], tni["lon"]),
                "pulau_terdekat": pulau["nama"],
                "jarak_pulau_km": round(jarak_pulau),
                "jumlah_tni_500km": jumlah_dalam_radius(p["lat"], p["lon"], df_tni, 500),
                "jumlah_tni_1000km": jumlah_dalam_radius(p["lat"], p["lon"], df_tni, 1000),
            }
        )
    kolom = ["nama", "negara_operator", "jenis", "tni_terdekat", "jarak_tni_km", "arah_ke_tni",
             "pulau_terdekat", "jarak_pulau_km", "jumlah_tni_500km", "jumlah_tni_1000km"]
    # Kolom ditulis eksplisit supaya filter yang tidak menyisakan pangkalan tetap menghasilkan tabel kosong yang utuh.
    # Jarak sudah dibulatkan ke km sehingga sering seri; seri diurutkan menurut nama supaya stabil.
    tabel = pd.DataFrame(hasil, columns=kolom)
    return tabel.sort_values(["jarak_pulau_km", "nama"], kind="mergesort").reset_index(drop=True)


def pulau_jauh_dari_tni(df_pulau: pd.DataFrame, df_tni: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """Pulau terluar / pos perbatasan yang paling jauh dari markas TNI mana pun (titik yang paling "sendirian").

    Satu baris per pulau: nama, provinsi, markas TNI terdekat, jaraknya (km), dan arah dari pulau ke markas itu.
    Pulau tanpa koordinat lengkap dilewati. Jarak seri diurutkan menurut nama supaya stabil.
    """
    kolom = ["nama", "provinsi", "tni_terdekat", "jarak_tni_km", "arah_ke_tni"]
    baris = []
    if not df_tni.empty:
        for _, p in df_pulau.dropna(subset=["lat", "lon"]).iterrows():
            tni, jarak = titik_terdekat(p["lat"], p["lon"], df_tni)
            baris.append({
                "nama": p["nama"], "provinsi": p.get("provinsi", ""), "tni_terdekat": tni["nama"],
                "jarak_tni_km": round(jarak), "arah_ke_tni": arah_kompas(p["lat"], p["lon"], tni["lat"], tni["lon"]),
            })
    tabel = pd.DataFrame(baris, columns=kolom)
    tabel = tabel.sort_values(["jarak_tni_km", "nama"], ascending=[False, True], kind="mergesort").reset_index(drop=True)
    return tabel.head(max(n, 0))


def kelompok_negara(negara_operator: str) -> str:
    """Sederhanakan teks operator ("Australia (+ AS rotasi)") jadi satu label negara utama."""
    if not isinstance(negara_operator, str):
        return "Lainnya"  # sel kosong (NaN) di CSV
    teks = negara_operator.strip().lower()
    # "AS/Inggris", "AS (rotasi)", "AS," semuanya Amerika Serikat; "ASEAN" bukan.
    # Ejaan Inggris ("USA", "U.S. Navy", "United States") juga sering muncul di catatan sumber.
    if teks.startswith(("amerika", "united states", "usa")) or re.match(r"(as|us|u\.s\.?a?)\b", teks):
        return "Amerika Serikat"
    if teks.startswith("australia"):
        return "Australia"
    # Ejaan Indonesia "Cina"/"RRC" dan singkatan Inggris "PRC" juga sering dipakai di catatan.
    if teks.startswith(("china", "cina", "tiongkok", "rrt", "rrc", "prc")):
        return "China"
    if teks.startswith("singapura"):
        return "Singapura"
    if teks.startswith("malaysia"):
        return "Malaysia"
    if teks.startswith("filipina"):
        return "Filipina"
    if teks.startswith("vietnam"):
        return "Vietnam"
    if teks.startswith("india"):
        return "India"
    return "Lainnya"
