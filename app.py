"""
app.py - WebGIS Pertahanan Indonesia
=====================================
Jalankan dengan:   streamlit run app.py

Alur besar file ini (baca dari atas ke bawah):
  1. Import library + konfigurasi halaman
  2. Muat data (CSV di folder data/)
  3. Sidebar: pilih lapisan, radius lingkaran, pangkalan asing yang dianalisis
  4. Hitung jarak (src/geo.py)
  5. Tampilkan: angka ringkasan -> tab peta / analisis jarak / statistik / data / cara kerja

Setiap bagian diberi komentar "APA" dan "MENGAPA". Penjelasan istilah ada di docs/BELAJAR.md.
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from streamlit_folium import st_folium

from src import (
    aksesibel, anggaran, cuplikan, dua_periode, ekspor_excel, geo, glosarium, halaman_cetak, kamus_data,
    kesegaran, klasemen, konsentrasi, laporan, muat_data, mulai_cepat, paket_data, panduan, pencarian,
    penyaring, sebaran, sitasi, tabel_silang, tautan, tren_periode,
)
from src.peta import LABEL_PULAU, WARNA_MATRA, WARNA_NEGARA, buat_peta, legenda_html

# ----------------------------------------------------------------------------
# 0. KONFIGURASI HALAMAN
# ----------------------------------------------------------------------------
st.set_page_config(page_title="WebGIS Pertahanan Indonesia", page_icon="🛡️", layout="wide")

DISCLAIMER = (
    "ℹ️ Semua titik di peta ini berasal dari **sumber publik** (Wikipedia, situs resmi, media, laporan "
    "think tank). Koordinat adalah perkiraan lokasi umum, bukan data operasional. Ini project edukasi "
    "dan portofolio, bukan dokumen resmi."
)
TEMPLATE = "plotly_white"


def rapikan(fig: go.Figure, tinggi: int = 420) -> go.Figure:
    """Gaya seragam untuk semua grafik Plotly: grid tipis, margin kecil, legenda di atas."""
    fig.update_layout(
        template=TEMPLATE,
        height=tinggi,
        margin=dict(l=10, r=20, t=70, b=10),
        title=dict(y=0.97, yanchor="top", x=0, xanchor="left", font=dict(size=15)),
        legend=dict(orientation="h", yanchor="bottom", y=1.0, xanchor="left", x=0, title=None),
        font=dict(family="system-ui, -apple-system, Segoe UI, sans-serif"),
    )
    fig.update_xaxes(showgrid=False, zeroline=False)
    fig.update_yaxes(gridcolor="#e6e6e6", zeroline=False)
    return fig


# ----------------------------------------------------------------------------
# 1. MUAT DATA (di-cache: CSV hanya dibaca sekali meskipun halaman dijalankan ulang)
# ----------------------------------------------------------------------------
@st.cache_data(show_spinner="Memuat semua berkas data…")
def muat_tabel_pencarian():
    """Semua berkas tabel di data/ sebagai teks, dimuat sekali untuk kotak 🔍 Cari di semua data."""
    return pencarian.muat_semua()


@st.cache_data(show_spinner="Memuat berkas data berwaktu…")
def muat_tabel_periode():
    """Berkas data yang punya kolom waktu, dimuat sekali untuk 📆 Bandingkan dua periode dan 📈 Tren per periode."""
    return dua_periode.muat_berkas_waktu()

@st.cache_data(show_spinner="Memuat berkas data berkategori…")
def muat_tabel_klasemen():
    """Berkas data yang punya kolom kategori, dimuat sekali untuk 🏆 Klasemen."""
    return klasemen.muat_berkas_kategori()


@st.cache_data(show_spinner="Memuat berkas data untuk disaring…")
def muat_tabel_penyaring():
    """Berkas data yang punya kolom yang bisa disaring, dimuat sekali untuk 🎛️ Saring tabel per kolom."""
    return penyaring.muat_berkas_tabel()

@st.cache_data(show_spinner="Memuat berkas data untuk tabel silang…")
def muat_tabel_silang():
    """Berkas data yang punya minimal dua sumbu kategori, dimuat sekali untuk 🧮 Tabel silang."""
    return tabel_silang.muat_berkas_silang()


@st.cache_data(show_spinner="Memuat berkas data untuk sebaran…")
def muat_tabel_sebaran():
    """Berkas data yang punya kolom angka, dimuat sekali untuk 📐 Sebaran & pencilan."""
    return sebaran.muat_berkas_sebaran()


@st.cache_data(show_spinner="Menyiapkan paket data…")
def muat_paket_data(tanda: tuple) -> tuple[list, bytes]:
    """Daftar isi + ZIP paket data; dihitung ulang hanya kalau ``paket_data.tanda_isi()`` berubah."""
    isi = paket_data.daftar_isi()
    return isi, paket_data.buat_zip(isi)


@st.cache_data(show_spinner="Memuat berkas data untuk dicetak…")
def muat_tabel_cetak(tanda: tuple) -> dict[str, pd.DataFrame]:
    """Semua berkas tabel di data/ untuk 🖨️ Halaman cetak; ``tanda`` berubah begitu isi foldernya berubah."""
    return ekspor_excel.muat_tabel_semua()


@st.cache_data(show_spinner="Menyusun halaman cetak…", max_entries=20)
def susun_halaman_cetak(tanda: tuple, berkas: str, kolom: tuple[str, ...], baris: int, tanggal) -> str:
    """HTML halaman cetak; disimpan supaya ringkasan kolomnya tidak dihitung ulang di setiap klik."""
    return halaman_cetak.buat_html(berkas, muat_tabel_cetak(tanda)[berkas], list(kolom), baris, tanggal)


@st.cache_data(show_spinner="Menyusun buku kerja Excel…")
def muat_ekspor_excel(tanda: tuple) -> tuple[list, bytes]:
    """Daftar isi + buku kerja Excel semua tabel; dihitung ulang hanya kalau ``paket_data.tanda_isi()`` berubah."""
    tabel = ekspor_excel.muat_tabel_semua()
    return ekspor_excel.daftar_isi(tabel), ekspor_excel.buat_excel(tabel)


@st.cache_data(show_spinner="Menyusun kamus data…")
def muat_kamus_data():
    """Ringkasan setiap kolom di semua berkas data, dibuat sekali untuk 📒 Kamus data."""
    return kamus_data.buat_kamus()


@st.cache_data
def ambil_data():
    return (
        muat_data.muat_markas_tni(),
        muat_data.muat_pulau_terluar(),
        muat_data.muat_alki(),
        muat_data.muat_pangkalan_asing(),
        muat_data.muat_anggaran_indonesia(),
        muat_data.muat_anggaran_kawasan(),
        muat_data.muat_alutsista(),
    )


@st.cache_data
def ambil_tabel_jarak(df_asing, df_tni, df_pulau):
    return geo.tabel_jarak(df_asing, df_tni, df_pulau)


df_tni_semua, df_pulau, df_alki, df_asing_semua, df_anggaran, df_kawasan, df_alutsista = ambil_data()

# ----------------------------------------------------------------------------
# 2. SIDEBAR: filter & pilihan
# ----------------------------------------------------------------------------
with st.sidebar:
    # APA: nilai awal filter bisa datang dari URL, dibaca sekali per sesi. MENGAPA: tautan yang dibagikan
    # membuka tampilan yang sama, dan URL rusak cukup diabaikan.
    if "params_awal" not in st.session_state:
        st.session_state.params_awal = st.query_params.to_dict()
    params_url = st.session_state.params_awal

    st.title("🛡️ WebGIS Pertahanan")
    st.caption("Peta interaktif markas TNI, perbatasan, dan pangkalan asing di kawasan.")

    st.subheader("Map layers")
    tampil = {
        "tni": st.checkbox("Markas TNI", True),
        "pulau": st.checkbox("Pulau terluar & perbatasan", True),
        "alki": st.checkbox("ALKI (alur laut)", True),
        "asing": st.checkbox("Pangkalan asing di kawasan", True),
        "lingkaran": st.checkbox("Lingkaran jarak dari pangkalan asing", True),
    }

    st.subheader("Filter")
    matra = st.multiselect("Matra TNI", ["AD", "AL", "AU", "Gabungan"], default=tautan.baca_daftar(
        params_url, "matra", ["AD", "AL", "AU", "Gabungan"], ["AD", "AL", "AU", "Gabungan"]))
    negara_pilihan = st.multiselect(
        "Negara operator pangkalan asing",
        sorted(df_asing_semua["negara"].unique()),
        default=tautan.baca_daftar(params_url, "negara", sorted(df_asing_semua["negara"].unique()),
                                   sorted(df_asing_semua["negara"].unique())),
    )
    radius_km = st.multiselect("Ring radius (km)", [250, 500, 1000, 1500],
                               default=tautan.baca_daftar(params_url, "ring", [250, 500, 1000, 1500], [500, 1000]))

    st.subheader("Distance analysis")
    nama_terpilih = st.selectbox(
        "Pilih satu pangkalan asing",
        (pilihan_pangkalan := ["(tidak ada)"] + df_asing_semua.sort_values("nama")["nama"].tolist()),
        index=pilihan_pangkalan.index(tautan.baca_pilihan(params_url, "pangkalan", pilihan_pangkalan, "(tidak ada)")),
        help="Peta akan menarik garis ke markas TNI dan pulau terluar terdekat.",
    )

    # APA: filter aktif ditulis ke URL. MENGAPA: alamat halaman bisa disalin untuk membagikan tampilan ini;
    # nilai bawaan tidak ditulis supaya tautan tetap pendek.
    nilai_url = {"matra": matra, "negara": negara_pilihan, "ring": radius_km, "pangkalan": nama_terpilih}
    bawaan_url = {"matra": ["AD", "AL", "AU", "Gabungan"], "negara": sorted(df_asing_semua["negara"].unique()),
                  "ring": [500, 1000], "pangkalan": "(tidak ada)"}
    tautan.terapkan(st.query_params, tautan.buat_params(nilai_url, bawaan_url), list(bawaan_url))
    st.caption("🔗 Filter tersimpan di alamat halaman. Salin URL untuk membagikan tampilan ini.")

    mode_belajar = st.toggle("🎓 Learning mode", value=False, help="Tampilkan rumus dan potongan kode di setiap bagian.")
    st.caption("Data publik, koordinat perkiraan. Lihat tab *Data & Sumber*.")

# APA: terapkan filter. MENGAPA: df_*_semua tetap utuh agar angka pembanding tidak ikut berubah.
df_tni = df_tni_semua[df_tni_semua["matra"].isin(matra)]
df_asing = df_asing_semua[df_asing_semua["negara"].isin(negara_pilihan)]

# ----------------------------------------------------------------------------
# 3. HITUNG: jarak dari pangkalan terpilih
# ----------------------------------------------------------------------------
terpilih = tni_terdekat = pulau_terdekat = None
jarak_tni = jarak_pulau = None
if nama_terpilih != "(tidak ada)":
    terpilih = df_asing_semua[df_asing_semua["nama"] == nama_terpilih].iloc[0]
    if not df_tni.empty:
        tni_terdekat, jarak_tni = geo.titik_terdekat(terpilih["lat"], terpilih["lon"], df_tni)
    pulau_terdekat, jarak_pulau = geo.titik_terdekat(terpilih["lat"], terpilih["lon"], df_pulau)

tabel_jarak = ambil_tabel_jarak(df_asing_semua, df_tni_semua, df_pulau)

# ----------------------------------------------------------------------------
# 4. HEADER + ANGKA RINGKASAN
# ----------------------------------------------------------------------------
st.title("🛡️ WebGIS Pertahanan Indonesia")
st.markdown(
    "Peta interaktif **markas TNI**, **pulau terluar & perbatasan**, **ALKI**, dan **pangkalan militer asing "
    "di kawasan** lengkap dengan lingkaran jarak dan analisis pangkalan TNI terdekat."
)

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Markas TNI di peta", len(df_tni), help="Kodam, Koarmada, Lantamal, Lanud, Kogabwilhan")
k2.metric("Pulau terluar & pos batas", len(df_pulau))
k3.metric("Pangkalan asing di kawasan", len(df_asing))
k4.metric("Negara operator", df_asing["negara"].nunique())
paling_dekat = tabel_jarak.iloc[0]
k5.metric("Asing terdekat ke batas RI", f"{paling_dekat['jarak_pulau_km']:,} km", help=f"{paling_dekat['nama']} → {paling_dekat['pulau_terdekat']}")

# APA: tanggal terakhir tiap dataset + umurnya, ringkasannya tampil di sidebar.
# MENGAPA: pembaca langsung tahu seberapa baru data yang dilihat, dan pipeline pembaruan
# yang macet cepat terlihat.
KESEGARAN = [
    kesegaran.ringkas_dataset("Anggaran pertahanan Indonesia", df_anggaran["tahun"], "tahunan", jenis="tahun"),
    kesegaran.ringkas_dataset("Belanja militer kawasan (SIPRI)", [2024], "statis", jenis="tahun", baris=len(df_kawasan)),
]
st.sidebar.caption(kesegaran.teks_lencana(KESEGARAN[0]))
tampil_tips = st.sidebar.toggle("💡 Tips per tab", value=True,
                                 help="Satu tips singkat di atas setiap tab, berganti setiap hari.")


def tampilkan_tip(label: str) -> None:
    """Satu tips singkat di atas tab, berganti setiap hari (lihat src/panduan.py)."""
    tip = panduan.tip_hari_ini(label) if tampil_tips else None
    if tip:
        st.caption(panduan.teks_tip(tip))


LABEL_TAB = ["🗺️ Map", "📏 Distance analysis", "📊 Stats", "📋 Data & Sources", "🧭 How it works"]
# APA: tiga langkah pertama untuk pengunjung baru (lihat src/mulai_cepat.py). MENGAPA: aplikasi ini punya
# banyak tab; pengunjung yang baru datang langsung tahu harus mulai dari mana.
with st.expander(mulai_cepat.JUDUL, expanded=False):
    st.markdown(mulai_cepat.teks_mulai(LABEL_TAB))
tab_peta, tab_jarak, tab_stat, tab_data, tab_cara = st.tabs(LABEL_TAB)

# ----------------------------------------------------------------------------
# 5a. TAB PETA
# ----------------------------------------------------------------------------
with tab_peta:
    tampilkan_tip(LABEL_TAB[0])
    if terpilih is not None:
        c1, c2, c3 = st.columns(3)
        c1.info(f"**Terpilih:** {terpilih['nama']}  \n{terpilih['negara_operator']} · {terpilih['jenis']}")
        if tni_terdekat is not None:
            c2.success(f"**Markas TNI terdekat:** {tni_terdekat['nama']}  \n≈ **{jarak_tni:,.0f} km** ke arah {geo.arah_kompas(terpilih['lat'], terpilih['lon'], tni_terdekat['lat'], tni_terdekat['lon'])}")
        c3.warning(f"**Batas terdekat:** {pulau_terdekat['nama']}  \n≈ **{jarak_pulau:,.0f} km** ({LABEL_PULAU[pulau_terdekat['jenis']].lower()})")

    peta = buat_peta(df_tni, df_pulau, df_alki, df_asing, tampil, radius_km, terpilih, tni_terdekat, pulau_terdekat)
    # returned_objects=[] -> klik di peta TIDAK memicu rerun (lebih ringan)
    st_folium(peta, height=600, use_container_width=True, returned_objects=[])
    st.markdown(legenda_html(), unsafe_allow_html=True)
    st.caption(DISCLAIMER)

    if mode_belajar:
        with st.expander("🎓 Di balik peta ini"):
            st.markdown(
                """
