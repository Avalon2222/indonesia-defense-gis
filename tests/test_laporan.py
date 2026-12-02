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
