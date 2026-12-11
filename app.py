import streamlit as st
import pandas as pd
import joblib
from collections import deque, defaultdict

st.set_page_config(
    page_title="SOC Kampus UHO — Deteksi Intrusi & Isolasi Jaringan",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------- Custom CSS ----------
css_style = (
    "<style>"
    ".block-container { padding-top: 1.5rem; padding-bottom: 2rem; }"
    ".hero-banner { background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 60%, #1d4ed8 100%); "
    "padding: 1.5rem 2rem; border-radius: 14px; color: #ffffff; margin-bottom: 1.25rem; "
    "box-shadow: 0 4px 14px rgba(15, 23, 42, 0.15); }"
    ".hero-banner h1 { color: #ffffff; font-size: 1.7rem; margin: 0 0 0.4rem 0; font-weight: 700; }"
    ".hero-banner p { color: #dbeafe; font-size: 0.92rem; margin: 0; line-height: 1.5; }"
    ".badge-simulasi { display: inline-block; background-color: rgba(255,255,255,0.16); "
    "border: 1px solid rgba(255,255,255,0.3); color: #f8fafc; font-size: 0.75rem; "
    "font-weight: 600; padding: 0.2rem 0.65rem; border-radius: 999px; margin-bottom: 0.6rem; }"
    "div[data-testid='stMetric'] { background-color: #f8fafc; border: 1px solid #e2e8f0; "
    "padding: 0.9rem 1.1rem; border-radius: 12px; box-shadow: 0 1px 3px rgba(0,0,0,0.04); }"
    ".legend-box { display: flex; flex-wrap: wrap; gap: 12px; background: #f8fafc; "
    "border: 1px solid #e2e8f0; padding: 0.65rem 1rem; border-radius: 10px; font-size: 0.83rem; margin-top: 0.5rem; }"
    ".legend-item { display: flex; align-items: center; gap: 6px; color: #334155; font-weight: 500; }"
    ".dot { height: 12px; width: 12px; border-radius: 3px; display: inline-block; border: 1px solid rgba(0,0,0,0.2); }"
    "</style>"
)
st.markdown(css_style, unsafe_allow_html=True)

# ---------- Hero Header ----------
hero_html = (
    '<div class="hero-banner">'
    '<span class="badge-simulasi">🛡️ CAMPUS NETWORK SOC • TOPOLOGI SIMULASI UNSW-NB15</span>'
    '<h1>Deteksi Intrusi Jaringan Kampus UHO & Penentuan Isolasi Perangkat</h1>'
    '<p>Sistem pendukung keputusan berbasis <b>LightGBM</b> & <b>Linear Discriminant Analysis (LDA)</b> '
    'dengan penelusuran jalur serangan otomatis menggunakan algoritma <b>Breadth-First Search (BFS)</b>. '
    'Keputusan akhir isolasi tetap memerlukan konfirmasi administrator jaringan.</p>'
    '</div>'
)
st.markdown(hero_html, unsafe_allow_html=True)

@st.cache_resource
def muat():
    lgb = joblib.load("model/lightgbm.pkl")
    lda = joblib.load("model/lda.pkl")
    kolom = joblib.load("model/kolom.pkl")
    contoh = pd.read_csv("model/contoh_aliran.csv")
    return lgb, lda, kolom, contoh

lgb, lda, kolom, contoh = muat()

# ---------- Graf topologi simulasi + BFS ----------
edges = [
    ("Internet", "Gateway"), ("Gateway", "Core"),
    ("Core", "SW-Fak1"), ("Core", "SW-Fak2"), ("Core", "SW-Lib"), ("Core", "SW-DC"),
    ("SW-Fak1", "PC-F1-1"), ("SW-Fak1", "PC-F1-2"), ("SW-Fak1", "Lab-1"),
    ("SW-Fak2", "PC-F2-1"), ("SW-Fak2", "PC-F2-2"), ("SW-Fak2", "Lab-2"),
    ("SW-Lib", "PC-Lib-1"), ("SW-Lib", "WiFi-Lib"),
    ("SW-DC", "Server-Akademik"), ("SW-DC", "Server-Web"),
]
graf = defaultdict(list)
for a, b in edges:
    graf[a].append(b)
    graf[b].append(a)

SERVER = {"Server-Akademik", "Server-Web"}
PERANGKAT = ["PC-F1-1", "PC-F1-2", "Lab-1", "PC-F2-1", "PC-F2-2", "Lab-2", "PC-Lib-1", "WiFi-Lib"]

def bfs_jalur(mulai, tujuan):
    antre = deque([[mulai]])
    dilihat = {mulai}
    while antre:
        jalur = antre.popleft()
        if jalur[-1] in tujuan:
            return jalur
        for t in graf[jalur[-1]]:
            if t not in dilihat:
                dilihat.add(t)
                antre.append(jalur + [t])
    return None

def jangkauan(mulai, maks=2):
    lompatan = {mulai: 0}
    antre = deque([mulai])
    while antre:
        n = antre.popleft()
        if lompatan[n] == maks:
            continue
        for t in graf[n]:
            if t not in lompatan:
                lompatan[t] = lompatan[n] + 1
                antre.append(t)
    return lompatan

def dot(asal, jalur, isolasi):
    baris = [
        "graph G {",
        'rankdir=LR;',
        'bgcolor="transparent";',
        'splines=polyline;',
        'nodesep=0.25;',
        'ranksep=0.55;',
        'node [shape=box, style="rounded,filled", fontname="Helvetica", fontsize=10, penwidth=1.4, margin="0.12,0.06"];',
        'edge [color="#94a3b8", penwidth=1.5];'
    ]
    edge_jalur = set()
    if jalur:
        for i in range(len(jalur) - 1):
            edge_jalur.add((jalur[i], jalur[i + 1]))
            edge_jalur.add((jalur[i + 1], jalur[i]))

    for n in list(graf):
        fill = "#ffffff"
        border = "#cbd5e1"
        fontc = "#1e293b"
        if n in SERVER:
            fill = "#ecfdf5"
            border = "#10b981"
        if jalur and n in jalur:
            fill = "#fef3c7"
            border = "#f59e0b"
            fontc = "#78350f"
        if n == asal:
            if jalur:
                fill = "#ef4444"
                border = "#991b1b"
                fontc = "#ffffff"
            else:
                fill = "#dcfce7"
                border = "#16a34a"
                fontc = "#14532d"
        if isolasi and n == isolasi:
            fill = "#3b82f6"
            border = "#1d4ed8"
            fontc = "#ffffff"
        baris.append(f'"{n}" [fillcolor="{fill}", color="{border}", fontcolor="{fontc}"];')

    for a, b in edges:
        if (a, b) in edge_jalur:
            baris.append(f'"{a}" -- "{b}" [color="#f59e0b", penwidth=2.6];')
        else:
            baris.append(f'"{a}" -- "{b}";')
    baris.append("}")
    return "\n".join(baris)

# ---------- Sidebar Masukan ----------
st.sidebar.markdown("## ⚙️ Panel Simulasi Aliran")
idx = st.sidebar.selectbox(
    "Pilih sampel aliran paket (UNSW-NB15)",
    list(range(len(contoh))),
    format_func=lambda i: f"Sampel #{i} ({'Serangan' if 'label' in contoh.columns and int(contoh.iloc[i]['label']) == 1 else 'Normal'})"
    if "label" in contoh.columns else f"Sampel #{i}"
)
asal = st.sidebar.selectbox("Perangkat sumber aliran (simulasi)", PERANGKAT)
ambang = st.sidebar.slider("Ambang batas keputusan serangan", 0.05, 0.95, 0.50, 0.05)

baris = contoh.iloc[idx].copy()
with st.sidebar.expander("🔧 Ubah Nilai Fitur Utama (Opsional)", expanded=True):
    for f in ["sbytes", "dbytes", "sttl", "ct_srv_src"]:
        if f in baris.index:
            baris[f] = st.number_input(f, value=float(baris[f]), key=f"{f}_{idx}")

X = pd.DataFrame([baris[kolom].astype(float).values], columns=kolom)
p_lgb = float(lgb.predict_proba(X)[0, 1])
p_lda = float(lda.predict_proba(X)[0, 1])

serangan = p_lgb >= ambang
jalur = bfs_jalur(asal, SERVER) if serangan else None
isolasi = jalur[1] if jalur else None
label_asli = None
if "label" in contoh.columns:
    label_asli = "SERANGAN" if int(contoh.iloc[idx]["label"]) == 1 else "NORMAL"

# ---------- Baris KPI Metrik ----------
m1, m2, m3, m4 = st.columns(4)
m1.metric("Peluang Serangan (LightGBM)", f"{p_lgb:.3f}", delta=f"{p_lgb - ambang:+.3f} dari ambang", delta_color="inverse")
m2.metric("Peluang Serangan (LDA)", f"{p_lda:.3f}", delta=f"{p_lda - ambang:+.3f} dari ambang", delta_color="inverse")
m3.metric("Status Klasifikasi", "INTRUSI" if serangan else "AMAN", delta=f"Label asli: {label_asli}" if label_asli else None, delta_color="off")
m4.metric("Rekomendasi Isolasi (BFS)", isolasi if isolasi else "Tidak Perlu", delta=f"Sumber: {asal}", delta_color="off")

st.markdown("")

# ---------- Tab Utama ----------
tab1, tab2 = st.tabs(["🗺️ Analisis Mitigasi & Topologi Jaringan", "📊 Detail Fitur Aliran Paket"])

with tab1:
    col_kiri, col_kanan = st.columns([1.05, 1.35], gap="large")

    with col_kiri:
        st.subheader("Hasil Evaluasi & Mitigasi")
        if not serangan:
            st.success(f"✅ **Lalu Lintas Normal** — Aliran paket dari perangkat **{asal}** berada di bawah ambang batas (`{ambang:.2f}`). Tidak diperlukan tindakan isolasi jaringan.")
            st.info(f"ℹ️ **Info Perangkat:** **{asal}** terhubung langsung ke switch distribusi **{graf[asal][0]}** dalam topologi simulasi kampus UHO.")
        else:
            st.error(f"🚨 **Intrusi Terdeteksi!** — Aliran dari **{asal}** terklasifikasi sebagai serangan oleh model LightGBM (`{p_lgb:.3f}`).")
            st.markdown(f"**Tindakan Isolasi Disarankan:**\n- 🔒 **Putus / Karantina Port:** **`{isolasi}`** (hop pertama terdekat dari `{asal}` untuk memutus rambatan menuju server pusat).")

            st.markdown("**Rute Terpendek ke Server Pusat (BFS):**")
            st.code(" ➔ ".join(jalur), language=None)

            dampak = jangkauan(asal, 2)
            st.markdown("**Perangkat dalam Radius 2 Lompatan (Cakupan Dampak):**")
            for n, h in dampak.items():
                if h > 0:
                    st.markdown(f"- `{n}` — jarak **{h} lompatan** dari sumber")

            st.warning("⚠️ **Catatan Administrator:** Alarm palsu (*false positive*) dapat terjadi. Verifikasi log paket sebelum mengeksekusi isolasi port pada switch.")

    with col_kanan:
        st.subheader("Peta Topologi Simulasi Kampus UHO")
        st.graphviz_chart(dot(asal, jalur, isolasi), use_container_width=True)
        legend_html = (
            '<div class="legend-box">'
            '<div class="legend-item"><span class="dot" style="background:#ef4444;"></span> Sumber Serangan</div>'
            '<div class="legend-item"><span class="dot" style="background:#dcfce7; border-color:#16a34a;"></span> Sumber Normal</div>'
            '<div class="legend-item"><span class="dot" style="background:#3b82f6;"></span> Titik Isolasi (BFS)</div>'
            '<div class="legend-item"><span class="dot" style="background:#fef3c7; border-color:#f59e0b;"></span> Jalur Terancam</div>'
            '<div class="legend-item"><span class="dot" style="background:#ecfdf5; border-color:#10b981;"></span> Server Pusat</div>'
            '</div>'
        )
        st.markdown(legend_html, unsafe_allow_html=True)

with tab2:
    st.subheader(f"Nilai Fitur Aliran Jaringan — Sampel #{idx}")
    df_fitur = pd.DataFrame({
        "Nama Fitur": kolom,
        "Nilai Input": [float(baris[c]) for c in kolom]
    })
    st.dataframe(df_fitur, use_container_width=True, hide_index=True)
