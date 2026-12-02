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


def laporan_markdown(df_tni: pd.DataFrame, df_anggaran: pd.DataFrame, df_kawasan: pd.DataFrame, df_alutsista: pd.DataFrame, n_teratas: int = 5) -> str:
    """Laporan Markdown: markas per matra, anggaran terbaru dan pertumbuhannya, peringkat kawasan, alutsista per matra."""
    baris = ["# Indonesia Defense GIS: ringkasan data pertahanan", ""]
    if not df_tni.empty:
        per_matra = df_tni["matra"].value_counts()
        baris.append(f"- Markas TNI terpetakan: **{len(df_tni)}** (" + ", ".join(f"{m} {n}" for m, n in per_matra.items()) + ")")
    if not df_anggaran.empty:
        d = df_anggaran.dropna(subset=["tahun"]).sort_values("tahun")
        akhir = d.iloc[-1]
        tumbuh = anggaran.pertumbuhan_anggaran(df_anggaran)
        baris.append(f"- Anggaran pertahanan {int(akhir['tahun'])}: **Rp {akhir['anggaran_rp_triliun']:.1f} triliun** "
                     f"({akhir['persen_pdb']:.1f}% PDB, keyakinan {akhir['keyakinan']})")
        if tumbuh["tahun_awal"] is not None:
            baris.append(f"- Pertumbuhan majemuk {tumbuh['tahun_awal']}–{tumbuh['tahun_akhir']}: **{tumbuh['cagr_persen']:.1f}% per tahun**")
    if not df_kawasan.empty:
        k = df_kawasan.sort_values("belanja_usd_miliar_2024", ascending=False, kind="mergesort").reset_index(drop=True)
        posisi = k.index[k["negara"] == "Indonesia"]
        if len(posisi):
            baris.append(f"- Peringkat belanja militer Indonesia di kawasan: **{int(posisi[0]) + 1} dari {len(k)}**")
        baris += ["", "## Belanja militer kawasan 2024", "", "| Negara | USD miliar | % PDB | Personel aktif (ribu) |", "|---|---|---|---|"]
        baris += [f"| {r.negara} | {r.belanja_usd_miliar_2024:.1f} | {r.persen_pdb_2024:.1f} | {r.personel_aktif_ribu:.0f} |" for r in k.head(n_teratas).itertuples()]
    if not df_anggaran.empty:
        baris += ["", "## Anggaran pertahanan Indonesia", "", "| Tahun | Rp triliun | % PDB | Keyakinan |", "|---|---|---|---|"]
        baris += [f"| {int(r.tahun)} | {r.anggaran_rp_triliun:.1f} | {r.persen_pdb:.1f} | {r.keyakinan} |" for r in d.itertuples()]
    if not df_alutsista.empty:
        ringkas = anggaran.ringkas_alutsista(df_alutsista)
        baris += ["", "## Alutsista per matra", "", "| Matra | Jenis | Unit aktif | Unit pengadaan | Tanpa angka |", "|---|---|---|---|---|"]
        baris += [f"| {r.matra} | {int(r.jenis)} | {int(r.unit_aktif)} | {int(r.unit_pengadaan)} | {int(r.tanpa_angka)} |" for r in ringkas.itertuples()]
    baris += ["", "_Sumber: Kemenkeu, SIPRI, IISS, Wikipedia (lihat kolom sumber tiap tabel); diolah di Indonesia Defense GIS._"]
    return "\n".join(baris)


def teks_bagikan(df_tni: pd.DataFrame, df_anggaran: pd.DataFrame, df_kawasan: pd.DataFrame, batas: int = 280) -> str:
    """Satu paragraf pendek (maks. `batas` karakter) yang merangkum data pertahanan, siap ditempel ke media sosial."""
    if df_anggaran.empty and df_tni.empty:
        return "Indonesia Defense GIS: belum ada data yang dimuat."
    bagian = [f"Indonesia Defense GIS: {len(df_tni)} markas TNI terpetakan"]
    if not df_anggaran.empty:
        d = df_anggaran.dropna(subset=["tahun"]).sort_values("tahun")
        akhir = d.iloc[-1]
        bagian.append(f"anggaran pertahanan {int(akhir['tahun'])} Rp {akhir['anggaran_rp_triliun']:.0f} T ({akhir['persen_pdb']:.1f}% PDB)")
        tumbuh = anggaran.pertumbuhan_anggaran(df_anggaran)
        if tumbuh["tahun_awal"] is not None:
            bagian.append(f"tumbuh {tumbuh['cagr_persen']:.1f}%/tahun sejak {tumbuh['tahun_awal']}")
    teks = ", ".join(bagian) + "."
    if not df_kawasan.empty:
        k = df_kawasan.sort_values("belanja_usd_miliar_2024", ascending=False, kind="mergesort").reset_index(drop=True)
        posisi = k.index[k["negara"] == "Indonesia"]
        if len(posisi):
            teks += f" Peringkat {int(posisi[0]) + 1} dari {len(k)} negara kawasan."
    teks += " #pertahanan #GIS"
    if len(teks) > batas:
        teks = teks[: batas - 1].rstrip() + "…"
    return teks
