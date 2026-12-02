"""Tes src/laporan.py: cek kualitas, laporan Markdown, teks bagikan."""
import pandas as pd

from src import laporan, muat_data


def _idx(hasil: pd.DataFrame) -> pd.DataFrame:
    return hasil.set_index("pemeriksaan")


def _data():
    return muat_data.muat_markas_tni(), muat_data.muat_anggaran_indonesia(), muat_data.muat_anggaran_kawasan(), muat_data.muat_alutsista()


def test_cek_kualitas_data_asli():
    tni, angg, _, alut = _data()
    hasil = _idx(laporan.cek_kualitas(tni, angg, alut))
    assert hasil.loc["Markas TNI", "nilai"] == str(len(tni))
    assert hasil.loc["ID markas ganda", "status"] == "ok"
    assert hasil.loc["Markas dengan koordinat di luar Indonesia", "status"] == "ok"
    assert hasil.loc["Tahun anggaran ganda", "status"] == "ok"
    assert hasil.loc["Anggaran kosong atau ≤ 0", "status"] == "ok"
    assert hasil.loc["Matra alutsista tidak dikenal", "status"] == "ok"


def test_cek_kualitas_menangkap_masalah():
    tni, angg, _, alut = _data()
    tni, angg, alut = tni.copy(), angg.copy(), alut.copy()
    tni.loc[tni.index[1], "id"] = tni.loc[tni.index[0], "id"]
    tni.loc[tni.index[2], "lon"] = 50.0
    angg.loc[angg.index[1], "tahun"] = angg.loc[angg.index[0], "tahun"]
    angg.loc[angg.index[2], "anggaran_rp_triliun"] = 0
    angg.loc[angg.index[3], "persen_pdb"] = 25
    angg.loc[angg.index[4], "keyakinan"] = "pasti"
    alut.loc[alut.index[0], "matra"] = "Luar angkasa"
    hasil = _idx(laporan.cek_kualitas(tni, angg, alut))
    assert hasil.loc["ID markas ganda", "nilai"] == "1"
    assert hasil.loc["Markas dengan koordinat di luar Indonesia", "nilai"] == "1"
    assert hasil.loc["Tahun anggaran ganda", "nilai"] == "1"
    assert hasil.loc["Anggaran kosong atau ≤ 0", "status"] == "perhatian"
    assert hasil.loc["Persen PDB di luar 0–10", "nilai"] == "1"
    assert hasil.loc["Keyakinan anggaran tidak dikenal", "nilai"] == "1"
    assert hasil.loc["Matra alutsista tidak dikenal", "nilai"] == "1"


def test_cek_kualitas_kosong():
    tni, angg, _, alut = _data()
    hasil = _idx(laporan.cek_kualitas(tni.iloc[0:0], angg.iloc[0:0], alut.iloc[0:0]))
    assert list(hasil.index) == ["Markas TNI", "Tahun anggaran", "Jenis alutsista"]
    assert (hasil["status"] == "perhatian").all()


def test_laporan_markdown_lengkap():
    tni, angg, kaw, alut = _data()
    teks = laporan.laporan_markdown(tni, angg, kaw, alut)
    akhir = angg.sort_values("tahun").iloc[-1]
    assert teks.startswith("# Indonesia Defense GIS: ringkasan data pertahanan")
    assert f"Markas TNI terpetakan: **{len(tni)}**" in teks
    assert f"Anggaran pertahanan {int(akhir['tahun'])}: **Rp {akhir['anggaran_rp_triliun']:.1f} triliun**" in teks
    assert "Pertumbuhan majemuk" in teks and "Peringkat belanja militer Indonesia di kawasan: **" in teks
    assert "## Belanja militer kawasan 2024" in teks and "## Alutsista per matra" in teks and "| AU |" in teks


def test_laporan_markdown_tanpa_data():
    tni, angg, kaw, alut = _data()
    teks = laporan.laporan_markdown(tni.iloc[0:0], angg.iloc[0:0], kaw.iloc[0:0], alut.iloc[0:0])
    assert teks.startswith("# Indonesia Defense GIS") and "##" not in teks


def test_teks_bagikan_lengkap_dan_dipotong():
    tni, angg, kaw, _ = _data()
    teks = laporan.teks_bagikan(tni, angg, kaw)
    assert teks.startswith(f"Indonesia Defense GIS: {len(tni)} markas TNI terpetakan, anggaran pertahanan ")
    assert "tumbuh" in teks and "Peringkat" in teks and teks.endswith("#pertahanan #GIS") and len(teks) <= 280
    pendek = laporan.teks_bagikan(tni, angg, kaw, batas=40)
    assert len(pendek) <= 40 and pendek.endswith("…")


def test_teks_bagikan_kosong():
    tni, angg, kaw, _ = _data()
    assert "belum ada data" in laporan.teks_bagikan(tni.iloc[0:0], angg.iloc[0:0], kaw)
