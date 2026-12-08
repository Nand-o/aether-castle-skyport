# Aether Castle Skyport

![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![raylib](https://img.shields.io/badge/raylib%20%28pyray%29-6.0.1-black)
![NumPy](https://img.shields.io/badge/NumPy-2.3.5-013243?logo=numpy&logoColor=white)
![Status](https://img.shields.io/badge/status-final-brightgreen)

Diorama interaktif 3D sebuah pulau melayang dengan kastil, dermaga kapal langit, bendera raksasa, dan kawanan wyvern. Proyek akhir mata kuliah **Animasi Komputer** (Semester 5, dosen Med Irzal). Dikembangkan dengan **Python, raylib (`pyray`), dan NumPy**. Algoritma animasi dan simulasi diimplementasikan di Python tanpa mesin fisika eksternal.

## Daftar Isi

- [Tentang Proyek](#tentang-proyek)
- [Fitur](#fitur)
- [Status Pengerjaan](#status-pengerjaan)
- [World Statis dan Cakupan GLB](#world-statis-dan-cakupan-glb)
- [Tech Stack](#tech-stack)
- [Menjalankan Secara Lokal](#menjalankan-secara-lokal)
- [Verifikasi Integrasi](#verifikasi-integrasi)
- [Kontrol](#kontrol)
- [Interaksi Antarmodul](#interaksi-antarmodul)
- [Struktur Repo](#struktur-repo)
- [Tim](#tim)
- [Atribusi Kode](#atribusi-kode)
- [Rujukan](#rujukan)
- [Kontribusi](#kontribusi)

## Tentang Proyek

Diorama ini dirancang untuk menghubungkan tiga modul simulasi dalam satu adegan.

- **Kapal langit** berputar mengelilingi pulau di jalur Catmull-Rom tertutup. Tabel arc-length membantu meratakan laju, sementara ease dan kawanan di depan dapat memperlambat kapal.
- **Bendera raksasa** di menara utara berkibar karena angin, dan berkibar lebih kencang saat kapal lewat.
- **Kawanan wyvern** terbang di atas kastil, berbelok menjauhi rintangan, dan berpencar saat kapal mendekat. Kapal melambat saat wyvern terdeteksi di depannya.

`main.py` menjalankan semua modul dengan satu `dt` dari game loop. Target aplikasi gabungan adalah **60 FPS pada 1280 × 720**.

## Fitur

| Modul | Materi | Isi |
| :--- | :--- | :--- |
| **A — Kapal langit** | P5–P7: kurva & gerak terkendali | Catmull-Rom tertutup 3D, tabel arc-length (kecepatan konstan), ease-in/out ke dermaga, arah hadap dari tangen kurva |
| **C — Bendera kastil** | P15–P16: pegas & kain | Pegas-massa dan Verlet + constraint jarak (12 grup), angin per segitiga, render dua sisi dengan satu panggilan gambar per segitiga, 4 substep × 2 iterasi |
| **D — Kawanan wyvern** | P17–P18: boids | Cohesion, separation, dan alignment pada 50 boid 3D, Euler semi-implisit, penghindaran rintangan dari landmark world dan kapal bergerak, visual tiga segitiga Raylib per wyvern |

Setiap modul memiliki kontrol dan metrik di layar, seperti regangan kain, simpangan kecepatan kapal, atau polarisasi kawanan. HUD gabungan menampilkan FPS.

## Status Pengerjaan

- [x] Repo, `.gitignore`, `requirements.txt`, dan kode praktikum A, C, dan D di `reference/dosen/`
- [x] Modul A mempunyai inti gerak kapal, rute tertutup 3D, arc-length, ease, keluaran keadaan kapal, dan respons terhadap masukan jumlah boid di depan.
- [x] Modul C mempunyai harness mandiri dengan kapal tiruan, kontrol, dan HUD. `F1` menyalakan atau mematikan pengaruh kapal tiruan pada kain.
- [x] Viewer `world_scene.py` memuat lingkungan statis C14, dengan kamera orbit dan mode pembanding primitif W3.
- [x] Harness mandiri Modul A dengan visualisasi, kontrol, HUD, dan kawanan tiruan `N` untuk menguji D→A.
- [x] Modul D berjalan mandiri dengan kontrol P18, bola kapal tiruan, proxy menara dan HUD.
- [x] `main.py` menghubungkan A→C dan A↔D dengan satu `dt`, bantuan `H`, rekam CSV `L`, dan sakelar `F1`–`F3`.
- [x] Pengukuran kinerja aplikasi gabungan dengan C14 pada HP Victus 15.
- [x] Laporan akhir, video demo, dan slide.
- [ ] Review integrasi dan latihan Q&A.
- [ ] Bendera kecil di dermaga (tambahan Tier 2) tidak dikerjakan pada versi pengumpulan.

## World Statis dan Cakupan GLB

Viewer saat ini menampilkan lingkungan C14 yang disiapkan di Blender dan diekspor sebagai [GLB statis](assets/skyport_world.glb). Jalur ini memberi detail pada tebing, courtyard, rampart, dan struktur dermaga. GLB dipakai untuk menggambar lingkungan. Gerak serta interaksi kapal, bendera, dan kawanan tetap menjadi tanggung jawab modul Python.

Brief v3.1 §4.2 menetapkan primitif Raylib sebagai baseline. Berdasarkan konfirmasi dosen kepada tim, aset visual GLB diizinkan untuk lingkungan statis C14 pada pengumpulan dan demo. Penilaian berfokus pada algoritma dan perhitungan animasi. Wyvern pada versi ini digambar dengan tiga segitiga Raylib yang diorientasikan dari kecepatan boid. Aplikasi memakai world primitif W3 jika GLB gagal dimuat. [Cara menjalankan viewer world](assets/README.md)

Kapal memakai [GLB Hero Skyship C15](assets/hero_skyship.glb) (480 segitiga) hanya sebagai tampilan. Posisi, arah hadap, kecepatan, dan interaksi kapal tetap dihitung Modul A dari kurva Catmull-Rom. Setiap frame, sumbu kanan, atas, dan maju kapal disusun menjadi matriks model GLB. Semua titik model berada di dalam radius kapal 4,5 m, jadi interaksi dengan kawanan dan bendera tidak berubah. Jika GLB kapal gagal dimuat, kapal digambar dengan bentuk dasar Raylib seperti sebelumnya.

## Tech Stack

- **Python 3.13**
- **raylib 6.0.1** lewat `pyray`: jendela, input, kamera, dan menggambar saja
- **NumPy 2.3.5**: semua perhitungan simulasi

Versi dipatok di [`requirements.txt`](requirements.txt), sama dengan laptop demo (HP Victus 15).

## Menjalankan Secara Lokal

Clone repo dengan perintah berikut.

```bash
git clone https://github.com/Nand-o/aether-castle-skyport.git
cd aether-castle-skyport
```

Buat virtual environment Python 3.13 dan pasang dependensi.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Jalankan program lengkap. Semua modul berbagi satu `dt` dalam jendela 1280 × 720.

```bash
python main.py                        # program lengkap dengan C14, kapal, bendera, dan kawanan
```

Tekan `L` untuk mulai atau berhenti merekam metrik ke `logs/run_<tanggal>_<jam>.csv`, sekitar 10 baris per detik.

Untuk memeriksa sambungan antarmodul tanpa membuka jendela, jalankan cek 30 detik. Cek ini mencetak kecepatan kapal, regangan bendera, dan angin kapal di bendera setiap 10 detik.

```bash
python main.py --cek                  # semua interaksi menyala
python main.py --cek F1 W             # F1 dimatikan dan angin kencang, angin kapal di bendera harus 0
```

Setiap modul dan viewer world juga bisa dijalankan secara mandiri.

```bash
python mod_a_skyship.py               # tahan N untuk kawanan tiruan (uji D→A)
python mod_c_cloth.py                 # bendera kastil + kapal tiruan
python mod_d_boids.py                 # klik kiri untuk memulai lintasan kapal tiruan
python world_scene.py                 # world statis C14
python world_scene.py --primitives    # pembanding W3
```

## Verifikasi Integrasi

1. Pada harness Modul D, tekan `H` untuk bantuan, coba `1`, `2`, dan `3` untuk mengganti aturan kawanan, lalu klik kiri dan amati jarak terdekat ke kapal uji.
2. Pada `main.py`, gunakan `R` untuk menyamakan kondisi awal saat membandingkan interaksi. `F1` memengaruhi **angin kapal** di panel C. `F2` memengaruhi respons kawanan ketika kapal mendekat. `F3` memengaruhi **boid di depan** dan **skala** di panel A.

Pada commit `43f1d66`, dua pengukuran aplikasi gabungan di HP Victus 15 (Core i5-12450H, RTX 3050 Laptop GPU) menghasilkan rata-rata **59,79 FPS** dan **59,48 FPS** dari jumlah frame per waktu aktual. Masing-masing run memakai C14 pada 1280 × 720, 50 wyvern, angin normal, F1–F3 aktif, pemanasan 15 detik dan pengukuran 120 detik. Kain dan kawanan mencatat nol reset pada kedua run.

Uji lintasan A dan D selama 300 detik simulasi dengan seed 1 dan `dt = 1/60` s memberi jarak bebas minimum **5,16 m** antara pusat boid dan batas radius kapal 4,5 m saat F2 dan F3 aktif. Saat F3 dimatikan untuk membandingkan F2 pada lintasan kapal yang sama, jarak bebas minimum adalah **−1,80 m** dengan F2 aktif dan **−3,46 m** dengan F2 mati. Nilai negatif berarti pusat boid masuk ke dalam radius uji kapal. F2 memberi gaya penghindaran, sehingga masih ada kemungkinan tumpang tindih saat kapal melaju tanpa perlambatan F3.

Tabel A/B berikut (brief §6.3) diukur pada commit `6836ff9` tanpa jendela, memakai `langkah()` dan `buat_modul()` dari `main.py` selama 120 detik simulasi dengan `dt = 1/60` s, seed bawaan `Flock`, dan angin normal. Setiap kolom dimulai dari kondisi awal yang sama. Jarak diukur dari pusat kapal ke pusat wyvern terdekat, sama dengan `tambahan_hud_d`.

| Ukuran | Semua ON | Semua OFF | F1 off | F2 off | F3 off |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Jarak wyvern terdekat ke pusat kapal | 16,35 m | 1,04 m | 16,35 m | 0,51 m | 8,13 m |
| Frame dengan wyvern < 4,5 m dari pusat kapal | 0 | 166 | 0 | 253 | 0 |
| Skala laju kapal minimum (D→A) | 0,51 | 1,00 | 0,51 | 0,50 | 1,00 |
| Angin kapal maksimum di bendera (A→C) | 8,07 m/s | 0 | 0 | 7,98 m/s | 8,03 m/s |
| Laju ujung bendera maksimum | 3,95 m/s | 2,96 m/s | 2,96 m/s | 3,74 m/s | 4,17 m/s |
| Polarisasi minimum (detik 10–120) | 0,19 | 0,84 | 0,19 | 0,84 | 0,36 |
| Reset kain / kawanan | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |

Polarisasi dihitung mulai detik ke-10 karena arah awal wyvern masih acak dari `spawn`. Saat interaksi menyala, polarisasi turun sampai 0,19 karena kawanan terbelah oleh kapal lalu menyatu lagi (A→D). Tanpa F2 kawanan tidak menghindar, sehingga ada 253 frame dengan wyvern di dalam radius 4,5 m. Tanpa F3 kapal tidak melambat (skala tetap 1,00) dan jarak terdekat turun ke 8,13 m. F1 hanya mengubah bendera: angin kapal menjadi 0 dan laju ujung bendera turun dari 3,95 ke 2,96 m/s.

## Kontrol

Tabel berikut adalah peta kontrol `main.py`. Tekan `H` di dalam program untuk melihat daftar yang sama. Tombol global dibaca oleh `main.py`, sedangkan tombol modul dibaca oleh `handle_input()` milik modul itu sendiri. Pada harness mandiri, tombol modul tetap sama.

| Tombol | Fungsi | Lingkup |
| :--- | :--- | :--- |
| `H` | Bantuan (daftar semua tombol) | Global |
| `P` / `R` | Jeda / ulang | Global |
| `←` `→` | Putar kamera | Global |
| `W` | Angin kencang on/off | Global |
| `L` | Mulai / berhenti rekam CSV | Global |
| `F1` / `F2` / `F3` | Interaksi A→C / A→D / D→A on/off | Global |
| `T` | Mode arc-length ↔ t seragam | Modul A |
| `E` | Ease-in/out on/off | Modul A |
| `[` `]` | Putaran lebih lambat / lebih cepat | Modul A |
| `M` | Metode Verlet ↔ pegas-massa | Modul C |
| `B` | Pegas lentur on/off | Modul C |
| `+` `-` | Iterasi Verlet | Modul C |
| `1` `2` `3` | Cohesion / separation / alignment on/off | Modul D |

## Interaksi Antarmodul

Modul tidak saling import. Hanya `main.py` yang meng-import modul dan meneruskan keluaran satu modul ke modul lain.

| Tombol | Arah | Data | Efek |
| :---: | :---: | :--- | :--- |
| `F2` | A → D | Posisi kapal | Kawanan membelok menjauhi kapal di dalam radius pengaruh |
| `F3` | D → A | Jumlah wyvern dalam kerucut di depan kapal | Skala laju kapal menyesuaikan secara bertahap dengan batas bawah 0,5 |
| `F1` | A → C | Posisi dan kecepatan kapal | Angin tambahan di sekitar bendera saat kapal lewat |

A↔D adalah pasangan dua arah dan A→C adalah interaksi ketiga. Interaksi yang dimatikan dengan tombol F dikirim sebagai `None`, atau `0` wyvern untuk D→A. Dengan begitu, modul tidak perlu tahu soal tombol F.

### Urutan update per frame

Setiap frame, `main.py` memotong `dt = min(frame_time, 1/30)`. Frame dengan `dt = 0`, misalnya saat jeda, dilewati. Setelah itu, `langkah()` menjalankan modul dengan urutan berikut.

1. `kawanan.hitung_di_depan(kapal)` untuk D→A.
2. `kapal.update(dt, n_boid_depan)`.
3. `kawanan.update(dt, kapal)` memakai posisi kapal yang baru (A→D).
4. `bendera.update(dt, angin_global, kapal)` memakai posisi kapal yang baru (A→C).

### Kontrak antarmodul

Nama di bawah dipakai langsung oleh `main.py`. Kalau ada nama yang berubah, `main.py` dan README perlu ikut diubah.

**Modul A** (`mod_a_skyship.py`, kelas `Skyship()`)
- `update(dt, n_boid_depan=0)`, `handle_input()`, `render_3d()`, `render_rute()`
- `get_export_state()` → `{"pos", "vel", "forward", "radius"}`. `pos`, `vel`, dan `forward` berupa salinan array NumPy (3,), `forward` adalah vektor satuan, dan `radius` = 4,5 m.
- `get_metrics()` → `ship_speed` (m/s), `speed_sigma` (%), `speed_scale`, `boids_ahead`, `mode_arc`, `ease`, `t`, `s`, `path_length` (m), `step_ms`
- atribut `t_lap` (s) untuk HUD

**Modul C** (`mod_c_cloth.py`, kelas `Banner(TIANG=...)`)
- `update(dt, angin_global, kapal=None)` dengan `kapal` = keluaran `get_export_state()` Modul A atau `None`
- `handle_input()`, `render_3d()`
- `get_metrics()` → `stretch_mean`, `stretch_max` (pecahan, bukan %), `ship_wind_at_banner` (m/s), `tip_speed`, `mode`, `substeps`, `iters`, `bending`, `resets`, `step_ms`

**Modul D** (`mod_d_boids.py`, kelas `Flock(n=50, seed=1, menara=())`)
- `update(dt, kapal=None)`, `hitung_di_depan(kapal) -> int`, `handle_input()` (tombol `1` `2` `3`), `render_3d()`
- `get_export_state()` → salinan `pos` dan `vel`, masing-masing array NumPy (N, 3).
- `get_metrics()` → `polarization`, `nn_dist` (m), `n_boids`, `min_ship_dist` (m), `resets`, `step_ms`.

**World** (`world_scene.py`, bukan modul simulasi)
- `muat_model_dunia()`, `gambar_langit(model)`, `gambar_dunia(model)`
- `Kamera()` dengan atribut `cam` dan metode `update(dt)`
- `get_landmarks()["tiang_bendera"]` sebagai posisi tiang untuk `Banner`
- `get_landmarks()["menara"]` menyediakan 13 proxy berbentuk bola untuk menara sudut, gerbang, spire, tiang, dan keep. `main.py` meneruskannya ke `Flock` saat aplikasi mulai atau diulang.

Angin global sama untuk seluruh dunia, yaitu `(−S, 0, 1,5 + sin 1,3t)` m/s. Nilai S = 6 dalam keadaan normal dan 9 saat `W` menyala.

## Struktur Repo

```text
aether-castle-skyport/
├── main.py              # game loop bersama: satu dt, angin global, tombol, HUD, CSV (L), F1-F3
├── world_scene.py       # viewer lingkungan statis dan kamera orbit
├── assets/              # GLB lingkungan dan kapal, serta README aset
├── mod_a_skyship.py     # Modul A: kapal langit
├── mod_c_cloth.py       # Modul C: bendera kastil
├── mod_d_boids.py       # Modul D: kawanan wyvern
├── reference/dosen/     # kode praktikum dosen, tidak diubah
├── logs/                # hasil rekam CSV dari tombol L (tidak masuk git)
└── requirements.txt     # dependensi program
```

## Tim

| Anggota | GitHub | Bagian yang dikerjakan | PJ demo dan tanya jawab |
| :--- | :--- | :--- | :--- |
| Nando | [@Nand-o](https://github.com/Nand-o) | Modul C, world, Modul D, perbaikan `main.py` (landmark world ke kawanan, jadwal frame, teks HUD), serta finalisasi README, laporan, slide, dan video | Modul C dan D |
| Faris | [@farismlna](https://github.com/farismlna) | Modul A, `main.py` (game loop, F1–F3, HUD, CSV), README dan tabel atribusi | Modul A |
| Abdul | [@abdlhkm404](https://github.com/abdlhkm404) | Anggota kelompok. Modul D dialihkan ke Nando. | — |

## Atribusi Kode

Salinan kode praktikum A, C, dan D ada di [`reference/dosen/`](reference/dosen/), termasuk `boids_p18.py` dari Med Irzal (Pertemuan 18) yang isinya sama dengan commit awal Modul D, `41c72a0`. Label pada kode menunjukkan sumber per bagian.

| Label | Arti |
| :--- | :--- |
| `[DOSEN]` | Dari kode praktikum dosen, tidak diubah atau hanya diubah sedikit |
| `[KAMI]` | Ditulis kelompok |
| `[AI]` | Bagian yang dibuat atau direvisi dengan bantuan asisten AI |

"Adaptasi" berarti anggota menulis ulang atau mengetik ulang kode setelah memahaminya, bukan menulisnya dari nol.

| Bagian | Sumber | Pengembangan |
| :--- | :--- | :--- |
| `mod_a_skyship.py`: `MCR`, `catmull_rom`, `ease_sinus`, `ease_parabola` | `catmull_rom_p7.py` `[DOSEN]` | Tidak diubah. Rumus satu segmen berlaku juga untuk titik 3D. |
| `mod_a_skyship.py`: `bangun_tabel`, `t_dari_s`, `v3` | `catmull_rom_p7.py` `[DOSEN]` | Faris: `t` berjalan 0…n untuk jalur tertutup, dan `V()` dijadikan `rl.Vector3`. |
| `mod_a_skyship.py`: `WAYPOINTS`, `_segmen`, `titik_jalur`, `tangen_jalur`, `balik_ease` | Prototipe AI (Claude) `[AI]` | Faris (adaptasi): rute 11 titik dari brief, jalur tertutup 3D, arah hadap dari turunan kurva, dan kebalikan ease lewat tabel. |
| `mod_a_skyship.py`: kelas `Skyship` | Pola game loop P7 + prototipe AI (Claude) `[DOSEN]` + `[AI]` | Faris (adaptasi): ease ke dermaga, D→A dengan low-pass 1 s, ganti `T`/`E` tanpa loncatan, `[` `]`, metrik, ekspor, dan render kapal. |
| `mod_a_skyship.py`: `muat_model_kapal`, `matriks_kapal`, jalur GLB di `render_3d` | Bantuan AI `[AI]` | Faris (adaptasi): GLB kapal hanya mengganti tampilan, matriks model dari sumbu kapal Modul A, dan kapal bentuk dasar sebagai cadangan. |
| `mod_a_skyship.py`: `main()` harness | `main()` `catmull_rom_p7.py` `[DOSEN]` → `[AI]` | Faris (adaptasi): harness 3D dengan satu `dt`, kamera orbit, HUD, bantuan `H`, dan kawanan tiruan `N`. |
| `main.py`: `angin_global` | `wind_at()` `cloth_p16.py` `[DOSEN]` → `[AI]` | Faris: denyut sin(1,3 t) dipertahankan, arah diputar ke −X, dan `W` mengganti 6 ↔ 9 m/s. |
| `main.py`: `langkah`, `potong_dt`, `impor_opsional`, `cek_tanpa_jendela` | Pola loop dosen + prototipe AI (Claude) `[DOSEN]` + `[AI]` | Faris (adaptasi): urutan A → D → C, F1–F3, `dt` dipotong ke 1/30 s, serta Modul D dan world yang opsional. |
| `main.py`: `KameraCadangan`, HUD, bantuan, `PencatatCSV` | Kamera orbit dosen + prototipe AI (Claude) `[DOSEN]` + `[AI]` | Faris (adaptasi): panel HUD per modul, layar `H`, dan CSV 9 kolom (brief §7.5) dengan kolom Modul D kosong sebelum modul itu ada. |
| `main.py`: `buat_modul`, pemakaiannya di `cek_tanpa_jendela` dan `main`, `FPS_TARGET` serta jadwal frame | Codex `[AI]` | PJ Nando. Landmark disalurkan saat mulai, reset dan cek tanpa jendela. Timer Python menjadwalkan frame pada target 60 FPS. |
| `main.py`: teks mode pegas dan baris tambahan A serta C di `isi_hud`, `tambahan_hud_d`, jam simulasi di `teks_status` | Claude `[AI]` | Diterapkan Nando. Teks mode pegas diperbaiki, jarak ke kapal tetap terbaca saat F2 mati, serta parameter t, jarak s, panjang rute, jumlah partikel dan constraint, status aturan 1–3, dan jam simulasi tampil di layar. |
| `mod_d_boids.py`: kunci `aturan` di `get_metrics` | Claude `[AI]` | Diterapkan Nando atas saran review Faris: status tombol 1–3 dilaporkan oleh `Flock` sendiri. |
| `mod_c_cloth.py` | `cloth_p16.py`, bantuan AI pada blok berlabel | Bendera 14 × 20, angin kapal, substep dan iterasi Verlet, serta render dua sisi. |
| `mod_c_cloth.py`: `wind_ship` | Rumus dari prototipe tim, `angin_kapal` `[KAMI]`; kode diketik dengan bantuan AI (Claude) `[AI]` | Nando: interaksi A→C, angin tambahan per segitiga di sekitar bendera. |
| `mod_d_boids.py`: `limit`, `steer_to`, `neighbors`, `rules_numpy`, `polarization`, `nearest_dist` | Med Irzal, `boids_p18.py` `[DOSEN]` | Fungsi asli dipakai pada array (N, 3). |
| `mod_d_boids.py`: parameter, `wall_force`, `flee`, `step`, `spawn`, `Flock` | `boids_p18.py` `[DOSEN]` dan adaptasi oleh Codex `[AI]` | PJ Nando. Batas ruang terbang 3D, Euler semi-implisit dengan batas laju, penghindaran proxy dan kapal, hitungan kerucut F3, ekspor state dan metrik. |
| `mod_d_boids.py`: `v3`, `titik_wyvern`, `draw_boid`, kamera, fixture, `kapal_tiruan`, HUD, bantuan, `main` | Pola harness P18, orbit dari P16, dan implementasi Codex `[AI]` | PJ Nando. Uji mandiri dengan proxy menara dan kapal tiruan. NumPy menghitung orientasi dan titik segitiga untuk kawanan sekaligus. |
| `world_scene.py` | Brief tim, contoh kamera dari `cloth_p16.py`, dan bantuan AI pada blok berlabel | Nando memilih C14 dan menetapkan GLB untuk lingkungan statis. Kode world menyediakan landmark, orbit, jalur GLB, dan pembanding W3. |
| `world_scene.py`: `MENARA`, `SPIRE_PROXY`, konstanta proxy keep dan tiang | Landmark C14 dan revisi oleh Codex `[AI]` | PJ Nando. Proxy keep dibagi menurut tapaknya, dengan beberapa tingkat proxy untuk spire dan tiang. |
| `assets/skyport_world.glb` | Ekspor Blender C14 dengan bantuan AI berdasarkan brief dan referensi visual tim | Geometri dan tekstur lingkungan statis. |
| `assets/hero_skyship.glb` | Ekspor Blender C15 dengan bantuan AI berdasarkan brief dan referensi visual tim | Geometri dan tekstur kapal. Pivot di pusat kapal, haluan ke −Z, bentang sayap 7 m. |

## Rujukan

- Parent, R. (2012). *Computer Animation: Algorithms and Techniques* (3rd ed.). Morgan Kaufmann.
- Reynolds, C. W. (1987). Flocks, herds and schools: A distributed behavioral model. *SIGGRAPH '87*.
- Provot, X. (1995). Deformation constraints in a mass-spring model to describe rigid cloth behavior. *Graphics Interface '95*.
- Jakobsen, T. (2001). Advanced character physics. *GDC*.
- Kode praktikum Animasi Komputer (Med Irzal) di repo meliputi `catmull_rom_p7.py`, `spring_mass_p15.py`, `cloth_p16.py`, `particles_p17.py`, dan `boids_p18.py`. Modul D mengadaptasi `boids_p18.py` dari Pertemuan 18.

## Kontribusi

Aturan cabang, pesan commit, dan pull request ada di [CONTRIBUTING.md](CONTRIBUTING.md).