Peta dibangun di `src/peta.py` dengan **Folium** (pembungkus Python untuk Leaflet.js).
Polanya selalu sama: buat `folium.Map`, buat `FeatureGroup` per lapisan, tambahkan marker ke grup, lalu
`LayerControl` agar pengguna dapat mematikan lapisan langsung dari peta.

```python
m = folium.Map(location=[-2, 118], zoom_start=5)
fg = folium.FeatureGroup(name="Markas TNI")
for _, b in df_tni.iterrows():
    folium.CircleMarker([b["lat"], b["lon"]], radius=7, fill_color=WARNA_MATRA[b["matra"]],
                        tooltip=b["nama"]).add_to(fg)
fg.add_to(m)
folium.LayerControl().add_to(m)
```

Lingkaran jarak memakai `folium.Circle(radius=meter)`: radius dalam **meter**, sehingga 500 km = 500.000.
Di Streamlit, peta ditempel dengan `st_folium(m, returned_objects=[])`.
"""
            )

# ----------------------------------------------------------------------------
# 5b. TAB ANALISIS JARAK
# ----------------------------------------------------------------------------
with tab_jarak:
    tampilkan_tip(LABEL_TAB[1])
    st.subheader("Seberapa dekat tiap pangkalan asing ke wilayah Indonesia?")
    st.markdown(
        "Untuk setiap pangkalan asing dihitung **jarak garis lurus** (great-circle) ke markas TNI terdekat dan ke "
        "pulau terluar / pos perbatasan terdekat. Angka ini **bukan** penilaian ancaman, melainkan sekadar geometri."
    )
    tabel_tampil = tabel_jarak[tabel_jarak["nama"].isin(df_asing["nama"])].copy()
    tabel_tampil["negara"] = tabel_tampil["negara_operator"].apply(geo.kelompok_negara)

    teratas = tabel_tampil.head(20).sort_values("jarak_pulau_km", ascending=True)
    fig = px.bar(
        teratas,
        x="jarak_pulau_km",
        y="nama",
        color="negara",
        orientation="h",
        color_discrete_map=WARNA_NEGARA,
        text="jarak_pulau_km",
        hover_data={"pulau_terdekat": True, "tni_terdekat": True, "jarak_tni_km": True, "negara": False},
        title="20 pangkalan asing terdekat ke pulau terluar / pos perbatasan Indonesia (km)",
        labels={"jarak_pulau_km": "Jarak ke batas terdekat (km)", "nama": "", "negara": "Negara"},
    )
    fig.update_traces(texttemplate="%{text:,} km", textposition="outside", cliponaxis=False)
    fig.update_layout(yaxis=dict(categoryorder="total descending", autorange="reversed"))
    fig.update_xaxes(range=[0, teratas["jarak_pulau_km"].max() * 1.2])
    aksesibel.tampilkan_grafik(st, "g1", rapikan(fig, 640), width="stretch")

    c1, c2 = st.columns(2)
    with c1:
        ringkas = (
            tabel_tampil.groupby("negara")
            .agg(jumlah=("nama", "count"), rata_rata_km=("jarak_pulau_km", "mean"), terdekat_km=("jarak_pulau_km", "min"))
            .round(0)
            .sort_values("terdekat_km")
            .reset_index()
        )
        fig2 = px.bar(
            ringkas, x="negara", y="jumlah", color="negara", color_discrete_map=WARNA_NEGARA, text="jumlah",
            title="Jumlah pangkalan asing per negara operator", labels={"jumlah": "Jumlah", "negara": ""},
        )
        fig2.update_traces(textposition="outside", cliponaxis=False)
        fig2.update_layout(showlegend=False)
        aksesibel.tampilkan_grafik(st, "g2", rapikan(fig2, 380), width="stretch")
    with c2:
        dalam = pd.DataFrame(
            {
                "Radius": ["≤ 500 km", "≤ 1.000 km", "> 1.000 km"],
                "Pangkalan asing": [
                    (tabel_tampil["jarak_pulau_km"] <= 500).sum(),
                    ((tabel_tampil["jarak_pulau_km"] > 500) & (tabel_tampil["jarak_pulau_km"] <= 1000)).sum(),
                    (tabel_tampil["jarak_pulau_km"] > 1000).sum(),
                ],
            }
        )
        fig3 = px.bar(dalam, x="Radius", y="Pangkalan asing", text="Pangkalan asing",
                      title="Pangkalan asing menurut jarak ke batas Indonesia",
                      color_discrete_sequence=["#b23a3a"])
        fig3.update_traces(textposition="outside", cliponaxis=False)
        aksesibel.tampilkan_grafik(st, "g3", rapikan(fig3, 380), width="stretch")

    st.markdown("**Tabel lengkap** (klik judul kolom untuk mengurutkan):")
    st.dataframe(
        tabel_tampil[["nama", "negara_operator", "jenis", "pulau_terdekat", "jarak_pulau_km", "tni_terdekat", "jarak_tni_km", "arah_ke_tni", "jumlah_tni_500km", "jumlah_tni_1000km"]]
        .rename(columns={
            "nama": "Pangkalan asing", "negara_operator": "Operator", "jenis": "Jenis",
            "pulau_terdekat": "Batas terdekat", "jarak_pulau_km": "Jarak ke batas (km)",
            "tni_terdekat": "Markas TNI terdekat", "jarak_tni_km": "Jarak ke TNI (km)", "arah_ke_tni": "Arah ke TNI",
            "jumlah_tni_500km": "Markas TNI ≤500 km", "jumlah_tni_1000km": "Markas TNI ≤1.000 km",
        }),
        width="stretch", hide_index=True, height=420,
    )
    st.info(
        "💡 **Cara baca:** pangkalan di Singapura dan Nicobar (India) secara geografis paling dekat, tapi keduanya negara "
        "mitra. Pos China di Spratly ada di 500–900 km dari Natuna, dan tidak ada markas TNI dalam radius 500 km dari "
        "pos-pos tersebut. Jarak hanya satu faktor; niat politik, jenis alutsista, dan aliansi jauh lebih menentukan."
    )

    st.subheader("Pulau terluar yang paling jauh dari markas TNI")
    if df_tni.empty:
        st.caption("Pilih minimal satu matra di sidebar untuk menghitung jarak ke markas TNI.")
    else:
        sepi = geo.pulau_jauh_dari_tni(df_pulau, df_tni, n=10)
        fig = px.bar(
            sepi.iloc[::-1], x="jarak_tni_km", y="nama", orientation="h", text="jarak_tni_km",
            hover_data={"provinsi": True, "tni_terdekat": True, "arah_ke_tni": True},
            color_discrete_sequence=["#b23a3a"],
            title="10 pulau terluar / pos perbatasan dengan markas TNI terdekat paling jauh (km)",
            labels={"jarak_tni_km": "Jarak ke markas TNI terdekat (km)", "nama": ""},
        )
        fig.update_traces(texttemplate="%{text:,} km", textposition="outside", cliponaxis=False)
        aksesibel.tampilkan_grafik(st, "g4", rapikan(fig, 400), width="stretch")
        st.caption("Hanya markas yang tercantum di dataset dan matra yang dipilih di sidebar; pos kecil (Posal, Satrad) "
                   "yang tidak tercatat bisa membuat jarak sebenarnya lebih pendek.")
    if mode_belajar:
        with st.expander("🎓 Rumus haversine di balik angka ini"):
            st.markdown("Jarak dua titik di permukaan bola (φ = lintang, λ = bujur dalam radian, R = 6.371 km):")
            st.latex(r"a = \sin^2\!\left(\tfrac{\Delta\varphi}{2}\right) + \cos\varphi_1 \cos\varphi_2 \sin^2\!\left(\tfrac{\Delta\lambda}{2}\right)")
            st.latex(r"d = 2R \cdot \operatorname{atan2}\left(\sqrt{a}, \sqrt{1-a}\right)")
            st.markdown(
                """
