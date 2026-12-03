"""Glosarium istilah geografi pertahanan.

APA: daftar istilah yang sering muncul di aplikasi beserta penjelasan singkatnya, plus pencarian yang
tidak peka huruf besar dan aksen. MENGAPA: banyak singkatan teknis di grafik dan tabel; pembaca baru
bisa langsung mencari artinya tanpa meninggalkan aplikasi.
"""
from __future__ import annotations

import unicodedata
from collections.abc import Mapping

GLOSARIUM: dict[str, str] = {
    'Matra': (
        'Cabang angkatan TNI: AD (darat), AL (laut), AU (udara), dan Gabungan.'
    ),
    'ALKI': (
        'Alur Laut Kepulauan Indonesia, tiga jalur laut yang boleh dilalui kapal asing melintasi perairan Indonesia.'
    ),
    'ZEE': (
        'Zona Ekonomi Eksklusif, 200 mil laut dari garis pangkal tempat negara berhak atas sumber daya laut.'
    ),
    'Pulau terluar': (
        'Pulau yang menjadi titik garis pangkal batas wilayah Indonesia.'
    ),
    'Alutsista': (
        'Alat utama sistem senjata, misalnya pesawat tempur, kapal perang, dan tank.'
    ),
    'Anggaran pertahanan': (
        'Belanja militer sebuah negara per tahun.'
    ),
    '% PDB': (
        'Anggaran pertahanan dibagi Produk Domestik Bruto; ukuran beban pertahanan terhadap ekonomi.'
    ),
    'SIPRI': (
        'Stockholm International Peace Research Institute, sumber data belanja militer dan transfer senjata.'
    ),
    'Pangkalan asing': (
        'Fasilitas militer negara lain di kawasan sekitar Indonesia.'
    ),
    'Ring radius': (
        'Lingkaran jarak dari sebuah titik untuk melihat jangkauan, misalnya 500 km dari pangkalan.'
    ),
    'Haversine': (
        'Rumus jarak lurus di permukaan bola bumi antara dua koordinat.'
    ),
    'Mil laut': (
        '1.852 meter; satuan jarak di laut.'
    ),
}


def normalkan(teks: str) -> str:
    """Huruf kecil, tanpa aksen, spasi dirapikan: "  Café " -> "cafe"."""
    teks = unicodedata.normalize("NFKD", str(teks or ""))
    teks = "".join(c for c in teks if not unicodedata.combining(c))
    return " ".join(teks.casefold().split())


def cari_istilah(kueri: str, glosarium: Mapping[str, str] | None = None) -> list[tuple[str, str]]:
    """Istilah yang cocok dengan kueri, sebagai daftar (istilah, penjelasan).

    Cocok di nama istilah didahulukan, lalu cocok di penjelasan; masing-masing urut abjad.
    Kueri kosong mengembalikan seluruh glosarium dalam urutan abjad.
    """
    glosarium = GLOSARIUM if glosarium is None else glosarium
    urut = sorted(glosarium.items(), key=lambda kv: normalkan(kv[0]))
    k = normalkan(kueri)
    if not k:
        return urut
    di_nama = [kv for kv in urut if k in normalkan(kv[0])]
    di_arti = [kv for kv in urut if k not in normalkan(kv[0]) and k in normalkan(kv[1])]
    return di_nama + di_arti
