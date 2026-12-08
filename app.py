import streamlit as st
import json
import textwrap
import pandas as pd
import altair as alt
from html import escape
from pathlib import Path

# =====================================================
# 1. KONFIGURASI HALAMAN
# =====================================================

st.set_page_config(
    page_title="Dashboard Klasifikasi Perawatan Gigi",
    page_icon=":material/dentistry:",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================================
# 2. LOKASI FILE PENELITIAN
# =====================================================

BASE_DIR = Path(__file__).parent

FOLDER_HASIL = (
    BASE_DIR
    / "hasil_penelitian"
    / "Hasil_XGBoost_Final"
)

FOLDER_DATASET = FOLDER_HASIL / "Dataset"
FOLDER_EVALUASI = FOLDER_HASIL / "Evaluasi"
FOLDER_SHAP = FOLDER_HASIL / "SHAP"

FILE_JSON = FOLDER_HASIL / "Ringkasan_Ekspor.json"

FILE_DATASET = (
    FOLDER_DATASET / "Dataset_Analisis.csv"
)

FILE_METRIK = (
    FOLDER_EVALUASI / "Metrik_Evaluasi.xlsx"
)

FILE_REPORT = (
    FOLDER_EVALUASI / "Classification_Report.xlsx"
)

FILE_CM_PNG = (
    FOLDER_EVALUASI / "Confusion_Matrix.png"
)

FILE_CM_XLSX = (
    FOLDER_EVALUASI / "Confusion_Matrix.xlsx"
)

FILE_PENGULANGAN = (
    FOLDER_EVALUASI / "Evaluasi_20_Pengulangan.csv"
)

FILE_RINGKASAN_20 = (
    FOLDER_EVALUASI
    / "Ringkasan_Evaluasi_20_Pengulangan.xlsx"
)

FILE_HASIL_PREDIKSI = (
    FOLDER_EVALUASI / "Hasil_Prediksi_Data_Uji.csv"
)

# =====================================================
# 3. MEMUAT DATA PENELITIAN
# =====================================================

@st.cache_data
def muat_data():

    if not FILE_JSON.exists():
        raise FileNotFoundError(
            f"File tidak ditemukan: {FILE_JSON}"
        )

    if not FILE_DATASET.exists():
        raise FileNotFoundError(
            f"File tidak ditemukan: {FILE_DATASET}"
        )

    with open(
        FILE_JSON,
        "r",
        encoding="utf-8"
    ) as file:

        informasi = json.load(file)

    dataset = pd.read_csv(FILE_DATASET)

    return informasi, dataset


try:

    informasi, df = muat_data()

except Exception as e:

    st.error(f"Gagal membaca data penelitian: {e}")
    st.stop()


# =====================================================
# 4. FUNGSI MEMBACA FILE EVALUASI
# =====================================================

@st.cache_data
def baca_excel(path):

    return pd.read_excel(path)


@st.cache_data
def baca_csv(path):

    return pd.read_csv(path)


def file_tersedia(path):

    return Path(path).exists()


def format_persen(nilai):

    return f"{nilai * 100:.2f}%"



# =====================================================
# 5. DESAIN GLOBAL DASHBOARD (RESPONSIF)
# =====================================================

# Palet warna solid (tanpa gradient): hijau cerah
FOREST = "#0F9D4B"
SAGE = "#2BC56A"
MUSTARD = "#F2C230"
ABU = "#9AA59E"

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

:root {
    --forest: #0F9D4B;
    --forest-dark: #0B8440;
    --sage: #2BC56A;
    --white: #FFFFFF;
    --paper: #F2FBF5;
    --mint: #E3F8EA;
    --mustard: #F2C230;
    --ink: #1B2A22;
    --muted: #62736A;
    --line: #D6EEDD;
    --radius: 12px;
    --shadow: 0 1px 2px rgba(15,157,75,.06), 0 4px 14px rgba(15,157,75,.07);
}

/* TIPOGRAFI (font ikon bawaan tidak ditimpa) */
.stApp, .stApp p, .stApp li, .stApp label, .stApp input,
.stApp button, .stApp h1, .stApp h2, .stApp h3 {
    font-family: 'Inter', -apple-system, 'Segoe UI', sans-serif;
}

html, body { -webkit-text-size-adjust: 100%; }

.stApp { background: var(--paper); color: var(--ink); }
[data-testid="stHeader"] { background: transparent; }
footer { visibility: hidden; }

/* Cegah halaman bergeser ke samping di HP */
.stApp, [data-testid="stMain"], [data-testid="stAppViewContainer"] {
    overflow-x: hidden;
}

.block-container {
    max-width: 1240px;
    padding: 2.6rem 2.5rem 4rem 2.5rem;
}

/* Rapikan elemen bawaan Streamlit agar tidak melebar di layar kecil */
[data-testid="stHeadingActionElements"] { display: none; }
[data-testid="stMarkdownContainer"],
[data-testid="stCaptionContainer"] { overflow-wrap: anywhere; }
[data-testid="stAlert"] {
    border-radius: 10px;
    overflow-wrap: anywhere;
    word-break: break-word;
}
pre, code { white-space: pre-wrap; word-break: break-word; }
:focus-visible { outline: 2px solid var(--forest); outline-offset: 2px; }

h1 {
    color: var(--forest) !important;
    font-size: 28px !important;
    font-weight: 700 !important;
    letter-spacing: -0.02em;
    padding-bottom: 0.2rem !important;
    overflow-wrap: anywhere;
}
h2 { color: var(--forest) !important; font-size: 20px !important; }
h3 {
    color: var(--forest) !important;
    font-size: 16px !important;
    font-weight: 600 !important;
    overflow-wrap: anywhere;
}
hr { border-color: var(--line) !important; margin: 28px 0 !important; }

/* BAR ATAS */
.topbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 6px 16px;
    flex-wrap: wrap;
    padding: 12px 18px;
    margin-bottom: 22px;
    background: var(--white);
    border: 1px solid var(--line);
    border-radius: var(--radius);
    box-shadow: var(--shadow);
    font-size: 12.5px;
    color: var(--muted);
}
.topbar b {
    color: var(--forest);
    font-weight: 700;
    font-size: 20px;
    letter-spacing: -0.01em;
}