Kodenya di `src/geo.py`:

```python
from src import geo
geo.haversine_km(3.95, 108.38, 9.55, 112.89)   # Ranai -> Fiery Cross Reef ≈ 797 km
geo.titik_terdekat(9.55, 112.89, df_tni)       # (baris Lanal Ranai, 797.0)
```
Mengapa bukan Pythagoras biasa? Karena bumi bulat: 1° bujur di khatulistiwa ≈ 111 km, sedangkan di Oslo hanya ≈ 56 km.
"""
            )

# ----------------------------------------------------------------------------
# 5c. TAB STATISTIK
# ----------------------------------------------------------------------------
with tab_stat:
    tampilkan_tip(LABEL_TAB[2])
    st.subheader("Anggaran pertahanan Indonesia")
    c1, c2 = st.columns([3, 2])
    with c1:
        fig = px.bar(
            df_anggaran, x="tahun", y="anggaran_rp_triliun", text="anggaran_rp_triliun",
            color="keyakinan", color_discrete_map={"sedang": "#b23a3a", "rendah": "#e0a0a0"},
            title="Pagu anggaran Kementerian Pertahanan (Rp triliun)",
            labels={"anggaran_rp_triliun": "Rp triliun", "tahun": "", "keyakinan": "Keyakinan data"},
            hover_data={"catatan": True, "persen_pdb": True},
        )
        fig.update_traces(texttemplate="%{text:.0f}", textposition="outside", cliponaxis=False)
        fig.update_xaxes(dtick=1)
        aksesibel.tampilkan_grafik(st, "g5", rapikan(fig, 420), width="stretch")
    with c2:
        fig = px.line(df_anggaran, x="tahun", y="persen_pdb", markers=True, title="Anggaran pertahanan (% PDB, perkiraan)",
                      labels={"persen_pdb": "% PDB", "tahun": ""}, color_discrete_sequence=["#b23a3a"])
        fig.update_yaxes(range=[0, max(1.6, df_anggaran["persen_pdb"].max() * 1.2)])
        fig.update_xaxes(dtick=2)
        aksesibel.tampilkan_grafik(st, "g6", rapikan(fig, 420), width="stretch")
    st.caption("Angka pagu awal APBN (bukan realisasi), dibulatkan dari Nota Keuangan & liputan media. Nilai 2026 adalah usulan RAPBN; warna muda = keyakinan rendah.")
    tumbuh = anggaran.pertumbuhan_anggaran(df_anggaran)
    if tumbuh["tahun_awal"] is not None:
        st.metric(f"Pertumbuhan rata-rata per tahun (CAGR {tumbuh['tahun_awal']}–{tumbuh['tahun_akhir']})",
                  f"{tumbuh['cagr_persen']:.1f}%",
                  help="Dihitung dari tahun pertama ke tahun terakhir yang keyakinan datanya sedang/tinggi; usulan RAPBN tidak dipakai.")
    with st.expander("Perubahan anggaran dari tahun ke tahun"):
        yoy = anggaran.perubahan_tahunan(df_anggaran).dropna(subset=["selisih"])
        if yoy.empty:
            st.caption("Belum ada dua tahun berurutan untuk dibandingkan.")
        else:
            fig = px.bar(yoy, x="tahun", y="selisih_persen", text="selisih_persen",
                         color=yoy["selisih_persen"].map(lambda v: "Naik" if v >= 0 else "Turun"),
                         color_discrete_map={"Naik": "#b23a3a", "Turun": "#5b7fa6"},
                         title="Perubahan pagu dari tahun sebelumnya (%)",
                         labels={"selisih_persen": "% perubahan", "tahun": "", "color": ""},
                         hover_data={"selisih": ":.1f", "anggaran_rp_triliun": ":.1f"})
            fig.update_traces(texttemplate="%{text:+.1f}%", textposition="outside", cliponaxis=False)
            fig.update_xaxes(dtick=1)
            aksesibel.tampilkan_grafik(st, "g7", rapikan(fig, 360), width="stretch")
            if yoy.iloc[-1].get("keyakinan") == "rendah":
                st.caption(f"Angka {int(yoy.iloc[-1]['tahun'])} masih usulan (keyakinan rendah), bukan pagu yang sudah disahkan.")

    st.subheader("Perbandingan kawasan (2024)")
    c1, c2 = st.columns(2)
    urut = df_kawasan.sort_values("belanja_usd_miliar_2024", ascending=True)
    warna_negara_stat = {n: ("#b23a3a" if n == "Indonesia" else "#c9c3bb") for n in urut["negara"]}
    with c1:
        fig = px.bar(urut, x="belanja_usd_miliar_2024", y="negara", orientation="h", text="belanja_usd_miliar_2024",
                     color="negara", color_discrete_map=warna_negara_stat, log_x=True,
                     title="Belanja militer 2024 (US$ miliar, skala log)",
                     labels={"belanja_usd_miliar_2024": "US$ miliar", "negara": ""})
        fig.update_traces(texttemplate="%{text:,.1f}", textposition="outside", cliponaxis=False)
        fig.update_layout(showlegend=False)
        aksesibel.tampilkan_grafik(st, "g8", rapikan(fig, 440), width="stretch")
    with c2:
        urut2 = df_kawasan.sort_values("persen_pdb_2024", ascending=True)
        fig = px.bar(urut2, x="persen_pdb_2024", y="negara", orientation="h", text="persen_pdb_2024",
                     color="negara", color_discrete_map=warna_negara_stat,
                     title="Belanja militer 2024 (% PDB)", labels={"persen_pdb_2024": "% PDB", "negara": ""})
        fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside", cliponaxis=False)
        fig.update_layout(showlegend=False)
        fig.update_xaxes(range=[0, urut2["persen_pdb_2024"].max() * 1.25])
        aksesibel.tampilkan_grafik(st, "g9", rapikan(fig, 440), width="stretch")
    per_personel = anggaran.belanja_per_personel(df_kawasan).iloc[::-1]
    fig = px.bar(per_personel, x="usd_ribu_per_personel", y="negara", orientation="h", text="usd_ribu_per_personel",
                 color="negara", color_discrete_map=warna_negara_stat,
                 title="Belanja militer per personel aktif, 2024 (US$ ribu per orang)",
                 labels={"usd_ribu_per_personel": "US$ ribu per personel", "negara": ""})
    fig.update_traces(texttemplate="%{text:,.0f}", textposition="outside", cliponaxis=False)
    fig.update_layout(showlegend=False)
    aksesibel.tampilkan_grafik(st, "g10", rapikan(fig, 420), width="stretch")
    st.caption("Belanja dibagi jumlah personel aktif (IISS). Angka besar biasanya berarti militer kecil berteknologi tinggi; "
               "angka kecil berarti sebagian besar anggaran habis untuk gaji pasukan yang besar.")
    st.info(
        "💡 Secara nominal Indonesia nomor dua di ASEAN setelah Singapura, tapi secara **% PDB** termasuk yang paling rendah "
        "di kawasan (di bawah 1%). Skala log dipakai di grafik kiri karena China 30× lebih besar dari Indonesia; tanpa log, "
        "batang negara ASEAN tidak kelihatan."
    )

    st.subheader("Alutsista utama per matra (perkiraan publik)")
    ringkas_alut = anggaran.ringkas_alutsista(df_alutsista)
    if not ringkas_alut.empty:
        c1, c2 = st.columns([3, 2])
        with c1:
            fig = px.bar(
                ringkas_alut.melt("matra", ["unit_aktif", "unit_pengadaan"], var_name="Status", value_name="Unit"),
                x="matra", y="Unit", color="Status", barmode="stack",
                color_discrete_map={"unit_aktif": "#b23a3a", "unit_pengadaan": "#e0a0a0"},
                title="Unit alutsista utama per matra (yang tercantum di tabel)",
                labels={"matra": ""},
            )
            fig.for_each_trace(lambda t: t.update(name={"unit_aktif": "Aktif", "unit_pengadaan": "Dipesan / dibangun"}[t.name]))
            fig.update_layout(legend_title=None)
            aksesibel.tampilkan_grafik(st, "g11", rapikan(fig, 320), width="stretch")
        with c2:
            st.dataframe(
                ringkas_alut.rename(columns={"matra": "Matra", "jenis": "Jenis", "unit_aktif": "Unit aktif",
                                             "unit_pengadaan": "Dipesan / dibangun", "tanpa_angka": "Jumlah tidak pasti"}),
                width="stretch", hide_index=True,
            )
    st.dataframe(df_alutsista.rename(columns={"matra": "Matra", "alutsista": "Alutsista", "jumlah_perkiraan": "Jumlah (perkiraan)", "status": "Status", "sumber": "Sumber"}),
                 width="stretch", hide_index=True)
    st.caption("Sumber: Wikipedia & liputan media; jumlah bisa berbeda dengan data resmi. Belanja militer: SIPRI Military Expenditure Database (pembulatan).")

    if mode_belajar:
        with st.expander("🎓 Mengapa memakai skala log?"):
            st.markdown(
                """
