# Mata Kuliah: Proyek Pengembangan Sistem Cerdas
Nama : Hamim Faiz Mahbub <br>
Nim  : 22106050080

Nama : Zhafran Pradistyatama Kuncoro <br>
Nim  : 22106050089
# 🌿 Health Tracker

Health Tracker adalah aplikasi pemantau kesehatan dan nutrisi berbasis AI yang dibangun menggunakan Python dan Streamlit. Aplikasi ini membantu pengguna mencatat makanan harian, memantau asupan nutrisi, dan mendapatkan analisis risiko kesehatan personal.

## Fitur Utama

-   **📊 Dashboard Interaktif**: Visualisasi nutrisi harian (Kalori, Protein, Karbo, Lemak) dengan desain modern.
-   **🥑 Food Logger**: Pencarian database makanan lengkap dan input manual.
-   **🩺 AI Analysis**: Prediksi risiko kesehatan berdasarkan profil dan pola makan menggunakan *Machine Learning* (TensorFlow/Keras).
-   **🎨 Modern UI**: Antarmuka *Deep Teal & Sage* yang elegan dan responsif.

## Prasyarat

Sebelum menjalankan aplikasi, pastikan Anda memiliki:
-   Python 3.10 atau lebih baru.
-   Pip (Python Package Installer).

## Cara Install & Menjalankan

Ikuti langkah-langkah berikut untuk menjalankan project di komputer lokal Anda:

### 1. Clone Repository (atau Download)
```bash
git clone https://github.com/NorpajSucces/health-app.git
cd health-app
```

### 2. Buat Virtual Environment
Disarankan menggunakan virtual environment agar library tidak tercampur.
```bash
# Windows
python -m venv .venv
.venv\Scripts\Activate

# Mac/Linux
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies
Install semua library yang dibutuhkan dari file `requirements.txt`.
```bash
pip install -r requirements.txt
```

### 4. Jalankan Aplikasi
```bash
streamlit run src/apps.py
```
Aplikasi akan otomatis terbuka di browser Anda (biasanya di `http://localhost:8501`).

## Struktur Folder

```
health-app/
├── assets/           # Model AI & Scaler (.keras, .joblib)
├── data/             # Database CSV (users, food_logs, nilai-gizi)
├── src/              # Kode Program Utama
│   ├── apps.py       # Main Application & UI
│   └── utils.py      # Backend Logic & Helper Functions
├── .streamlit/       # Konfigurasi Tema
├── requirements.txt  # Daftar Library
└── README.md
```

## Teknologi

-   **Frontend**: Streamlit
-   **Data Processing**: Pandas, NumPy
-   **Visualization**: Plotly Express
-   **Machine Learning**: TensorFlow (Keras), Scikit-Learn

---

