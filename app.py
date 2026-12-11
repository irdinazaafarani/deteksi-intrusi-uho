import streamlit as st
import pandas as pd
import joblib
from collections import deque, defaultdict

st.set_page_config(page_title="Deteksi Intrusi Jaringan Kampus UHO", layout="wide")
st.title("Deteksi Intrusi Jaringan Kampus UHO dan Penentuan Isolasi Perangkat")
st.caption("Topologi jaringan adalah SIMULASI. Data serangan berasal dari dataset publik UNSW-NB15. "
           "Hasil hanya alat bantu; keputusan isolasi dikonfirmasi administrator jaringan.")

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
 ("Internet","Gateway"), ("Gateway","Core"),
 ("Core","SW-Fak1"), ("Core","SW-Fak2"), ("Core","SW-Lib"), ("Core","SW-DC"),
 ("SW-Fak1","PC-F1-1"), ("SW-Fak1","PC-F1-2"), ("SW-Fak1","Lab-1"),
 ("SW-Fak2","PC-F2-1"), ("SW-Fak2","PC-F2-2"), ("SW-Fak2","Lab-2"),
 ("SW-Lib","PC-Lib-1"), ("SW-Lib","WiFi-Lib"),
 ("SW-DC","Server-Akademik"), ("SW-DC","Server-Web"),
]
graf = defaultdict(list)
for a, b in edges:
    graf[a].append(b); graf[b].append(a)
SERVER = {"Server-Akademik", "Server-Web"}
PERANGKAT = ["PC-F1-1","PC-F1-2","Lab-1","PC-F2-1","PC-F2-2","Lab-2","PC-Lib-1","WiFi-Lib"]

def bfs_jalur(mulai, tujuan):
    antre = deque([[mulai]]); dilihat = {mulai}
    while antre:
        jalur = antre.popleft()
        if jalur[-1] in tujuan:
            return jalur
        for t in graf[jalur[-1]]:
            if t not in dilihat:
                dilihat.add(t); antre.append(jalur + [t])
    return None

def jangkauan(mulai, maks=2):
    lompatan = {mulai: 0}; antre = deque([mulai])
    while antre:
        n = antre.popleft()
        if lompatan[n] == maks: continue
        for t in graf[n]:
            if t not in lompatan:
                lompatan[t] = lompatan[n] + 1; antre.append(t)
    return lompatan

def dot(asal, jalur, isolasi):
    baris = ["graph G {", "rankdir=LR;", "node [shape=box, style=filled, fillcolor=white];"]
    for n in list(graf):
        warna = "white"
        if jalur and n in jalur: warna = "orange"
        if n == asal and jalur: warna = "red"
        if n == isolasi: warna = "lightblue"
        baris.append(f'"{n}" [fillcolor={warna}];')
    for a, b in edges:
        baris.append(f'"{a}" -- "{b}";')
    baris.append("}")
    return "\n".join(baris)

# ---------- Masukan ----------
st.sidebar.header("Masukan")
idx = st.sidebar.selectbox("Pilih contoh aliran jaringan", list(range(len(contoh))))
asal = st.sidebar.selectbox("Perangkat sumber aliran (simulasi)", PERANGKAT)
ambang = st.sidebar.slider("Ambang keputusan serangan", 0.05, 0.95, 0.50, 0.05)

baris = contoh.iloc[idx].copy()
st.sidebar.markdown("**Ubah nilai fitur utama (opsional)**")
for f in ["sbytes", "dbytes", "sttl", "ct_srv_src"]:
    if f in baris.index:
        baris[f] = st.sidebar.number_input(f, value=float(baris[f]), key=f"{f}_{idx}")

X = pd.DataFrame([baris[kolom].astype(float).values], columns=kolom)
p_lgb = float(lgb.predict_proba(X)[0, 1])
p_lda = float(lda.predict_proba(X)[0, 1])

# ---------- Hasil ----------
c1, c2 = st.columns(2)
c1.metric("LightGBM: peluang serangan", f"{p_lgb:.3f}")
c2.metric("LDA: peluang serangan", f"{p_lda:.3f}")
if "label" in contoh.columns:
    st.caption("Label sebenarnya pada contoh ini: " + ("serangan" if int(contoh.iloc[idx]["label"]) == 1 else "normal"))

if p_lgb < ambang:
    st.success(f"Aliran dari {asal} dinilai NORMAL (LightGBM). Tidak ada isolasi.")
else:
    jalur = bfs_jalur(asal, SERVER)
    isolasi = jalur[1]
    st.error(f"Aliran dari {asal} dinilai SERANGAN (LightGBM). Rekomendasi isolasi: {isolasi}")
    st.write("**Jalur terpendek ke server (BFS):** " + " → ".join(jalur))
    dampak = jangkauan(asal, 2)
    st.write("**Perangkat dalam 2 lompatan (cakupan dampak):** " +
             ", ".join(f"{n} ({h} lompatan)" for n, h in dampak.items() if h > 0))
    st.graphviz_chart(dot(asal, jalur, isolasi))
    st.warning("Alarm palsu mungkin terjadi. Konfirmasi administrator sebelum isolasi.")