.page-desc { color: var(--muted); font-size: 14px; margin: 0 0 24px 0; }

/* DERET ANGKA UTAMA: kartu terpisah, otomatis turun baris */
.stats {
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
    margin: 4px 0 8px 0;
}
.stat {
    position: relative;
    flex: 1 1 170px;
    min-width: 0;
    padding: 16px 20px;
    background: var(--white);
    border: 1px solid var(--line);
    border-radius: var(--radius);
    box-shadow: var(--shadow);
}
.stat::before {
    content: "";
    position: absolute;
    left: 0; top: 14px; bottom: 14px;
    width: 3px;
    border-radius: 0 3px 3px 0;
    background: var(--forest);
}
.stat-label { color: var(--muted); font-size: 12.5px; }
.stat-value {
    color: var(--forest);
    font-size: 28px;
    font-weight: 700;
    letter-spacing: -0.02em;
    font-variant-numeric: tabular-nums;
    margin-top: 4px;
    overflow-wrap: anywhere;
}

/* DAFTAR DEFINISI */
.rows { border-top: 2px solid var(--forest); margin-bottom: 20px; }
.row {
    display: grid;
    grid-template-columns: minmax(130px, 36%) 1fr;
    gap: 16px;
    padding: 13px 0;
    border-bottom: 1px solid var(--line);
    font-size: 14px;
}
.row span { min-width: 0; overflow-wrap: anywhere; }
.row span:first-child { color: var(--muted); }
.row span:last-child { color: var(--ink); font-weight: 500; }

.note {
    border-left: 3px solid var(--mustard);
    padding: 4px 0 4px 14px;
    color: var(--muted);
    font-size: 13px;
    line-height: 1.6;
}

/* =================================================
   SIDEBAR (warna solid hijau cerah, tanpa gradient)
   ================================================= */
