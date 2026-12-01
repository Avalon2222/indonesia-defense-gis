import math

import pandas as pd
import pytest

from src import anggaran


def test_cagr_contoh_docstring():
    assert anggaran.cagr_persen(100, 121, 2) == pytest.approx(10.0)
    assert anggaran.cagr_persen(100, 100, 5) == pytest.approx(0.0)


@pytest.mark.parametrize("awal, akhir, tahun", [(0, 100, 2), (100, -1, 2), (100, 120, 0), (100, float("inf"), 1)])
def test_cagr_nilai_aneh_nan(awal, akhir, tahun):
    assert math.isnan(anggaran.cagr_persen(awal, akhir, tahun))


def test_pertumbuhan_anggaran_melewati_tahun_keyakinan_rendah():
    df = pd.DataFrame({
        "tahun": [2020, 2021, 2022, 2023],
        "anggaran_rp_triliun": [100.0, 110.0, 121.0, 300.0],
        "keyakinan": ["sedang", "sedang", "sedang", "rendah"],
    })
    hasil = anggaran.pertumbuhan_anggaran(df)
    assert (hasil["tahun_awal"], hasil["tahun_akhir"]) == (2020, 2022)
    assert hasil["cagr_persen"] == pytest.approx(10.0)
    semua = anggaran.pertumbuhan_anggaran(df, hanya_keyakinan=None)
    assert semua["tahun_akhir"] == 2023


def test_pertumbuhan_anggaran_data_kurang():
    hasil = anggaran.pertumbuhan_anggaran(pd.DataFrame({"tahun": [2024], "anggaran_rp_triliun": [1.0]}))
    assert hasil["tahun_awal"] is None and math.isnan(hasil["cagr_persen"])


def test_pertumbuhan_anggaran_data_asli():
    from src import muat_data
    hasil = anggaran.pertumbuhan_anggaran(muat_data.muat_anggaran_indonesia())
    assert hasil["tahun_akhir"] < 2026  # 2026 masih usulan (keyakinan rendah)
    assert 0 < hasil["cagr_persen"] < 15


def test_belanja_per_personel():
    df = pd.DataFrame({
        "negara": ["A", "B", "C"],
        "belanja_usd_miliar_2024": [10.0, 14.9, 5.0],
        "personel_aktif_ribu": [400, 50, 0],
    })
    hasil = anggaran.belanja_per_personel(df)
    assert list(hasil["negara"]) == ["B", "A"]  # C tanpa personel dilewati
    assert hasil.loc[0, "usd_ribu_per_personel"] == pytest.approx(298.0)
    assert hasil.loc[1, "usd_ribu_per_personel"] == pytest.approx(25.0)


def test_perubahan_tahunan_tahun_bolong_tidak_dibandingkan():
    df = pd.DataFrame({"tahun": [2022, 2020, 2021, 2024], "anggaran_rp_triliun": [121.0, 100.0, 110.0, 150.0],
                       "keyakinan": ["sedang"] * 3 + ["rendah"]})
    t = anggaran.perubahan_tahunan(df)
    assert list(t["tahun"]) == [2020, 2021, 2022, 2024]
    assert math.isnan(t.loc[0, "selisih"])
    assert t.loc[1, "selisih"] == 10.0 and round(t.loc[2, "selisih_persen"], 1) == 10.0
    assert math.isnan(t.loc[3, "selisih"])            # 2023 kosong, 2024 tidak dibandingkan dengan 2022
    assert t.loc[3, "keyakinan"] == "rendah"


def test_ringkas_alutsista_per_matra():
    df = pd.DataFrame({
        "matra": ["AU", "AD", "AL", "AL", "AU", "AU"],
        "alutsista": ["Rafale", "Leopard", "Scorpene", "KCR", "F-16", "Sukhoi"],
        "jumlah_perkiraan": [42, 103, 2, 4, 33, None],
        "status": ["dipesan 2022; pengiriman mulai 2026", "aktif", "dibangun", " Aktif", "aktif", "aktif"],
    })
    r = anggaran.ringkas_alutsista(df)
    assert list(r["matra"]) == ["AD", "AL", "AU"]
    au = r.set_index("matra").loc["AU"]
    assert au["jenis"] == 3 and au["unit_aktif"] == 33 and au["unit_pengadaan"] == 42 and au["tanpa_angka"] == 1
    al = r.set_index("matra").loc["AL"]
    assert al["unit_aktif"] == 4 and al["unit_pengadaan"] == 2
    assert anggaran.ringkas_alutsista(df.iloc[0:0]).empty