Jika satu nilai 30× lebih besar dari yang lain, grafik linear biasa membuat nilai kecil tampak seperti garis tipis.
Skala logaritmik menjadikan setiap "langkah" sumbu = dikali 10, sehingga 5, 50, dan 500 terlihat berjarak sama.

```python
px.bar(df, x="belanja", y="negara", log_x=True)
```
Konsekuensinya, pembaca harus sadar bahwa sumbunya logaritmik; karena itu ditulis di judul grafik.
"""
            )

# ----------------------------------------------------------------------------
# 5d. TAB DATA & SUMBER
# ----------------------------------------------------------------------------
with tab_data:
    tampilkan_tip(LABEL_TAB[3])
    st.subheader("Dataset")
    st.markdown(DISCLAIMER)
    pilih = st.radio("Select table", ["Markas TNI", "Pulau terluar & perbatasan", "Pangkalan asing", "ALKI", "Anggaran Indonesia", "Anggaran kawasan", "Alutsista"], horizontal=True)
    peta_df = {
        "Markas TNI": (df_tni_semua, "markas_tni.csv"),
        "Pulau terluar & perbatasan": (df_pulau, "pulau_terluar_perbatasan.csv"),
        "Pangkalan asing": (df_asing_semua, "pangkalan_asing.csv"),
        "ALKI": (df_alki, "alki.csv"),
        "Anggaran Indonesia": (df_anggaran, "anggaran_indonesia.csv"),
        "Anggaran kawasan": (df_kawasan, "anggaran_kawasan.csv"),
        "Alutsista": (df_alutsista, "alutsista.csv"),
    }
    df_pilih, nama_file = peta_df[pilih]
    kolom_config = {"url_sumber": st.column_config.LinkColumn("Sumber (link)")} if "url_sumber" in df_pilih.columns else None
    st.dataframe(df_pilih.replace("", "–"), width="stretch", hide_index=True, column_config=kolom_config, height=420)
    st.download_button("⬇️ Download CSV", df_pilih.to_csv(index=False).encode("utf-8"), file_name=nama_file, mime="text/csv")
    st.download_button("📝 Unduh laporan Markdown", laporan.laporan_markdown(df_tni_semua, df_anggaran, df_kawasan, df_alutsista).encode("utf-8"),
                       file_name="laporan_pertahanan.md", mime="text/markdown",
                       help="Markas per matra, anggaran dan pertumbuhannya, peringkat kawasan, dan alutsista per matra dalam format Markdown.")
    with st.expander("📣 Teks ringkas untuk dibagikan"):
        st.caption("Satu paragraf (maks. 280 karakter) yang merangkum data pertahanan. Salin dari kotak di bawah.")
        st.code(laporan.teks_bagikan(df_tni_semua, df_anggaran, df_kawasan), language=None)
    with st.expander("🩺 Cek kualitas data"):
        st.caption("Pemeriksaan otomatis: ID ganda, koordinat di luar Indonesia, tahun anggaran ganda atau terlewat, nilai tidak wajar, "
                   "alutsista tanpa angka. Baris berstatus *perhatian* perlu dicek sebelum angka dikutip.")
        st.dataframe(laporan.cek_kualitas(df_tni_semua, df_anggaran, df_alutsista), width="stretch", hide_index=True)

    st.subheader("Catatan kejujuran data")
    st.markdown(
        """
