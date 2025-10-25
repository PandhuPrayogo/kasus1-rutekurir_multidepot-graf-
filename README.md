# Multi-Depot Vehicle Routing Problem (MDVRP)

## Deskripsi Proyek

Implementasi UTS untuk varian Multi-Depot Vehicle Routing Problem (MDVRP) dengan dua pendekatan solusi:

1. **Baseline** — Greedy Nearest Neighbour + 2-Opt (heuristik cepat)
2. **Optimized** — Voronoi allocation + Held-Karp (bitmask DP) per cluster (optimal untuk cluster kecil)

## Struktur Direktori

```
kasus1_mdvrp/
├── code/
│   ├── utils.py                   # Pembacaan data, matriks jarak (haversine)
│   ├── baseline_nn_2opt.py        # NN + 2-opt (baseline)
│   ├── optimized_voronoi_dp.py    # Voronoi + Held-Karp + fallback
│   └── run_program.py             # Runner: jalankan baseline & optimized
├── data/
│   └── McDonalds.csv              # Dataset contoh
├── results/
│   └── comparison_summary.csv     # Output ringkasan hasil
├── requirements.txt
└── README.md
```

## Instalasi dan Setup

### 1. Buat Virtual Environment (Opsional)

**Windows:**

```bash
python -m venv venv
venv\Scripts\activate
```

**macOS / Linux:**

```bash
python -m venv venv
source venv/bin/activate
```

### 2. Install Dependensi

```bash
pip install -r requirements.txt
```

### 3. Persiapan Dataset

Letakkan dataset CSV di folder `data/` (contoh: `McDonalds.csv`).

**Format yang didukung:**

- Kolom `lat` & `lon`, atau
- Kolom `geometry.coordinates` dengan format `[lon, lat]`

## Cara Menjalankan

Jalankan program dari root direktori proyek:

```bash
python code/run_program.py
```

**Output:**

- Ringkasan hasil disimpan di `results/comparison_summary.csv`
- Detail tambahan (debug/per-depot) ditampilkan di terminal

## Penjelasan File Utama

### `utils.py`

Fungsi utilitas untuk:

- Pembacaan CSV fleksibel
- Deteksi kolom koordinat otomatis
- Membangun matriks jarak menggunakan formula haversine (dalam km)

### `baseline_nn_2opt.py`

Implementasi algoritma heuristik:

- **Nearest Neighbour** untuk konstruksi rute awal
- **2-Opt** untuk perbaikan lokal
- Cepat dan cocok untuk dataset besar

### `optimized_voronoi_dp.py`

Implementasi algoritma optimal:

- Alokasi pelanggan ke depot terdekat menggunakan **Voronoi diagram**
- **Held-Karp** (bitmask DP) untuk cluster dengan ukuran m ≤ 20
- Fallback ke NN+2-opt untuk cluster besar
- Return: `details`, `total_cost`, `exec_time`

### `run_program.py`

Runner utama yang menjalankan:

1. Load data
2. Build distance matrix
3. Jalankan kedua algoritma
4. Simpan ringkasan hasil

## Output yang Dihasilkan

### Terminal

- Ringkasan waktu eksekusi
- Total jarak untuk setiap algoritma
- Debug info per-depot (jika diaktifkan)

### File `results/comparison_summary.csv`

Kolom:

- `Algorithm` — Nama algoritma
- `Total_Distance` — Total jarak tempuh (km)
- `Execution_Time(s)` — Waktu eksekusi (detik)

## Tips Debugging

1. **Error "Could not detect coordinates columns"**

   - Pastikan dataset memiliki kolom `lat`/`lon` atau `geometry`
   - Periksa dengan `pd.read_csv(...).columns`

2. **Optimized menghasilkan total 0.0**

   - Cek apakah `customers` list kosong
   - Periksa ukuran grup Voronoi
   - Verifikasi mapping indeks

3. **Menjalankan dari folder `code/`**
   - Pastikan import relatif sesuai
   - Atau gunakan `python -m` jika folder dijadikan paket

## Pernyataan Keaslian (Untuk Laporan UTS)

> **Pernyataan Keaslian**
>
> Kami menyatakan bahwa kode dan laporan ini adalah hasil kerja kelompok kami. Ide algoritma yang digunakan adalah materi umum yang dipelajari (Held-Karp, Nearest Neighbour, 2-Opt); implementasi, eksperimen, dan analisis dilakukan oleh anggota tim: [Nama1, Nama2, Nama3]. Jika ada penggunaan sumber eksternal (paper, blog, AI), kami mencantumkan referensi dan menjelaskan bagian yang diadaptasi.

**Jika menggunakan bantuan AI:**

> Bagian kode X dihasilkan atau dibantu oleh AI (ChatGPT) dan telah saya modifikasi, verifikasi, dan pahami sepenuhnya.

## Referensi

Wajib dicantumkan dalam bibliografi laporan UTS:

1. Held, M., & Karp, R. M. (1962). A dynamic programming approach to sequencing problems. _Journal of the Society for Industrial and Applied Mathematics_.

2. Lin, S., & Kernighan, B. W. (1973). An effective heuristic algorithm for the travelling-salesman problem. _Operations Research_.

3. Sinnott, R. W. (1984). Virtues of the Haversine (jarak geodesik).

4. Kaggle — McDonald's Store Locations dataset.

5. Dokumentasi Python: `functools.lru_cache`, `math.dist`, `pandas`.

---

**Catatan:** Pastikan semua referensi di atas dicantumkan dalam laporan UTS Anda, tidak hanya di README.