[data-testid="stSidebar"] {
    background: var(--forest);
    border-right: 1px solid var(--forest-dark);
}
[data-testid="stSidebar"] > div:first-child {
    background: var(--forest);
}
[data-testid="stSidebarContent"] {
    padding: 0.4rem 0.9rem 1.2rem 0.9rem;
}
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] div { color: #FFFFFF; }
[data-testid="stSidebar"] hr {
    border-color: rgba(255,255,255,0.20) !important;
    margin: 14px 0 !important;
}
/* Tombol tutup/buka sidebar tetap terlihat di atas hijau */
[data-testid="stSidebarCollapseButton"] button,
[data-testid="stSidebarCollapseButton"] svg,
[data-testid="stSidebarHeader"] svg { color: #FFFFFF !important; }

/* Merek / logo */
.brand {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 6px 4px 4px 4px;
}
.brand-mark {
    width: 44px; height: 44px;
    flex: 0 0 44px;
    border-radius: 10px;
    background: var(--white);
    border-bottom: 3px solid var(--mustard);
    display: flex; align-items: center; justify-content: center;
}
.brand-name {
    font-weight: 700;
    font-size: 16px;
    line-height: 1.25;
    letter-spacing: -0.01em;
}
.brand-sub {
    font-size: 12px;
    opacity: 0.92;
    margin-top: 2px;
}

/* Label seksi */
.side-label {
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    opacity: 0.80;
    padding: 4px 8px 8px 8px;
}

/* Menu navigasi */
[data-testid="stSidebar"] [class*="st-key-nav_"] {
    margin-bottom: 4px;
}
[data-testid="stSidebar"] [class*="st-key-nav_"] button {
    width: 100%;
    min-height: 44px;              /* ukuran sentuh nyaman di HP */
    justify-content: flex-start;
    text-align: left;
    padding: 8px 14px;
    border: none;
    border-radius: 8px;
    background: transparent;
    box-shadow: none;
    transition: background 0.15s ease;
}
[data-testid="stSidebar"] [class*="st-key-nav_"] button > div {
    width: 100%;
    justify-content: flex-start;
    gap: 10px;
}
[data-testid="stSidebar"] [class*="st-key-nav_"] button p {
    font-size: 14px;
    font-weight: 500;
    color: #FFFFFF;
}
[data-testid="stSidebar"] [class*="st-key-nav_"] button:hover {
    background: var(--forest-dark);
}
[data-testid="stSidebar"] [class*="st-key-nav_"] button[kind="primary"] {
    background: var(--white);
    box-shadow: inset 4px 0 0 var(--mustard);
}
[data-testid="stSidebar"] [class*="st-key-nav_"] button[kind="primary"]:hover {
    background: var(--mint);
}
[data-testid="stSidebar"] [class*="st-key-nav_"] button[kind="primary"] div,
[data-testid="stSidebar"] [class*="st-key-nav_"] button[kind="primary"] p,
[data-testid="stSidebar"] [class*="st-key-nav_"] button[kind="primary"] span {
    color: var(--forest);
    font-weight: 700;
}

/* Kartu pengguna */
.user-card {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 12px;
    background: var(--forest-dark);
    border-radius: 10px;
}
.avatar {
    width: 38px; height: 38px;
    flex: 0 0 38px;
    border-radius: 50%;
    background: var(--white);
    color: var(--forest) !important;
    font-weight: 700;
    font-size: 15px;
    display: flex; align-items: center; justify-content: center;
}
.user-name { font-size: 14px; font-weight: 600; line-height: 1.3; }
.user-role {
    font-size: 12px;
    opacity: 0.92;
    display: flex;
    align-items: center;
    gap: 6px;
}
.dot {
    width: 8px; height: 8px;
    border-radius: 50%;
    background: var(--mustard);
    display: inline-block;
}

/* Tombol logout */
[data-testid="stSidebar"] .st-key-logout { margin-top: 10px; }
[data-testid="stSidebar"] .st-key-logout button {
    min-height: 44px;
    background: transparent;
    border: 1px solid rgba(255,255,255,0.60);
    border-radius: 8px;
    box-shadow: none;
}
[data-testid="stSidebar"] .st-key-logout button p {
    color: #FFFFFF;
    font-weight: 600;
}
[data-testid="stSidebar"] .st-key-logout button:hover {
    background: var(--white);
    border-color: var(--white);
}
[data-testid="stSidebar"] .st-key-logout button:hover p,
[data-testid="stSidebar"] .st-key-logout button:hover span,
[data-testid="stSidebar"] .st-key-logout button:hover div {
    color: var(--forest);
}

.side-foot {
    font-size: 11px;
    opacity: 0.80;
    text-align: center;
    margin-top: 14px;
}

/* FORMULIR, INPUT, TOMBOL */
[data-testid="stForm"] {
    background: var(--white);
    border: 1px solid var(--line);
    border-radius: var(--radius);
    box-shadow: var(--shadow);
    padding: 24px;
}
.stButton > button,
.stDownloadButton > button,
.stFormSubmitButton > button {
    border-radius: 6px;
    font-weight: 600;
    min-height: 44px;
}
.stFormSubmitButton > button,
.stDownloadButton > button {
    background: var(--forest);
    border: 1px solid var(--forest);
    color: var(--white);
}
.stFormSubmitButton > button p,
.stDownloadButton > button p { color: var(--white); }
.stFormSubmitButton > button:hover,
.stDownloadButton > button:hover {
    background: var(--sage);
    border-color: var(--sage);
    color: var(--white);
}

/* Input: 16px agar iOS tidak otomatis zoom saat diketik */
.stTextInput input,
.stSelectbox [data-baseweb="select"] > div {
    font-size: 16px;
    min-height: 44px;
}

/* TABEL DAN GAMBAR */
[data-testid="stDataFrame"] {
    background: var(--white);
    border: 1px solid var(--line);
    border-radius: var(--radius);
    box-shadow: var(--shadow);
    overflow: hidden;
    max-width: 100%;
}
[data-testid="stImage"] img {
    background: var(--white);
    border: 1px solid var(--line);
    border-radius: var(--radius);
    box-shadow: var(--shadow);
    padding: 12px;
    max-width: 100%;
    height: auto;
}

/* Grafik Altair/Vega tidak boleh melebihi layar */
[data-testid="stVegaLiteChart"],
[data-testid="stArrowVegaLiteChart"] {
    background: var(--white);
    border: 1px solid var(--line);
    border-radius: var(--radius);
    box-shadow: var(--shadow);
    padding: 12px;
    max-width: 100%;
    overflow-x: auto;
}

.login-mark {
    width: 56px; height: 56px;
    margin: 8vh auto 14px auto;
    border-radius: 14px;
    background: var(--forest);
    border-bottom: 4px solid var(--mustard);
    display: flex; align-items: center; justify-content: center;
}
.login-title {
    text-align: center;
    color: var(--forest);
    font-size: 24px;
    font-weight: 700;
}
.login-sub {
    text-align: center;
    color: var(--muted);
    font-size: 14px;
    margin-bottom: 20px;
}

/* =================================================
   RESPONSIF
   ================================================= */

/* Desktop: lebar sidebar tetap */
@media (min-width: 769px) {
    .st-key-nav_toggle { display: none; }
    [data-testid="stSidebar"] {
        min-width: 280px;
        max-width: 280px;
    }
}

/* Tablet: ruang tepi lebih kecil */
@media (max-width: 1024px) {
    .block-container { padding: 2.4rem 1.5rem 3rem 1.5rem; }
}

/* Tablet dan HP: kolom ditumpuk ke bawah */
@media (max-width: 768px) {
    .block-container { padding: 3rem 0.9rem 3rem 0.9rem; }

    [data-testid="stHorizontalBlock"] {
        flex-wrap: wrap !important;
        gap: 0.75rem !important;
    }
    [data-testid="stHorizontalBlock"] > [data-testid="stColumn"],
    [data-testid="stHorizontalBlock"] > [data-testid="column"] {
        flex: 1 1 100% !important;
        min-width: 100% !important;
        width: 100% !important;
    }

    h1 { font-size: 22px !important; }
    h2 { font-size: 18px !important; }
    h3 { font-size: 15px !important; }
    hr { margin: 20px 0 !important; }

    .topbar { margin-bottom: 14px; }
    .topbar b { font-size: 16px; line-height: 1.3; }
    .page-desc { font-size: 13px; margin-bottom: 16px; }

    /* Angka utama: dua per baris */
    .stats { gap: 10px; }
    .stat { flex: 1 1 calc(50% - 5px); padding: 14px 14px 14px 18px; }
    .stat-value { font-size: 20px; }
    .topbar { padding: 10px 14px; }
    [data-testid="stVegaLiteChart"],
    [data-testid="stArrowVegaLiteChart"] { padding: 8px; }

    .row { grid-template-columns: 1fr; gap: 2px; padding: 11px 0; }

    [data-testid="stForm"] { padding: 16px; }
    .login-mark { margin-top: 4vh; }
    .login-title { font-size: 22px; }

    /* -------------------------------------------------
       SIDEBAR DI HP: rel ikon tetap terlihat di kiri,
       tidak menutupi isi halaman
       ------------------------------------------------- */
    [data-testid="stSidebar"] {
        position: fixed !important;
        top: 0; left: 0; bottom: 0;
        height: 100vh !important;
        width: 56px !important;
        min-width: 56px !important;
        max-width: 56px !important;
        transform: none !important;
        margin-left: 0 !important;
        visibility: visible !important;
        z-index: 999;
        overflow: hidden;
    }
    [data-testid="stSidebar"] > div:first-child { width: 56px !important; }
    [data-testid="stSidebarContent"] {
        padding: 0.5rem 0.3rem 1rem 0.3rem;
        overflow-y: auto;
        overflow-x: hidden;
    }

    /* Tombol buka/tutup tidak diperlukan lagi */
    [data-testid="stSidebarCollapseButton"],
    [data-testid="stSidebarHeader"],
    [data-testid="stExpandSidebarButton"],
    [data-testid="collapsedControl"] { display: none !important; }

    /* Teks disembunyikan, ikon saja */
    [data-testid="stSidebar"] .side-label,
    [data-testid="stSidebar"] .side-foot,
    [data-testid="stSidebar"] .brand > div:last-child,
    [data-testid="stSidebar"] .user-card > div:last-child { display: none; }

    [data-testid="stSidebar"] hr { margin: 10px 4px !important; }

    .brand { justify-content: center; padding: 6px 0 2px 0; }
    .brand-mark { width: 40px; height: 40px; flex: 0 0 40px; }

    [data-testid="stSidebar"] [class*="st-key-nav_"] button,
    [data-testid="stSidebar"] .st-key-logout button {
        min-height: 44px;
        padding: 0;
        justify-content: center;
    }
    [data-testid="stSidebar"] [class*="st-key-nav_"] button > div,
    [data-testid="stSidebar"] .st-key-logout button > div {
        justify-content: center;
        gap: 0;
    }
    [data-testid="stSidebar"] [class*="st-key-nav_"] button p,
    [data-testid="stSidebar"] .st-key-logout button p { display: none; }
    [data-testid="stSidebar"] [class*="st-key-nav_"] button[kind="primary"] {
        box-shadow: inset 3px 0 0 var(--mustard);
    }

    .user-card {
        justify-content: center;
        padding: 8px 0;
        background: transparent;
    }
}

/* HP kecil */
@media (max-width: 400px) {
    .block-container { padding: 3rem 0.7rem 2.5rem 0.7rem; }
    .stat-value { font-size: 18px; }
    .stat-label { font-size: 12px; }
}

/* Hormati pengguna yang mematikan animasi */
@media (prefers-reduced-motion: reduce) {
    * { transition: none !important; animation: none !important; }
}
</style>
""", unsafe_allow_html=True)


# =====================================================
# KOMPONEN TAMPILAN (hanya untuk penyajian)
# =====================================================

def judul_halaman(judul, deskripsi):

    st.title(judul)
    st.markdown(
        f"<p class='page-desc'>{escape(deskripsi)}</p>",
        unsafe_allow_html=True
    )


def deret_angka(daftar):

    isi = "".join(
        "<div class='stat'>"
        f"<div class='stat-label'>{escape(str(label))}</div>"
        f"<div class='stat-value'>{escape(str(nilai))}</div>"
        "</div>"
        for label, nilai in daftar
    )

    st.markdown(
        f"<div class='stats'>{isi}</div>",
        unsafe_allow_html=True
    )


def daftar_baris(daftar):

    isi = "".join(
        "<div class='row'>"
        f"<span>{escape(str(label))}</span>"
        f"<span>{escape(str(nilai))}</span>"
        "</div>"
        for label, nilai in daftar
    )

    st.markdown(
        f"<div class='rows'>{isi}</div>",
        unsafe_allow_html=True
    )


def grafik_batang(seri, judul_nilai, format_nilai):

    data = pd.DataFrame(
        {
            "Asli": seri.index.astype(str),
            "Label": [
                "\n".join(textwrap.wrap(str(x), 20)) or str(x)
                for x in seri.index
            ],
            "Nilai": seri.values
        }
    )

    dasar = alt.Chart(data).encode(
        y=alt.Y(
            "Label:N",
            sort=None,
            title=None,
            # label dibungkus (maks 20 huruf per baris) agar muat di HP
            axis=alt.Axis(labelLimit=120, labelFontSize=11)
        ),
        x=alt.X(
            "Nilai:Q",
            title=judul_nilai,
            scale=alt.Scale(
                domain=[0, float(data["Nilai"].max() or 1) * 1.2]
            ),
            axis=alt.Axis(tickCount=4)
        ),
        tooltip=[
            alt.Tooltip("Asli:N", title="Kategori"),
            alt.Tooltip(
                "Nilai:Q",
                title=judul_nilai,
                format=format_nilai
            )
        ]
    )

    batang = dasar.mark_bar(color=FOREST, size=20)

    angka = dasar.mark_text(
        align="left",
        dx=6,
        color="#1B2A22"
    ).encode(
        text=alt.Text("Nilai:Q", format=format_nilai)
    )

    grafik = (
        (batang + angka)
        .properties(height=alt.Step(36))
        .configure_view(strokeWidth=0)
        .configure_axis(
            labelColor="#62736A",
            titleColor="#62736A",
            gridColor="#E3F8EA",
            domainColor="#D6EEDD",
            tickColor="#D6EEDD"
        )
    )

    st.altair_chart(grafik, use_container_width=True)


# =====================================================
# 6. STATUS LOGIN
# =====================================================

if "login" not in st.session_state:

    st.session_state.login = False


# =====================================================
# 7. HALAMAN LOGIN
# =====================================================

if not st.session_state.login:

    kiri, tengah, kanan = st.columns([1, 1.2, 1])

    with tengah:

        st.markdown(
            "<div class='login-mark'>"
            "<svg viewBox='0 0 24 24' width='30' height='30' "
            "fill='#FFFFFF' xmlns='http://www.w3.org/2000/svg'>"
            "<path d='M12 5.5c-1.2-1.1-2.6-1.5-4-1.5-2.3 0-4 1.8-4 4.4 "
            "0 2 .8 3.4 1.4 5.2.6 1.8.7 3.7 1.1 5.1.3 1 1 1.8 1.9 1.8 "
            "1.2 0 1.6-1.1 1.9-2.4.3-1.4.6-2.9 1.7-2.9s1.4 1.5 1.7 2.9"
            "c.3 1.3.7 2.4 1.9 2.4.9 0 1.6-.8 1.9-1.8.4-1.4.5-3.3 "
            "1.1-5.1.6-1.8 1.4-3.2 1.4-5.2C20 5.8 18.3 4 16 4"
            "c-1.4 0-2.8.4-4 1.5z'/>"
            "</svg></div>"
            "<div class='login-title'>Login Dashboard</div>"
            "<div class='login-sub'>"
            "Klasifikasi Tindakan Perawatan Gigi"
            "</div>",
            unsafe_allow_html=True
        )

        with st.form("form_login"):

            username = st.text_input(
                "Username",
                placeholder="Masukkan username"
            )

            password = st.text_input(
                "Password",
                type="password",
                placeholder="Masukkan password"
            )

            tombol = st.form_submit_button(
                "Masuk",
                use_container_width=True
            )

            if tombol:

                try:

                    akun = st.secrets["credentials"]

                    if (
                        username == akun["username"]
                        and password == akun["password"]
                    ):

                        st.session_state.login = True
                        st.rerun()

                    else:

                        st.error(
                            "Username atau password salah!"
                        )

                except Exception:

                    st.error(
                        "Konfigurasi login tidak ditemukan. "
                        "Periksa file .streamlit/secrets.toml."
                    )

        st.caption(
            "Akses dibatasi untuk pengguna terdaftar."
        )


# =====================================================
# 8. DASHBOARD SETELAH LOGIN
# =====================================================

else:
    # Ruang untuk rel ikon sidebar di HP (hanya setelah login)
    st.markdown("""
    <style>
    @media (max-width: 768px) {
        .block-container { padding-left: 4.4rem !important; }
    }
    @media (max-width: 400px) {
        .block-container { padding-left: 4.2rem !important; }
    }
    </style>
    """, unsafe_allow_html=True)

    # -------------------------------------------------
    # SIDEBAR
    # -------------------------------------------------

    if "menu" not in st.session_state:

        st.session_state.menu = "Dashboard"

    if "sidebar_hp" not in st.session_state:

        st.session_state.sidebar_hp = False

    def pilih_menu(nama):

        st.session_state.menu = nama
        st.session_state.sidebar_hp = False   # tutup otomatis di HP

    def ganti_sidebar_hp():

        st.session_state.sidebar_hp = not st.session_state.sidebar_hp

    # Di HP: saat dibuka, sidebar melebar menutupi sebagian layar
    # (melayang di atas isi), tanpa menggeser atau mengubah isi halaman.
    if st.session_state.sidebar_hp:

        st.markdown("""
        <style>
        @media (max-width: 768px) {
            [data-testid="stSidebar"],
            [data-testid="stSidebar"] > div:first-child {
                width: min(280px, 82vw) !important;
                min-width: min(280px, 82vw) !important;
                max-width: min(280px, 82vw) !important;
            }
            [data-testid="stSidebar"] {
                box-shadow: 8px 0 28px rgba(0,0,0,0.28);
            }
            [data-testid="stSidebarContent"] {
                padding: 0.5rem 0.9rem 1.2rem 0.9rem;
            }
            [data-testid="stSidebar"] .side-label,
            [data-testid="stSidebar"] .side-foot,
            [data-testid="stSidebar"] .brand > div:last-child,
            [data-testid="stSidebar"] .user-card > div:last-child {
                display: block;
            }
            [data-testid="stSidebar"] .brand { justify-content: flex-start; }
            [data-testid="stSidebar"] .brand-mark {
                width: 44px; height: 44px; flex: 0 0 44px;
            }
            [data-testid="stSidebar"] .user-card {
                justify-content: flex-start;
                padding: 12px;
                background: var(--forest-dark);
            }
            [data-testid="stSidebar"] [class*="st-key-nav_"] button,
            [data-testid="stSidebar"] .st-key-logout button {
                padding: 8px 14px;
                justify-content: flex-start;
            }
            [data-testid="stSidebar"] [class*="st-key-nav_"] button > div,
            [data-testid="stSidebar"] .st-key-logout button > div {
                justify-content: flex-start;
                gap: 10px;
            }
            [data-testid="stSidebar"] [class*="st-key-nav_"] button p,
            [data-testid="stSidebar"] .st-key-logout button p {
                display: block;
            }
        }
        </style>
        """, unsafe_allow_html=True)

    st.sidebar.button(
        "Tutup menu" if st.session_state.sidebar_hp else "Menu",
        key="nav_toggle",
        icon=(
            ":material/close:"
            if st.session_state.sidebar_hp
            else ":material/menu:"
        ),
        help="Buka atau tutup menu",
        on_click=ganti_sidebar_hp,
        use_container_width=True
    )

    st.sidebar.markdown(
        "<div class='brand'>"
        "<div class='brand-mark'>"
        "<svg viewBox='0 0 24 24' width='26' height='26' "
        "fill='#0F9D4B' xmlns='http://www.w3.org/2000/svg'>"
        "<path d='M12 5.5c-1.2-1.1-2.6-1.5-4-1.5-2.3 0-4 1.8-4 4.4 "
        "0 2 .8 3.4 1.4 5.2.6 1.8.7 3.7 1.1 5.1.3 1 1 1.8 1.9 1.8 "
        "1.2 0 1.6-1.1 1.9-2.4.3-1.4.6-2.9 1.7-2.9s1.4 1.5 1.7 2.9"
        "c.3 1.3.7 2.4 1.9 2.4.9 0 1.6-.8 1.9-1.8.4-1.4.5-3.3 "
        "1.1-5.1.6-1.8 1.4-3.2 1.4-5.2C20 5.8 18.3 4 16 4"
        "c-1.4 0-2.8.4-4 1.5z'/>"
        "</svg>"
        "</div>"
        "<div>"
        "<div class='brand-name'>Dashboard XGBoost</div>"
        "<div class='brand-sub'>Klasifikasi Perawatan Gigi</div>"
        "</div></div>",
        unsafe_allow_html=True
    )

    st.sidebar.divider()

    st.sidebar.markdown(
        "<div class='side-label'>Menu Utama</div>",
        unsafe_allow_html=True
    )

    ikon_menu = {
        "Dashboard": ":material/space_dashboard:",
        "Distribusi Kategori": ":material/bar_chart:",
        "Evaluasi Model": ":material/monitoring:",
        "Confusion Matrix": ":material/grid_on:",
        "Interpretasi SHAP": ":material/insights:",
        "Hasil Klasifikasi": ":material/table_rows:"
    }

    for nomor, (nama, ikon) in enumerate(ikon_menu.items()):

        st.sidebar.button(
            nama,
            key=f"nav_{nomor}",
            icon=ikon,
            help=nama,
            type=(
                "primary"
                if st.session_state.menu == nama
                else "secondary"
            ),
            on_click=pilih_menu,
            args=(nama,),
            use_container_width=True
        )

    menu = st.session_state.menu

    st.sidebar.divider()

    st.sidebar.markdown(
        "<div class='side-label'>Akun</div>"
        "<div class='user-card'>"
        "<div class='avatar'>A</div>"
        "<div>"
        "<div class='user-name'>Admin</div>"
        "<div class='user-role'>"
        "<span class='dot'></span>Peneliti &middot; Aktif"
        "</div>"
        "</div></div>",
        unsafe_allow_html=True
    )

    if st.sidebar.button(
        "Keluar (Logout)",
        key="logout",
        icon=":material/logout:",
        help="Keluar (Logout)",
        use_container_width=True
    ):

        st.session_state.login = False
        st.session_state.menu = "Dashboard"
        st.session_state.sidebar_hp = False
        st.rerun()

    st.sidebar.markdown(
        "<div class='side-foot'>XGBoost + SMOTENC + SHAP</div>",
        unsafe_allow_html=True
    )

    # -------------------------------------------------
    # HEADER UTAMA
    # -------------------------------------------------

    st.markdown(
        "<div class='topbar'>"
        "<span><b>Sistem Klasifikasi Kategori Tindakan "
        "Perawatan Gigi</b></span>"
        "<span>Metode XGBoost + SHAP &nbsp;|&nbsp; "
        "Pengguna: Admin</span>"
        "</div>",
        unsafe_allow_html=True
    )


    # =================================================
    # 9. DASHBOARD UTAMA
    # =================================================

    if menu == "Dashboard":

        judul_halaman(
            "Dashboard Utama",
            "Ringkasan informasi penelitian klasifikasi "
            "kategori tindakan perawatan gigi."
        )

        deret_angka([
            ("Jumlah Data", f"{informasi['Jumlah_Dataset']:,}"),
            ("Jumlah Kategori", informasi["Jumlah_Kelas"]),
            ("Algoritma", "XGBoost"),
            ("Data Pengujian", f"{informasi['Jumlah_Data_Uji']:,}")
        ])

        st.write("")

        kiri, kanan = st.columns([1.6, 1], gap="large")

        with kiri:

            st.subheader("Ringkasan Penelitian")

            daftar_baris([
                ("Data", "Rekam medis tindakan perawatan gigi"),
                ("Target", "Kategori tindakan perawatan gigi"),
                ("Algoritma", "Extreme Gradient Boosting"),
                ("Penanganan ketidakseimbangan", "SMOTENC"),
                ("Interpretasi model", "SHAP"),
                ("Nama model", informasi["Model"]),
                (
                    "Metrik evaluasi",
                    "Accuracy, Precision, Recall, F1-Score, "
                    "dan Macro F1-Score"
                )
            ])

        with kanan:

            st.subheader("Fitur yang Digunakan")

            daftar_baris([
                (f"Fitur {nomor}", fitur)
                for nomor, fitur in enumerate(
                    informasi["Fitur"], start=1
                )
            ])

            st.caption(
                f"{informasi['Jumlah_Fitur']} fitur, "
                f"{informasi['Jumlah_Kelas']} kategori"
            )

            st.markdown(
                "<div class='note'>"
                "Dashboard menyajikan hasil pengolahan dan "
                "evaluasi model serta klasifikasi data baru, "
                "bukan untuk melatih model."
                "</div>",
                unsafe_allow_html=True
            )


    # =================================================
    # 10. DISTRIBUSI KATEGORI
    # =================================================

    elif menu == "Distribusi Kategori":

        judul_halaman(
            "Distribusi Kategori Tindakan",
            "Distribusi jumlah data berdasarkan kategori "
            "tindakan perawatan gigi."
        )

        distribusi = (
            df["Kategori_Perawatan"]
            .value_counts()
            .reindex(
                informasi["Kategori"],
                fill_value=0
            )
        )

        kiri, kanan = st.columns([1.7, 1], gap="large")

        with kiri:

            st.subheader(
                "Jumlah Data per Kategori Tindakan"
            )

            grafik_batang(distribusi, "Jumlah Data", ",d")

        with kanan:

            st.subheader("Tabel Distribusi")

            tabel_distribusi = (
                distribusi
                .rename_axis("Kategori")
                .reset_index(name="Jumlah Data")
            )

            st.dataframe(
                tabel_distribusi,
                hide_index=True,
                use_container_width=True
            )

            st.divider()

            st.subheader(
                "Informasi Ketidakseimbangan"
            )

            jumlah_terbanyak = distribusi.max()
            jumlah_tersedikit = distribusi.min()

            rasio = (
                jumlah_terbanyak / jumlah_tersedikit
                if jumlah_tersedikit > 0
                else 0
            )

            st.write(
                f"Kategori terbanyak: "
                f"**{distribusi.idxmax()}**"
            )

            st.write(
                f"Kategori tersedikit: "
                f"**{distribusi.idxmin()}**"
            )

            deret_angka([
                ("Rasio Mayoritas : Minoritas", f"{rasio:.2f} : 1")
            ])

        st.divider()

        st.caption(
            f"Total data yang ditampilkan: "
            f"{distribusi.sum():,} data"
        )


    # =================================================
    # 11. EVALUASI MODEL
    # =================================================

    elif menu == "Evaluasi Model":

        judul_halaman(
            "Evaluasi Kinerja Model",
            "Hasil evaluasi model XGBoost + SMOTENC "
            "pada data uji dan 20 kali pengulangan."
        )

        # MEMBACA FILE EVALUASI

        file_wajib = [
            FILE_METRIK,
            FILE_REPORT,
            FILE_RINGKASAN_20,
            FILE_PENGULANGAN
        ]

        file_hilang = [
            str(f)
            for f in file_wajib
            if not f.exists()
        ]

        if file_hilang:

            st.error(
                "File evaluasi tidak ditemukan:\n"
                + "\n".join(file_hilang)
            )

        else:

            metrik = baca_excel(FILE_METRIK)

            laporan = baca_excel(FILE_REPORT)

            ringkasan_20 = baca_excel(
                FILE_RINGKASAN_20
            )

            pengulangan = baca_csv(
                FILE_PENGULANGAN
            )

            # A. EVALUASI DATA UJI AKHIR

            st.subheader(
                "A. Evaluasi pada Data Uji Akhir"
            )

            st.caption(
                f"Jumlah data uji: "
                f"{informasi['Jumlah_Data_Uji']} data"
            )

            nilai = dict(
                zip(
                    metrik["Metrik"],
                    metrik["Nilai"]
                )
            )

            deret_angka([
                ("Accuracy", format_persen(nilai["Accuracy"])),
                (
                    "Precision Macro",
                    format_persen(nilai["Precision Macro"])
                ),
                ("Recall Macro", format_persen(nilai["Recall Macro"])),
                (
                    "F1-Score Macro",
                    format_persen(nilai["F1-Score Macro"])
                )
            ])

            st.divider()

            # B. CLASSIFICATION REPORT

            st.subheader(
                "B. Evaluasi Berdasarkan Kategori"
            )

            laporan = laporan.rename(
                columns={
                    "Unnamed: 0": "Kategori"
                }
            )

            laporan_kategori = laporan[
                ~laporan["Kategori"].isin(
                    [
                        "accuracy",
                        "macro avg",
                        "weighted avg"
                    ]
                )
            ].copy()

            laporan_tampil = laporan_kategori.copy()

            for kolom in [
                "precision",
                "recall",
                "f1-score"
            ]:

                laporan_tampil[kolom] = (
                    laporan_tampil[kolom] * 100
                ).round(2)

            laporan_tampil = laporan_tampil.rename(
                columns={
                    "Kategori": "Kategori Perawatan",
                    "precision": "Precision (%)",
                    "recall": "Recall (%)",
                    "f1-score": "F1-Score (%)",
                    "support": "Jumlah Data Uji"
                }
            )

            st.dataframe(
                laporan_tampil,
                use_container_width=True,
                hide_index=True
            )

            st.subheader(
                "Perbandingan F1-Score Setiap Kategori"
            )

            grafik_f1 = (
                laporan_kategori[
                    ["Kategori", "f1-score"]
                ]
                .set_index("Kategori")
                * 100
            )

            grafik_batang(
                grafik_f1["f1-score"],
                "F1-Score (%)",
                ".2f"
            )

            st.divider()

            # C. EVALUASI 20 PENGULANGAN

            st.subheader(
                "C. Evaluasi Berdasarkan 20 Pengulangan"
            )

            ringkasan_tampil = ringkasan_20.copy()

            kolom_ringkasan = [
                "Rata_Rata",
                "Standar_Deviasi",
                "Minimum",
                "Maksimum"
            ]

            for kolom in kolom_ringkasan:

                ringkasan_tampil[kolom] = (
                    ringkasan_tampil[kolom] * 100
                ).round(2)

            ringkasan_tampil = ringkasan_tampil.rename(
                columns={
                    "Rata_Rata": "Rata-rata (%)",
                    "Standar_Deviasi": "Standar Deviasi (%)",
                    "Minimum": "Minimum (%)",
                    "Maksimum": "Maksimum (%)"
                }
            )

            st.dataframe(
                ringkasan_tampil,
                use_container_width=True,
                hide_index=True
            )

            st.subheader(
                "Grafik Hasil 20 Pengulangan"
            )

            grafik_pengulangan = (
                pengulangan
                .set_index("Pengulangan")[
                    [
                        "Accuracy",
                        "Precision_Macro",
                        "Recall_Macro",
                        "F1_Macro"
                    ]
                ]
                * 100
            )

            grafik_pengulangan = (
                grafik_pengulangan.rename(
                    columns={
                        "Precision_Macro": "Precision Macro",
                        "Recall_Macro": "Recall Macro",
                        "F1_Macro": "F1-Score Macro"
                    }
                )
            )

            st.line_chart(
                grafik_pengulangan,
                color=[FOREST, SAGE, MUSTARD, ABU]
            )

            st.caption(
                "Grafik memperlihatkan perubahan nilai "
                "metrik pada setiap pengulangan."
            )


    # =================================================
    # 12. CONFUSION MATRIX
    # =================================================

    elif menu == "Confusion Matrix":

        judul_halaman(
            "Confusion Matrix",
            "Visualisasi perbandingan kategori aktual "
            "dan kategori prediksi model XGBoost."
        )

        # GAMBAR CONFUSION MATRIX

        if FILE_CM_PNG.exists():

            st.subheader(
                "Visualisasi Confusion Matrix"
            )

            st.image(
                str(FILE_CM_PNG),
                caption=(
                    "Confusion Matrix "
                    "XGBoost + SMOTENC"
                ),
                use_container_width=True
            )

            st.caption(
                "Di HP, ketuk ikon layar penuh di pojok gambar "
                "untuk memperbesar."
            )

        else:

            st.error(
                "File Confusion_Matrix.png tidak ditemukan."
            )

        st.divider()

        # TABEL CONFUSION MATRIX

        if FILE_CM_XLSX.exists():

            st.subheader(
                "Tabel Confusion Matrix"
            )

            cm = baca_excel(FILE_CM_XLSX)

            if "Kategori_Aktual" in cm.columns:

                cm = cm.set_index(
                    "Kategori_Aktual"
                )

            st.dataframe(
                cm,
                use_container_width=True
            )

            # MENGHITUNG HASIL CONFUSION MATRIX

            if cm.shape[0] == cm.shape[1]:

                total_benar = sum(
                    cm.iloc[i, i]
                    for i in range(len(cm))
                )

                total_data = cm.values.sum()

                akurasi_cm = (
                    total_benar / total_data
                    if total_data > 0
                    else 0
                )

                st.divider()

                deret_angka([
                    ("Total Data Uji", total_data),
                    ("Prediksi Benar", total_benar),
                    (
                        "Akurasi Confusion Matrix",
                        format_persen(akurasi_cm)
                    )
                ])

        else:

            st.error(
                "File Confusion_Matrix.xlsx tidak ditemukan."
            )

        st.divider()

        st.subheader("Cara Membaca Confusion Matrix")

        st.markdown("""
        - **Baris:** Kategori aktual.
        - **Kolom:** Kategori hasil prediksi.
        - **Nilai diagonal:** Jumlah prediksi benar.
        - **Nilai di luar diagonal:** Jumlah prediksi salah.
        """)


    # =================================================
    # 13. INTERPRETASI SHAP
    # =================================================

    elif menu == "Interpretasi SHAP":

        judul_halaman(
            "Interpretasi Model dengan SHAP",
            "Visualisasi interpretasi model XGBoost "
            "menggunakan metode SHAP."
        )

        # Lokasi folder SHAP
        folder_shap = FOLDER_HASIL / "SHAP"
        folder_grafik = folder_shap / "Grafik_SHAP"

        st.divider()

        # =====================================
        # A. SHAP GLOBAL
        # =====================================

        st.subheader("A. Interpretasi SHAP Global")

        file_global = folder_grafik / "SHAP_Global.png"

        if file_global.exists():

            st.image(
                str(file_global),
                caption="SHAP Global Feature Importance",
                use_container_width=True
            )

        else:
            st.warning("Gambar SHAP Global tidak ditemukan.")

        st.divider()

        # =====================================
        # B. SHAP PER KELAS
        # =====================================

        st.subheader("B. Interpretasi SHAP Berdasarkan Kategori")

        kategori_shap = {
            "Ekstraksi atau Bedah Mulut":
                "SHAP_Ekstraksi_atau_Bedah_Mulut.png",

            "Endodontik":
                "SHAP_Endodontik.png",

            "Ortodontik":
                "SHAP_Ortodontik.png",

            "Periodontal":
                "SHAP_Periodontal.png",

            "Preventif":
                "SHAP_Preventif.png",

            "Prostodontik":
                "SHAP_Prostodontik.png",

            "Restoratif":
                "SHAP_Restoratif.png"
        }

        pilihan_kategori = st.selectbox(
            "Pilih Kategori Perawatan",
            list(kategori_shap.keys())
        )

        file_kategori = (
            folder_grafik / kategori_shap[pilihan_kategori]
        )

        if file_kategori.exists():

            st.image(
                str(file_kategori),
                caption=f"Interpretasi SHAP - {pilihan_kategori}",
                use_container_width=True
            )

        else:
            st.warning(
                f"Gambar untuk kategori {pilihan_kategori} "
                "tidak ditemukan."
            )

        st.divider()

        # =====================================
        # C. DATA SHAP GLOBAL
        # =====================================

        st.subheader("C. Data SHAP Global")

        file_data_global = folder_shap / "SHAP_Global.csv"

        if file_data_global.exists():

            data_global = pd.read_csv(file_data_global)

            st.dataframe(
                data_global,
                use_container_width=True,
                hide_index=True
            )

        st.divider()

        # =====================================
        # D. DATA SHAP PER KELAS
        # =====================================

        st.subheader("D. Data SHAP Per Kategori")

        file_data_kelas = folder_shap / "SHAP_Per_Kelas.csv"

        if file_data_kelas.exists():

            data_kelas = pd.read_csv(file_data_kelas)

            st.dataframe(
                data_kelas,
                use_container_width=True,
                hide_index=True
            )

        st.caption(
            "Seluruh visualisasi dan data diambil dari "
            "hasil interpretasi SHAP penelitian."
        )



    # =================================================
    # 14. HASIL KLASIFIKASI
    # =================================================

    elif menu == "Hasil Klasifikasi":

        judul_halaman(
            "Hasil Klasifikasi",
            "Hasil prediksi model XGBoost pada data pengujian."
        )

        if not FILE_HASIL_PREDIKSI.exists():

            st.error(
                "File Hasil_Prediksi_Data_Uji.csv "
                "tidak ditemukan."
            )

        else:

            hasil = baca_csv(FILE_HASIL_PREDIKSI)

            # INFORMASI HASIL PREDIKSI

            total_data = len(hasil)

            jumlah_benar = (
                hasil["Status_Prediksi"]
                .astype(str)
                .str.strip()
                .str.lower()
                .eq("benar")
                .sum()
            )

            jumlah_salah = total_data - jumlah_benar

            akurasi = (
                jumlah_benar / total_data
                if total_data > 0
                else 0
            )

            deret_angka([
                ("Total Data Uji", total_data),
                ("Prediksi Benar", jumlah_benar),
                ("Prediksi Salah", jumlah_salah),
                ("Akurasi Prediksi", format_persen(akurasi))
            ])

            st.divider()

            # FILTER STATUS PREDIKSI

            st.subheader(
                "Tabel Hasil Klasifikasi"
            )

            pilihan = st.selectbox(
                "Filter Status Prediksi",
                [
                    "Semua",
                    "Benar",
                    "Salah"
                ]
            )

            if pilihan != "Semua":

                hasil_tampil = hasil[
                    hasil["Status_Prediksi"]
                    .astype(str)
                    .str.strip()
                    .str.lower()
                    == pilihan.lower()
                ]

            else:

                hasil_tampil = hasil.copy()

            # PENCARIAN DATA

            pencarian = st.text_input(
                "Cari ID Data atau Kategori",
                placeholder="Contoh: DATA-0001 atau Preventif"
            )

            if pencarian:

                kolom_cari = [
                    "ID_Data",
                    "Kategori_Aktual",
                    "Kategori_Prediksi"
                ]

                mask = pd.Series(
                    False,
                    index=hasil_tampil.index
                )

                for kolom in kolom_cari:

                    if kolom in hasil_tampil.columns:

                        mask = mask | (
                            hasil_tampil[kolom]
                            .astype(str)
                            .str.contains(
                                pencarian,
                                case=False,
                                na=False
                            )
                        )

                hasil_tampil = hasil_tampil[mask]

            st.dataframe(
                hasil_tampil,
                use_container_width=True,
                hide_index=True
            )

            st.caption(
                f"Menampilkan {len(hasil_tampil)} "
                f"dari {total_data} data pengujian."
            )

            st.divider()

            # DISTRIBUSI STATUS PREDIKSI

            st.subheader(
                "Distribusi Status Prediksi"
            )

            distribusi_status = (
                hasil["Status_Prediksi"]
                .value_counts()
            )

            grafik_batang(distribusi_status, "Jumlah Data", ",d")

            st.divider()

            # DOWNLOAD HASIL

            st.subheader(
                "Unduh Hasil Klasifikasi"
            )

            csv_hasil = hasil.to_csv(
                index=False
            ).encode("utf-8-sig")

            st.download_button(
                label="Download Hasil Klasifikasi CSV",
                data=csv_hasil,
                file_name="Hasil_Klasifikasi_XGBoost.csv",
                mime="text/csv",
                use_container_width=True
            )

# =====================================================
# 17. AKHIR APLIKASI
# =====================================================