- **Semua data publik.** Tiap baris punya kolom `sumber` dan `url_sumber`. Tidak ada informasi yang tidak bisa dicari di internet.
- **Koordinat = perkiraan lokasi umum** (kota/pangkalan), cukup untuk peta skala nasional, bukan alamat persis.
- **ALKI digambar sebagai ilustrasi** garis tengah alur; koordinat resmi ada di PP No. 37/2002.
- **Daftar markas TNI mengikuti Wikipedia** dan bisa tertinggal dari reorganisasi terbaru (mis. pembentukan Kodam/Koarmada baru).
- **"Pangkalan asing di kawasan" adalah label netral.** Banyak di antaranya milik negara mitra Indonesia. Penilaian ancaman ada di README sebagai analisis pribadi, bukan bagian dari data.
- **Anggaran & alutsista** adalah angka pembulatan dari sumber sekunder; kolom `keyakinan` menandai yang perlu dicek ulang.
"""
    )

# ----------------------------------------------------------------------------
# 5e. TAB CARA KERJA
# ----------------------------------------------------------------------------
with tab_cara:
    tampilkan_tip(LABEL_TAB[4])
    # APA: cakupan dan umur setiap dataset. MENGAPA: rincian dari lencana 🕒 di sidebar.
    with st.expander("📅 Cakupan & kesegaran data"):
        st.caption("Tanggal terakhir tiap dataset dibanding hari ini. Status mengikuti jadwal pembaruan sumbernya: "
                   "🟢 sesuai jadwal, 🟡 mulai terlambat, 🔴 jauh lewat jadwal, ⚪ arsip yang memang tidak diperbarui.")
        st.dataframe(kesegaran.tabel_kesegaran(KESEGARAN), hide_index=True, width="stretch")
    # APA: kamus data per berkas dan kolom. MENGAPA: jenis, isi kosong, dan rentang tiap kolom kelihatan tanpa membuka
    # berkasnya; dokumen Markdown-nya bisa diunduh.
    with st.expander(kamus_data.JUDUL):
        st.caption(kamus_data.PENGANTAR)
        kamus = muat_kamus_data()
        if not kamus:
            st.info(kamus_data.TANPA_DATA)
        else:
            st.caption(kamus_data.teks_ringkasan(kamus))
            st.dataframe(pd.DataFrame(kamus_data.tabel_berkas(kamus)), hide_index=True, width="stretch")
            pilihan_kamus = st.selectbox("Berkas", [b.nama for b in kamus], key="kamus_berkas")
            berkas_kamus = next(b for b in kamus if b.nama == pilihan_kamus)
            st.dataframe(pd.DataFrame(kamus_data.tabel_kolom(berkas_kamus)), hide_index=True, width="stretch")
            st.download_button("⬇️ Unduh kamus data (.md)", kamus_data.teks_markdown(kamus),
                               kamus_data.NAMA_BERKAS, "text/markdown", key="unduh_kamus")
    # APA: sebaran satu kolom angka dan baris yang menyimpang. MENGAPA: satu nilai ekstrem cukup untuk menggeser rata-rata
    # dan skala grafik; median, kuartil, dan daftar pencilan menunjukkan baris mana yang perlu dicek lebih dulu.
    with st.expander(sebaran.JUDUL):
        st.caption(sebaran.PENGANTAR)
        sb_tabel = muat_tabel_sebaran()
        if not sb_tabel:
            st.info(sebaran.TANPA_DATA)
        else:
            sb_nama = list(sb_tabel)
            sb_berkas = st.selectbox(
                "Berkas data", sb_nama, key="sebaran_berkas",
                index=sb_nama.index(sebaran.BERKAS_CONTOH) if sebaran.BERKAS_CONTOH in sb_nama else 0,
            )
            sb_df = sb_tabel[sb_berkas]
            sb_opsi = sebaran.kolom_angka(sb_df)
            sb_awal = sebaran.kolom_bawaan(sb_df)
            sb_kiri, sb_kanan = st.columns(2)
            sb_kolom = sb_kiri.selectbox("Kolom angka", sb_opsi, key="sebaran_kolom",
                                         index=sb_opsi.index(sb_awal) if sb_awal in sb_opsi else 0)
            sb_pengali = sb_kanan.radio("Batas pencilan", sebaran.PILIHAN_PENGALI, horizontal=True,
                                        key="sebaran_pengali", format_func=sebaran.format_pengali)
            sb_hasil = sebaran.ringkas(sb_df, sb_kolom, sb_pengali)
            st.caption(sebaran.teks_ringkasan(sb_hasil))
            aksesibel.tampilkan_grafik(st, "sebaran", sebaran.grafik(sb_df, sb_hasil, template=TEMPLATE),
                                       width="stretch", key="grafik_sebaran")
            st.dataframe(pd.DataFrame(sebaran.tabel_statistik(sb_hasil)), hide_index=True, width="stretch")
            sb_luar = sebaran.pencilan(sb_df, sb_hasil)
            if sb_luar.empty:
                st.info(sebaran.TANPA_PENCILAN)
            else:
                st.dataframe(sb_luar, hide_index=True, width="stretch")
                st.download_button("⬇️ Unduh baris pencilan (.csv)", sebaran.csv_pencilan(sb_df, sb_hasil),
                                   sebaran.nama_berkas_csv(sb_berkas, sb_hasil), "text/csv", key="unduh_pencilan")
    # APA: tabel silang dua kolom kategori. MENGAPA: "berapa per X per Y?" butuh dua sumbu sekaligus, dan di spreadsheet
    # ini berarti pivot table manual yang mudah salah; di sini jumlah di tepi selalu utuh walau kategorinya dilipat.
    with st.expander(tabel_silang.JUDUL):
        st.caption(tabel_silang.PENGANTAR)
        ts_tabel = muat_tabel_silang()
        if not ts_tabel:
            st.info(tabel_silang.TANPA_DATA)
        else:
            ts_nama = list(ts_tabel)
            ts_berkas = st.selectbox(
                "Berkas data", ts_nama, key="silang_berkas",
                index=ts_nama.index(tabel_silang.BERKAS_CONTOH) if tabel_silang.BERKAS_CONTOH in ts_nama else 0,
            )
            ts_df = ts_tabel[ts_berkas]
            ts_baris_awal, ts_kolom_awal, ts_ukuran_awal, ts_angka_awal = tabel_silang.bawaan(ts_df)
            ts_sumbu = tabel_silang.kolom_silang(ts_df)
            ts_kiri, ts_kanan = st.columns(2)
            ts_baris = ts_kiri.selectbox("Baris", ts_sumbu, key="silang_baris", index=ts_sumbu.index(ts_baris_awal))
            ts_opsi_kolom = [s for s in ts_sumbu if s != ts_baris]
            ts_kolom = ts_kanan.selectbox("Kolom", ts_opsi_kolom, key="silang_kolom",
                                          index=ts_opsi_kolom.index(ts_kolom_awal) if ts_kolom_awal in ts_opsi_kolom else 0)
            ts_opsi_ukuran = tabel_silang.ukuran_tersedia(ts_df)
            ts_ukuran = ts_kiri.selectbox("Isi sel", ts_opsi_ukuran, key="silang_ukuran",
                                          index=ts_opsi_ukuran.index(ts_ukuran_awal))
            ts_angka = None
            if ts_ukuran != tabel_silang.BARIS:
                ts_opsi_angka = tabel_silang.kolom_angka(ts_df)
                ts_angka = ts_kanan.selectbox("Kolom angka", ts_opsi_angka, key="silang_angka",
                                              index=ts_opsi_angka.index(ts_angka_awal) if ts_angka_awal in ts_opsi_angka else 0)
            ts_maks = st.radio("Kategori per sumbu", tabel_silang.PILIHAN_MAKS, horizontal=True, key="silang_maks",
                               index=tabel_silang.PILIHAN_MAKS.index(tabel_silang.MAKS_KATEGORI))
            ts_hasil = tabel_silang.hitung(ts_df, ts_baris, ts_kolom, ts_ukuran, ts_angka, ts_maks)
            st.caption(tabel_silang.teks_ringkasan(ts_hasil))
            ts_mode = st.radio("Tampilan", tabel_silang.tampilan_tersedia(ts_hasil), horizontal=True, key="silang_tampilan")
            st.dataframe(tabel_silang.tabel_teks(ts_hasil, ts_mode), hide_index=True, width="stretch")
            if ts_hasil.jumlah_data:
                aksesibel.tampilkan_grafik(st, "silang", tabel_silang.grafik(ts_hasil, template=TEMPLATE),
                                           width="stretch", key="grafik_silang")
            st.download_button("⬇️ Unduh tabel silang (.csv)", tabel_silang.csv_silang(ts_hasil, ts_mode),
                               tabel_silang.nama_berkas_csv(ts_berkas, ts_hasil, ts_mode), "text/csv", key="unduh_silang")
    # APA: saring baris satu berkas data dengan syarat per kolom. MENGAPA: "tunjukkan hanya baris yang ..." adalah langkah
    # pertama sebelum menghitung apa pun, dan hasilnya harus bisa dibawa pulang sebagai CSV, bukan hanya dilihat di layar.
    with st.expander(penyaring.JUDUL):
        st.caption(penyaring.PENGANTAR)
        ps_tabel = muat_tabel_penyaring()
        if not ps_tabel:
            st.info(penyaring.TANPA_DATA)
        else:
            ps_nama = list(ps_tabel)
            ps_berkas = st.selectbox(
                "Berkas data", ps_nama, key="saring_berkas",
                index=ps_nama.index(penyaring.BERKAS_CONTOH) if penyaring.BERKAS_CONTOH in ps_nama else 0,
            )
            ps_df = ps_tabel[ps_berkas]
            ps_jenis = penyaring.jenis_kolom(ps_df)
            ps_kolom = st.multiselect("Kolom yang disaring", list(ps_jenis), key="saring_kolom",
                                      placeholder="pilih satu kolom atau lebih")
            ps_syarat = []
            for ps_k in ps_kolom:
                ps_seri = ps_df[ps_k]
                if ps_jenis[ps_k] == penyaring.ANGKA:
                    ps_bawah, ps_atas = penyaring.rentang(ps_seri)
                    if penyaring.bulat(ps_seri):
                        ps_bawah, ps_atas = int(ps_bawah), int(ps_atas)
                    if ps_bawah == ps_atas:
                        st.caption(f"{ps_k}: semua nilainya {penyaring.format_angka(ps_bawah)}, tidak perlu disaring.")
                        continue
                    ps_pilih = st.slider(f"{ps_k} (angka)", ps_bawah, ps_atas, (ps_bawah, ps_atas),
                                         key=f"saring_nilai_{ps_k}")
                    ps_syarat.append(penyaring.syarat_rentang(ps_k, *ps_pilih))
                elif ps_jenis[ps_k] == penyaring.KATEGORI:
                    ps_pilih = st.multiselect(f"{ps_k} (kategori)", penyaring.pilihan(ps_seri),
                                              key=f"saring_nilai_{ps_k}", placeholder="semua nilai")
                    if ps_pilih:
                        ps_syarat.append(penyaring.syarat_pilihan(ps_k, ps_pilih))
                else:
                    ps_kata = st.text_input(f"{ps_k} (teks)", key=f"saring_nilai_{ps_k}", placeholder="potongan kata")
                    if ps_kata.strip():
                        ps_syarat.append(penyaring.syarat_teks(ps_k, ps_kata))
            ps_hasil = penyaring.terapkan(ps_df, ps_syarat)
            st.caption(penyaring.teks_ringkasan(len(ps_df), len(ps_hasil), ps_syarat))
            if ps_syarat:
                st.dataframe(pd.DataFrame(penyaring.tabel_syarat(ps_syarat)), hide_index=True, width="stretch")
            st.dataframe(penyaring.tabel_tampil(ps_hasil), hide_index=True, width="stretch")
            if len(ps_hasil) > penyaring.MAKS_TAMPIL:
                st.caption(f"Hanya {penyaring.MAKS_TAMPIL} baris pertama yang tampil; berkas unduhannya memuat semua baris.")
            st.download_button("⬇️ Unduh hasil saringan (.csv)", penyaring.csv_hasil(ps_hasil),
                               penyaring.nama_berkas_csv(ps_berkas, ps_syarat), "text/csv", key="unduh_saringan")
    # APA: seberapa terpusat satu ukuran di segelintir kategori. MENGAPA: klasemen menunjukkan siapa yang terbesar, tetapi
    # belum menjawab apakah yang terbesar itu menguasai semuanya; diagram Pareto dan HHI menjawabnya dengan angka.
    with st.expander(konsentrasi.JUDUL):
        st.caption(konsentrasi.PENGANTAR)
        ks_tabel = muat_tabel_klasemen()
        if not ks_tabel:
            st.info(konsentrasi.TANPA_DATA)
        else:
            ks_nama = list(ks_tabel)
            ks_berkas = st.selectbox(
                "Berkas data", ks_nama, key="konsentrasi_berkas",
                index=ks_nama.index(konsentrasi.BERKAS_CONTOH) if konsentrasi.BERKAS_CONTOH in ks_nama else 0,
            )
            ks_df = ks_tabel[ks_berkas]
            ks_kategori_awal, ks_ukuran_awal, ks_angka_awal = konsentrasi.bawaan(ks_df)
            ks_opsi_kategori = klasemen.kolom_kategori(ks_df)
            ks_opsi_ukuran = [u for u in konsentrasi.UKURAN if u in klasemen.ukuran_tersedia(ks_df)]
            ks_kiri, ks_kanan = st.columns(2)
            ks_kategori = ks_kiri.selectbox("Kolom kategori", ks_opsi_kategori, key="konsentrasi_kategori",
                                            index=ks_opsi_kategori.index(ks_kategori_awal))
            ks_ukuran = ks_kanan.selectbox("Ukuran", ks_opsi_ukuran, key="konsentrasi_ukuran",
                                           index=ks_opsi_ukuran.index(ks_ukuran_awal))
            ks_angka = None
            if ks_ukuran == konsentrasi.TOTAL:
                ks_opsi_angka = klasemen.kolom_angka(ks_df)
                ks_angka = st.selectbox("Kolom angka", ks_opsi_angka, key="konsentrasi_angka",
                                        index=ks_opsi_angka.index(ks_angka_awal) if ks_angka_awal in ks_opsi_angka else 0)
            ks_target = st.radio("Target pangsa kumulatif (%)", konsentrasi.PILIHAN_TARGET, horizontal=True,
                                 key="konsentrasi_target", index=konsentrasi.PILIHAN_TARGET.index(konsentrasi.TARGET))
            try:
                ks_hasil = konsentrasi.hitung(ks_df, ks_kategori, ks_ukuran, ks_angka, ks_target)
            except ValueError as e:
                st.info(f"Konsentrasi tidak bisa dihitung: {e}.")
            else:
                st.caption(konsentrasi.teks_ringkasan(ks_hasil))
                aksesibel.tampilkan_grafik(st, "konsentrasi", konsentrasi.grafik(ks_hasil, template=TEMPLATE),
                                           deskripsi=konsentrasi.deskripsi(ks_hasil), width="stretch",
                                           key="grafik_konsentrasi")
                st.dataframe(pd.DataFrame(konsentrasi.tabel_kunci(ks_hasil)), hide_index=True, width="stretch")
                st.download_button("⬇️ Unduh semua kategori (.csv)", konsentrasi.csv_konsentrasi(ks_hasil),
                                   "konsentrasi.csv", "text/csv", key="unduh_konsentrasi")
    # APA: klasemen kategori menurut satu ukuran. MENGAPA: "siapa yang paling besar?" adalah pertanyaan pertama pada
    # tabel apa pun, dan jawabannya tidak boleh bergantung pada pengurutan manual di spreadsheet.
    with st.expander(klasemen.JUDUL):
        st.caption(klasemen.PENGANTAR)
        kl_tabel = muat_tabel_klasemen()
        if not kl_tabel:
            st.info(klasemen.TANPA_DATA)
        else:
            kl_nama = list(kl_tabel)
            kl_berkas = st.selectbox(
                "Berkas data", kl_nama, key="klasemen_berkas",
                index=kl_nama.index(klasemen.BERKAS_CONTOH) if klasemen.BERKAS_CONTOH in kl_nama else 0,
            )
            kl_df = kl_tabel[kl_berkas]
            kl_kategori_awal, kl_ukuran_awal, kl_angka_awal = klasemen.bawaan(kl_df)
            kl_opsi_kategori = klasemen.kolom_kategori(kl_df)
            kl_opsi_ukuran = klasemen.ukuran_tersedia(kl_df)
            kl_kiri, kl_kanan = st.columns(2)
            kl_kategori = kl_kiri.selectbox("Kolom kategori", kl_opsi_kategori, key="klasemen_kategori",
                                            index=kl_opsi_kategori.index(kl_kategori_awal))
            kl_ukuran = kl_kanan.selectbox("Ukuran", kl_opsi_ukuran, key="klasemen_ukuran",
                                           index=kl_opsi_ukuran.index(kl_ukuran_awal))
            kl_angka = None
            if kl_ukuran != klasemen.BARIS:
                kl_opsi_angka = klasemen.kolom_angka(kl_df)
                kl_angka = st.selectbox("Kolom angka", kl_opsi_angka, key="klasemen_angka",
                                        index=kl_opsi_angka.index(kl_angka_awal) if kl_angka_awal in kl_opsi_angka else 0)
            kl_kiri, kl_kanan = st.columns(2)
            kl_n = kl_kiri.radio("Tampilkan", klasemen.PILIHAN_N, horizontal=True, key="klasemen_n",
                                 index=klasemen.PILIHAN_N.index(klasemen.N_BAWAAN))
            kl_arah = kl_kanan.radio("Urutan", klasemen.ARAH, horizontal=True, key="klasemen_arah")
            kl_hasil = klasemen.susun(kl_df, kl_kategori, kl_ukuran, kl_angka, kl_n, kl_arah)
            st.caption(klasemen.teks_ringkasan(kl_hasil))
            if kl_hasil.baris:
                aksesibel.tampilkan_grafik(st, "klasemen", klasemen.grafik(kl_hasil, template=TEMPLATE),
                                           width="stretch", key="grafik_klasemen")
                st.dataframe(pd.DataFrame(klasemen.tabel_klasemen(kl_hasil)), hide_index=True, width="stretch")
    # APA: naik turunnya satu ukuran dari periode pertama sampai terakhir. MENGAPA: membandingkan dua periode bisa
    # menyesatkan kalau salah satunya kebetulan ekstrem; di sini kelihatan juga jeda data dan periode yang belum penuh.
    with st.expander(tren_periode.JUDUL):
        st.caption(tren_periode.PENGANTAR)
        tp_tabel = muat_tabel_periode()
        if not tp_tabel:
            st.info(tren_periode.TANPA_DATA)
        else:
            tp_nama = list(tp_tabel)
            tp_berkas = st.selectbox(
                "Berkas data", tp_nama, key="tren_berkas",
                index=tp_nama.index(tren_periode.BERKAS_CONTOH) if tren_periode.BERKAS_CONTOH in tp_nama else 0,
            )
            tp_df = tp_tabel[tp_berkas]
            tp_jenis = dua_periode.kolom_waktu(tp_df)
            tp_ukuran_awal, tp_angka_awal = tren_periode.bawaan(tp_df)
            tp_kiri, tp_kanan = st.columns(2)
            tp_waktu = tp_kiri.selectbox("Kolom waktu", list(tp_jenis), key="tren_waktu")
            tp_opsi_ukuran = tren_periode.ukuran_tersedia(tp_df)
            tp_ukuran = tp_kanan.selectbox("Ukuran", tp_opsi_ukuran, key="tren_ukuran",
                                           index=tp_opsi_ukuran.index(tp_ukuran_awal))
            tp_angka = None
            if tp_ukuran != tren_periode.BARIS:
                tp_opsi_angka = dua_periode.kolom_angka(tp_df)
                tp_angka = st.selectbox("Kolom angka", tp_opsi_angka, key="tren_angka",
                                        index=tp_opsi_angka.index(tp_angka_awal) if tp_angka_awal in tp_opsi_angka else 0)
            tp_kelompok, tp_isi = tren_periode.KELOMPOK_BAWAAN.get(tp_berkas, (tren_periode.SEMUA, None))
            tp_opsi_kelompok = [tren_periode.SEMUA, *klasemen.kolom_kategori(tp_df)]
            tp_kiri, tp_kanan = st.columns(2)
            tp_kelompok = tp_kiri.selectbox("Persempit menurut", tp_opsi_kelompok, key="tren_kelompok",
                                            index=tp_opsi_kelompok.index(tp_kelompok))
            if tp_kelompok != tren_periode.SEMUA:
                tp_opsi_isi = tren_periode.nilai_kelompok(tp_df, tp_kelompok)
                tp_isi = tp_kanan.selectbox("Hanya", tp_opsi_isi, key="tren_isi",
                                            index=tp_opsi_isi.index(tp_isi) if tp_isi in tp_opsi_isi else 0)
                tp_df = tren_periode.pilih_kelompok(tp_df, tp_kelompok, tp_isi)
            tp_satuan_awal = dua_periode.satuan_bawaan(dua_periode.ke_waktu(tp_df[tp_waktu], tp_jenis[tp_waktu]),
                                                       tp_jenis[tp_waktu])
            tp_opsi_satuan = tren_periode.satuan_tersedia(tp_jenis[tp_waktu])
            tp_kiri, tp_kanan = st.columns(2)
            tp_satuan = tp_kiri.radio("Satuan periode", tp_opsi_satuan, horizontal=True, key="tren_satuan",
                                      index=tp_opsi_satuan.index(tp_satuan_awal))
            tp_jendela = tp_kanan.radio("Rata-rata bergerak (periode)", tren_periode.PILIHAN_JENDELA, horizontal=True,
                                        key="tren_jendela", index=tren_periode.PILIHAN_JENDELA.index(tren_periode.JENDELA),
                                        help="1 berarti tanpa rata-rata bergerak")
            try:
                tp_hasil = tren_periode.susun(tp_df, tp_waktu, tp_satuan, tp_ukuran, tp_angka, tp_jendela)
            except ValueError as e:
                st.info(f"Tren tidak bisa dihitung: {e}.")
            else:
                st.caption(tren_periode.teks_ringkasan(tp_hasil))
                aksesibel.tampilkan_grafik(st, "tren_periode", tren_periode.grafik(tp_hasil, template=TEMPLATE),
                                           deskripsi=tren_periode.deskripsi(tp_hasil), width="stretch",
                                           key="grafik_tren_periode")
                st.dataframe(pd.DataFrame(tren_periode.tabel_tren(tp_hasil)), hide_index=True, width="stretch")
                st.download_button("⬇️ Unduh semua periode (.csv)", tren_periode.csv_tren(tp_hasil),
                                   "tren_per_periode.csv", "text/csv", key="unduh_tren")
    # APA: dua periode dari satu berkas data berdampingan. MENGAPA: pertanyaan "dibanding periode sebelumnya naik
    # atau turun?" bisa dijawab langsung dari data yang ada, tanpa mengunduh dan mengolahnya di spreadsheet.
    with st.expander(dua_periode.JUDUL):
        st.caption(dua_periode.PENGANTAR)
        bp_tabel = muat_tabel_periode()
        if not bp_tabel:
            st.info(dua_periode.TANPA_DATA)
        else:
            bp_nama = list(bp_tabel)
            bp_berkas = st.selectbox(
                "Berkas data", bp_nama, key="periode_berkas",
                index=bp_nama.index(dua_periode.BERKAS_CONTOH) if dua_periode.BERKAS_CONTOH in bp_nama else 0,
            )
            bp_df = bp_tabel[bp_berkas]
            bp_jenis = dua_periode.kolom_waktu(bp_df)
            bp_kolom = st.selectbox("Kolom waktu", list(bp_jenis), key="periode_kolom")
            bp_waktu = dua_periode.ke_waktu(bp_df[bp_kolom], bp_jenis[bp_kolom])
            bp_satuan = st.radio(
                "Satuan periode", dua_periode.SATUAN, horizontal=True, key="periode_satuan",
                index=dua_periode.SATUAN.index(dua_periode.satuan_bawaan(bp_waktu, bp_jenis[bp_kolom])),
            )
            bp_daftar = dua_periode.daftar_periode(bp_waktu, bp_satuan)
            bp_bawaan = dua_periode.periode_bawaan(bp_daftar)
            if bp_bawaan is None:
                st.info(dua_periode.TANPA_DATA)
            else:
                bp_label = [p.label for p in bp_daftar]
                bp_kiri, bp_kanan = st.columns(2)
                bp_a = dua_periode.cari_periode(bp_daftar, bp_kiri.selectbox(
                    "Periode A", bp_label, index=bp_label.index(bp_bawaan[0].label), key="periode_a"))
                bp_b = dua_periode.cari_periode(bp_daftar, bp_kanan.selectbox(
                    "Periode B", bp_label, index=bp_label.index(bp_bawaan[1].label), key="periode_b"))
                bp_baris = dua_periode.bandingkan(bp_df, bp_kolom, bp_a, bp_b)
                st.caption(dua_periode.teks_ringkasan(bp_baris, bp_a.label, bp_b.label))
                st.dataframe(pd.DataFrame(dua_periode.tabel_banding(bp_baris, bp_a.label, bp_b.label)),
                             hide_index=True, width="stretch")
    # APA: satu kotak pencarian untuk semua berkas data. MENGAPA: pertanyaan "kata ini ada di berkas mana?" tidak perlu
    # membuka berkas satu per satu.
    with st.expander(pencarian.JUDUL):
        st.caption(pencarian.PENGANTAR)
        kata_cari = st.text_input("Kata kunci", placeholder=f"contoh: {pencarian.CONTOH}", key="cari_data")
        if kata_cari.strip():
            tabel_cari = muat_tabel_pencarian()
            hasil_cari = pencarian.cari(tabel_cari, kata_cari)
            (st.success if hasil_cari else st.info)(pencarian.teks_ringkasan(hasil_cari, kata_cari, len(tabel_cari)))
            if hasil_cari:
                st.dataframe(pd.DataFrame(pencarian.tabel_hasil(hasil_cari)), hide_index=True, width="stretch")
                for cocokan in hasil_cari:
                    st.markdown(pencarian.contoh_markdown(cocokan, kata_cari))
    with st.expander(cuplikan.JUDUL):
        st.caption(cuplikan.PENGANTAR)
        cuplikan_lama = cuplikan.muat_cuplikan()
        if cuplikan_lama is None:
            st.info(cuplikan.TANPA_CUPLIKAN)
        else:
            daftar_perubahan = cuplikan.bandingkan(cuplikan_lama, cuplikan.buat_cuplikan())
            pesan = st.warning if cuplikan.ada_perubahan(daftar_perubahan) else st.success
            pesan(cuplikan.teks_ringkasan(daftar_perubahan, cuplikan_lama.get("dibuat")))
            st.dataframe(pd.DataFrame(cuplikan.tabel_perubahan(daftar_perubahan)), hide_index=True, width="stretch")

    # APA: satu berkas data sebagai halaman HTML A4 yang siap dicetak. MENGAPA: mencetak aplikasinya langsung ikut
    # membawa menu dan tombol, dan tabelnya terpotong di tepi layar.
    with st.expander(halaman_cetak.JUDUL):
        st.caption(halaman_cetak.PENGANTAR)
        tabel_cetak = muat_tabel_cetak(paket_data.tanda_isi())
        if not tabel_cetak:
            st.info(halaman_cetak.TANPA_DATA)
        else:
            hc_nama = list(tabel_cetak)
            hc_berkas = st.selectbox(
                "Berkas data", hc_nama, key="cetak_berkas",
                index=hc_nama.index(halaman_cetak.BERKAS_CONTOH) if halaman_cetak.BERKAS_CONTOH in hc_nama else 0,
            )
            hc_df = tabel_cetak[hc_berkas]
            hc_kolom = st.multiselect("Kolom yang dicetak", list(hc_df.columns), halaman_cetak.kolom_bawaan(hc_df),
                                      key="cetak_kolom")
            hc_baris = st.radio("Baris pertama yang dicetak", halaman_cetak.PILIHAN_BARIS, horizontal=True,
                                index=halaman_cetak.PILIHAN_BARIS.index(halaman_cetak.BARIS_BAWAAN), key="cetak_baris")
            try:
                hc_cetak = halaman_cetak.siapkan(hc_df, hc_kolom, hc_baris)
            except ValueError as e:
                st.info(f"Halaman belum bisa dibuat: {e}.")
            else:
                st.caption(halaman_cetak.teks_ringkasan(hc_df, hc_cetak))
                st.download_button("⬇️ Unduh halaman cetak (.html)",
                                   susun_halaman_cetak(paket_data.tanda_isi(), hc_berkas, tuple(hc_kolom), hc_baris,
                                                       sitasi.hari_ini()),
                                   halaman_cetak.nama_berkas_html(hc_berkas), "text/html", key="unduh_cetak")

    # APA: semua berkas tabel di data/ dalam satu buku kerja Excel, satu lembar per berkas plus lembar Daftar isi.
    # MENGAPA: banyak orang lebih nyaman mengolah angka di spreadsheet daripada membuka belasan CSV satu per satu.
    with st.expander(ekspor_excel.JUDUL):
        st.caption(ekspor_excel.PENGANTAR)
        daftar_excel, buku_excel = muat_ekspor_excel(paket_data.tanda_isi())
        st.caption(ekspor_excel.teks_ringkasan(daftar_excel))
        if daftar_excel:
            st.dataframe(ekspor_excel.tabel_daftar(daftar_excel), hide_index=True, width="stretch")
            st.download_button("⬇️ Unduh semua tabel (.xlsx)", buku_excel, ekspor_excel.nama_berkas_excel(),
                               "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", key="unduh_excel")

    # APA: semua berkas data plus kamus, sumber, sitasi, dan lisensi dalam satu ZIP. MENGAPA: orang yang ingin
    # mengolah ulang angkanya cukup mengunduh sekali, lalu bisa mengecek keasliannya lewat MANIFEST.csv.
    with st.expander(paket_data.JUDUL):
        st.caption(paket_data.PENGANTAR)
        isi_paket, zip_paket = muat_paket_data(paket_data.tanda_isi())
        st.caption(paket_data.teks_ringkasan(isi_paket))
        st.dataframe(pd.DataFrame(paket_data.tabel_isi(isi_paket)), hide_index=True, width="stretch")
        if isi_paket:
            st.download_button("⬇️ Unduh paket data (.zip)", zip_paket, paket_data.nama_berkas_zip(), "application/zip",
                               key="unduh_paket_data")

    # APA: glosarium yang bisa dicari. MENGAPA: banyak singkatan teknis; pembaca baru bisa langsung mencari artinya.
    with st.expander(sitasi.JUDUL):
        st.markdown(sitasi.PENGANTAR)
        gaya_sitasi = st.radio("Gaya kutipan", sitasi.GAYA, horizontal=True, key="gaya_sitasi")
        tanggal_akses = sitasi.hari_ini()
        st.code(sitasi.sitasi_proyek(gaya_sitasi, tanggal_akses), language=sitasi.bahasa_kode(gaya_sitasi),
                wrap_lines=True)
        st.markdown("**Sumber data asli**")
        st.dataframe(pd.DataFrame(sitasi.tabel_sumber()), hide_index=True, width="stretch",
                     column_config={"Tautan": st.column_config.LinkColumn("Tautan")})
        st.code(sitasi.sitasi_sumber(gaya_sitasi, tanggal_akses), language=sitasi.bahasa_kode(gaya_sitasi),
                wrap_lines=True)
        st.download_button("⬇️ Unduh semua kutipan (.bib)", sitasi.berkas_bib(tanggal_akses),
                           sitasi.nama_berkas_bib(), "application/x-bibtex", key="unduh_bib")
    with st.expander("💡 Semua tips"):
        st.caption("Tips yang sama tampil bergiliran di atas setiap tab, satu per hari.")
        st.markdown(panduan.tips_markdown(LABEL_TAB))
    with st.expander("📖 Glosarium istilah"):
        kueri_istilah = st.text_input("Cari istilah", placeholder="contoh: ALKI", key="cari_istilah")
        hasil_istilah = glosarium.cari_istilah(kueri_istilah)
        if not hasil_istilah:
            st.caption("Istilah tidak ditemukan. Coba kata lain.")
        for istilah, arti in hasil_istilah:
            st.markdown(f"**{istilah}**: {arti}")

    st.subheader("Alur data → rumus → peta")
    st.graphviz_chart(
        """
