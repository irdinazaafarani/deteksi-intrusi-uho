# 🛡️ Sistem Deteksi Intrusi Jaringan Kampus UHO & Penentuan Isolasi Perangkat

Aplikasi web berbasis **Streamlit** untuk mendeteksi potensi serangan siber pada lalu lintas jaringan dan memberikan rekomendasi titik isolasi perangkat secara otomatis menggunakan pendekatan *Machine Learning* (**LightGBM** & **LDA**) serta algoritma penelusuran graf **Breadth-First Search (BFS)**.

🌐 **Live Demo Aplikasi:** [https://deteksi-intrusi-uho.streamlit.app](https://deteksi-intrusi-uho.streamlit.app)

---

## 📋 Deskripsi Proyek

Sistem ini dirancang sebagai alat bantu pendukung keputusan (*Decision Support System*) bagi administrator jaringan kampus Universitas Halu Oleo (UHO) dalam merespons insiden intrusi jaringan secara cepat dan terukur:

1. **Klasifikasi Intrusi Berbasis Machine Learning:**
   - Menggunakan dataset publik **UNSW-NB15** untuk mengevaluasi karakteristik aliran paket jaringan (seperti `sbytes`, `dbytes`, `sttl`, `ct_srv_src`, dan fitur lalu lintas lainnya).
   - Membandingkan hasil prediksi probabilitas serangan dari dua model: **LightGBM** (*Light Gradient-Boosting Machine*) sebagai model utama dan **LDA** (*Linear Discriminant Analysis*) sebagai pembanding.
2. **Penentuan Titik Isolasi & Analisis Dampak (BFS):**
   - Memodelkan topologi jaringan simulasi kampus UHO (*Internet → Gateway → Core → Switch Distribusi → Perangkat Pengguna & Server Pusat*) dalam struktur graf tak berarah.
   - Menggunakan algoritma **Breadth-First Search (BFS)** untuk mencari jalur terpendek dari perangkat sumber serangan menuju server kritis (`Server-Akademik` dan `Server-Web`).
   - Menentukan **titik karantina/isolasi optimal** (switch distribusi terdekat pada *hop* pertama) serta menghitung **radius dampak 2 lompatan** guna mencegah pergerakan lateral (*lateral movement*).
3. **Visualisasi Topologi Interaktif:**
   - Menampilkan peta topologi jaringan secara dinamis menggunakan **Graphviz** dengan kode warna status (sumber serangan, titik isolasi BFS, jalur terancam, dan server pusat).

> **Catatan:** Topologi jaringan pada aplikasi ini merupakan lingkungan **simulasi**, dan data lalu lintas berasal dari dataset publik **UNSW-NB15**. Eksekusi isolasi port pada perangkat fisik tetap memerlukan konfirmasi administrator jaringan untuk mengantisipasi *false positive*.

---

## 🗂️ Struktur Repositori

```text
deteksi-intrusi-uho/
├── app.py                   # Kode utama aplikasi web & antarmuka SOC Streamlit
├── requirements.txt         # Daftar pustaka Python (streamlit, lightgbm, scikit-learn, dll.)
├── packages.txt             # Dependensi sistem Linux untuk rendering diagram Graphviz
├── README.md                # Dokumentasi proyek
└── model/
    ├── lightgbm.pkl         # Model terlatih LightGBM
    ├── lda.pkl              # Model terlatih Linear Discriminant Analysis (LDA)
    ├── kolom.pkl            # Daftar urutan fitur masukan model
    ├── proto_top.pkl        # Metadata protokol jaringan
    └── contoh_aliran.csv    # Sampel aliran paket jaringan (Normal & Serangan) dari UNSW-NB15
