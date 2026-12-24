# Weather-Aware Courier Drone

Kurir drone kota pada grid 21x21 dengan zona cuaca. Modul: pencarian jalur (A*, Greedy, BFS) + Fuzzy Mamdani + agen/GUI. Tanpa GA.

## Menjalankan (Python 3.9+)
    pip install -r requirements.txt
    python3 main.py             # GUI
    python3 -m src.benchmark    # headless

## Kontrol
`1` A*, `2` Greedy, `3` BFS, `A` preset Aman, `B` preset Kritis, `Space` play/pause, klik kiri toggle no-fly zone, `R` benchmark, `Esc` keluar.
Ganti algoritma/preset mengulang misi dari start; klik grid hanya replanning dari posisi drone.

## Biaya
Cerah 1, gerimis 3, badai 5, ditambah penalty fuzzy p (0..10): gerimis `3 + 5p/10`, badai `5 + 10p/10`. Cerah tetap 1.

## Heuristik A*
`h = manhattan * min_cost`. Gerak 4 arah membutuhkan minimal sejumlah manhattan langkah, tiap langkah berbiaya minimal `min_cost`, sehingga h tidak pernah overestimate (admissible dan consistent).

## Fuzzy
Mamdani: min (AND), min (implikasi), max (agregasi), centroid.

| Battery \ Weather | good | moderate | bad |
|---|---|---|---|
| high | low | low | medium |
| medium | low | medium | high |
| low | medium | high | high |

Battery dan weather adalah kondisi misi dari preset (tidak berkurang selama terbang).

## Konfigurasi (`config.json`)
Ukuran grid (minimal 15), biaya, `start`, `goals` (dikunjungi sesuai urutan), zona `[r1,c1,r2,c2]`, rintangan, preset, pasangan uji. Koordinat `(baris, kolom)`. Jika mengecilkan grid, sesuaikan juga titik-titiknya.

## Hasil (`reports/`)
`path_benchmark.csv`, `fuzzy_tests.csv`, `algo_comparison.png`, `fuzzy_membership.png`, `suboptimal_case.txt`.
Waktu eksekusi bergantung pada mesin; untuk laporan gunakan mode headless. NetworkX (opsional) mengisi kolom validasi `nx_optimal_cost`.