digraph G {
  rankdir=LR; node [shape=box, style="rounded,filled", fillcolor="#f0efec", fontname="sans-serif", fontsize=11];
  csv  [label="data/*.csv\n(7 file, tiap baris ada sumber)"];
  muat [label="src/muat_data.py\nbaca CSV, validasi koordinat"];
  geo  [label="src/geo.py\nhaversine, titik terdekat,\njumlah dalam radius"];
  peta [label="src/peta.py\nFolium: lapisan, marker,\nlingkaran, garis"];
  app  [label="app.py\nsidebar, tab, grafik Plotly"];
  user [label="Browser\n(Streamlit)", fillcolor="#e8d9d9"];
  csv -> muat -> geo -> app; muat -> peta -> app; app -> user; user -> app [label="geser/klik → rerun", fontsize=9];
}
"""
    )
    st.markdown(
        """
| Langkah | File | Yang terjadi |
|---|---|---|
| 1 | `data/*.csv` | Data mentah: markas TNI, pulau terluar, ALKI, pangkalan asing, anggaran. Satu baris = satu objek + sumber. |
| 2 | `src/muat_data.py` | Baca CSV jadi DataFrame pandas, isi kosong → "", tolak koordinat di luar Indonesia. |
| 3 | `src/geo.py` | Rumus **haversine** (jarak di bola), **titik terdekat**, **hitung dalam radius**, **arah kompas**. Murni Python, dites di `tests/`. |
| 4 | `src/peta.py` | Bangun peta Folium: tiap kategori jadi *FeatureGroup* supaya bisa dimatikan dari peta. |
| 5 | `app.py` | Sidebar → filter → hitung → tampilkan. Setiap interaksi menjalankan ulang file dari atas. |

**Konsep GIS yang dipakai**

- **Koordinat geografis** (lintang/bujur, derajat desimal, WGS84). Lintang negatif = selatan khatulistiwa.
- **Layer / lapisan**: peta disusun dari lapisan terpisah (titik, garis, lingkaran) yang bisa dinyalakan satu-satu.
- **Buffer**: lingkaran radius X km dari sebuah titik. Di sini dipakai untuk "jangkauan" ilustratif dari pangkalan.
- **Nearest-neighbour**: mencari objek terdekat dengan menghitung jarak ke semua kandidat lalu ambil minimum.
- **Tile map**: gambar latar peta diambil per kotak kecil dari server (CartoDB), sedangkan titik-titik kita digambar di atasnya.
"""
    )
    st.caption(DISCLAIMER)
