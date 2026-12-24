# Narasi Video Demo (10-15 menit)

1. **Perkenalan (1-2 mnt):** anggota, tema kurir drone, arti warna grid, 7 tujuan, 3 modul (search, fuzzy, agen/GUI).
2. **Jalan utuh (2-3 mnt):** `python3 main.py`, preset A, tekan `1`, `Space`. Tunjukkan langkah, biaya, expanded, dan paket terkirim.
3. **Ubah kondisi (3 mnt):** tekan `B`; penalty dan biaya badai naik, rute ke tujuan 1 memutari dinding badai. Bandingkan dengan `A`. Klik sel di jalur untuk menunjukkan replanning. Coba `2` dan `3`.
4. **Bedah kode (3-4 mnt):** `_astar` (f = g + h, closed set), alasan admissible, beda `_greedy`/`_bfs`, `evaluate` (fuzzifikasi sampai centroid), tabel 9 aturan, `Grid.cost`, thread pada tombol `R`.
5. **Hasil (2-3 mnt):** tekan `R`, buka CSV dan grafik, bahas `suboptimal_case.txt`, expanded A* vs Greedy, batas Fuzzy (0 dan 100). Tutup dengan keterbatasan: battery tidak berkurang saat terbang, urutan tujuan tetap.

## Pertanyaan sidang yang mungkin muncul
- **Kenapa BFS tidak optimal?** Ia meminimalkan langkah, bukan biaya.
- **Kenapa Greedy expanded sedikit?** Hanya mengikuti h, risikonya jalur mahal.
- **Kenapa output fuzzy tidak pernah tepat 0 atau 10?** Centroid mengambil titik berat area himpunan.
