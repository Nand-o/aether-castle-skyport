# Aether Castle Skyport

![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![raylib](https://img.shields.io/badge/raylib%20%28pyray%29-6.0.1-black)
![NumPy](https://img.shields.io/badge/NumPy-2.3.5-013243?logo=numpy&logoColor=white)
![Status](https://img.shields.io/badge/status-in%20progress-orange)

Diorama interaktif 3D sebuah pulau melayang dengan kastil, dermaga kapal langit, bendera raksasa, dan kawanan wyvern. Proyek akhir mata kuliah **Animasi Komputer** (Semester 5, dosen Med Irzal). Dikembangkan dengan **Python, raylib (`pyray`), dan NumPy**. Algoritma animasi dan simulasi diimplementasikan di Python tanpa mesin fisika eksternal.

## Daftar Isi

- [Tentang Proyek](#tentang-proyek)
- [Fitur](#fitur)
- [Status Pengerjaan](#status-pengerjaan)
- [World Statis dan Cakupan GLB](#world-statis-dan-cakupan-glb)
- [Tech Stack](#tech-stack)
- [Menjalankan Secara Lokal](#menjalankan-secara-lokal)
- [Kontrol](#kontrol)
- [Interaksi Antarmodul](#interaksi-antarmodul)
- [Struktur Repo](#struktur-repo)
- [Tim](#tim)
- [Atribusi Kode](#atribusi-kode)
- [Rujukan](#rujukan)
- [Kontribusi](#kontribusi)

## Tentang Proyek

Diorama ini dirancang untuk menghubungkan tiga modul simulasi dalam satu adegan.

- **Kapal langit** berputar mengelilingi pulau di jalur Catmull-Rom tertutup dengan kecepatan konstan, lalu melambat saat mendekati titik tambat.
- **Bendera raksasa** di menara utara berkibar karena angin, dan berkibar lebih kencang saat kapal lewat.
- **Kawanan wyvern** terbang di atas kastil, menghindari menara, dan berpencar saat kapal menembus mereka. Kapal pun melambat kalau banyak wyvern di depannya.

`main.py` menjalankan semua modul dengan satu `dt` dari game loop. Target aplikasi gabungan adalah **60 FPS pada 1280 × 720**, yang masih perlu diukur pada laptop demo.

## Fitur

| Modul | Materi | Isi |
| :--- | :--- | :--- |
| **A — Kapal langit** | P5–P7: kurva & gerak terkendali | Catmull-Rom tertutup 3D, tabel arc-length (kecepatan konstan), ease-in/out ke dermaga, arah hadap dari tangen kurva |
| **C — Bendera kastil** | P15–P16: pegas & kain | Pegas-massa dan Verlet + constraint jarak (12 grup), angin per segitiga, render dua sisi dengan satu panggilan gambar per segitiga, 4 substep × 2 iterasi |
| **D — Kawanan wyvern** | P17–P18: boids | Direncanakan memakai cohesion, separation, dan alignment dalam 3D, serta penghindaran menara dan kapal |

Setiap modul dirancang memiliki kontrol dan metrik di layar, seperti regangan kain, simpangan kecepatan kapal, atau polarisasi kawanan. HUD gabungan akan menampilkan FPS.

## Status Pengerjaan

- [x] Repo, `.gitignore`, `requirements.txt`, dan kode praktikum A serta C di `reference/dosen/`
- [x] Modul A mempunyai inti gerak kapal, rute tertutup 3D, arc-length, ease, keluaran keadaan kapal, dan respons terhadap masukan jumlah boid di depan.
- [x] Modul C mempunyai harness mandiri dengan kapal tiruan, kontrol, dan HUD. `F1` menyalakan atau mematikan pengaruh kapal tiruan pada kain.
- [x] Viewer `world_scene.py` memuat lingkungan statis C14, dengan kamera orbit dan mode pembanding primitif W3.
- [x] Harness mandiri Modul A dengan visualisasi, kontrol, HUD, dan kawanan tiruan `N` untuk menguji D→A.
- [x] `main.py` untuk satu game loop dengan satu `dt`, angin global, HUD gabungan, bantuan `H`, rekam CSV `L`, dan sakelar `F1`–`F3`. A→C sudah tersambung, sedangkan A↔D menunggu Modul D.
- [ ] Modul D dan harness mandiri kawanan wyvern 3D, lalu uji kontrak D di `main.py`.
- [ ] Pengujian clearance dan pengukuran aplikasi gabungan di laptop demo, lalu laporan, video, dan slide.
- [ ] Bendera kecil di dermaga sebagai tambahan Tier 2.

## World Statis dan Cakupan GLB

Viewer saat ini menampilkan lingkungan C14 yang disiapkan di Blender dan diekspor sebagai [GLB statis](assets/skyport_world.glb). Jalur ini memberi detail pada tebing, courtyard, rampart, dan struktur dermaga. GLB dipakai untuk menggambar lingkungan. Gerak serta interaksi kapal, bendera, dan kawanan tetap menjadi tanggung jawab modul Python.

Brief v3.1 §4.2 menetapkan primitif Raylib sebagai baseline. Penggunaan GLB untuk versi pengumpulan **masih menunggu konfirmasi langsung dari dosen**. Mode `--primitives` menyediakan world W3 sebagai pembanding dan dasar cadangan jika primitif diwajibkan. Lihat [README aset](assets/README.md) untuk cara menjalankan kedua mode.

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
python main.py                        # program lengkap: world, kapal, bendera, dan kawanan bila sudah ada
```

`main.py` tetap jalan walaupun `mod_d_boids.py` atau `world_scene.py` belum ada. Panel Modul D di HUD akan menulis "belum ada", dan lantai diganti grid. Tekan `L` untuk mulai atau berhenti merekam metrik ke `logs/run_<tanggal>_<jam>.csv`, sekitar 10 baris per detik.

Untuk memeriksa sambungan antarmodul tanpa membuka jendela, jalankan cek 30 detik. Cek ini mencetak kecepatan kapal, regangan bendera, dan angin kapal di bendera setiap 10 detik.

```bash
python main.py --cek                  # semua interaksi menyala
python main.py --cek F1 W             # F1 (A→C) dimatikan dan angin kencang; angin kapal di bendera harus 0
```

Setiap modul dan viewer world juga bisa dijalankan secara mandiri.

```bash
python mod_a_skyship.py               # kapal langit; tahan N untuk kawanan tiruan (uji D→A)
python mod_c_cloth.py                 # bendera kastil + kapal tiruan
python world_scene.py                 # world statis C14
python world_scene.py --primitives    # pembanding W3
```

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
| `F2` | A → D | Posisi kapal | Kapal menjadi pemangsa; kawanan berpencar lalu berkumpul lagi |
| `F3` | D → A | Jumlah wyvern di depan kapal | Kapal melambat sampai 50 % |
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

**Modul D** (`mod_d_boids.py`, kelas `Flock()`, disepakati dan belum ada di repo)
- `update(dt, kapal=None)`, `hitung_di_depan(kapal) -> int`, `handle_input()` (tombol `1` `2` `3`), `render_3d()`
- `get_metrics()` → `polarization`, `nn_dist` (m), `n_boids`, `min_ship_dist` (m), `step_ms`

**World** (`world_scene.py`, bukan modul simulasi)
- `muat_model_dunia()`, `gambar_langit(model)`, `gambar_dunia(model)`
- `Kamera()` dengan atribut `cam` dan metode `update(dt)`
- `get_landmarks()["tiang_bendera"]` sebagai posisi tiang untuk `Banner`

Angin global sama untuk seluruh dunia, yaitu `(−S, 0, 1,5 + sin 1,3t)` m/s. Nilai S = 6 dalam keadaan normal dan 9 saat `W` menyala.

## Struktur Repo

```text
aether-castle-skyport/
├── main.py              # game loop bersama: satu dt, angin global, tombol, HUD, CSV (L), F1-F3
├── world_scene.py       # viewer lingkungan statis dan kamera orbit
├── assets/              # GLB lingkungan dan README aset
├── mod_a_skyship.py     # Modul A: kapal langit
├── mod_c_cloth.py       # Modul C: bendera kastil
├── mod_d_boids.py       # Modul D: kawanan wyvern (menyusul)
├── reference/dosen/     # kode praktikum dosen, tidak diubah
├── logs/                # hasil rekam CSV dari tombol L (tidak masuk git)
└── requirements.txt     # dependensi program
```

## Tim

| Anggota | GitHub | Bagian yang dikerjakan | PJ demo dan tanya jawab |
| :--- | :--- | :--- | :--- |
| Nando | [@Nand-o](https://github.com/Nand-o) | Modul C, `world_scene.py`, dan pennant sebagai Tier 2 | Modul C |
| Faris | [@farismlna](https://github.com/farismlna) | Implementasi A dan `main.py`, serta README | Modul A |
| Abdul | [@abdlhkm404](https://github.com/abdlhkm404) | Implementasi modul D | Modul D |

## Atribusi Kode

Kode praktikum yang sudah diadopsi disimpan utuh di [`reference/dosen/`](reference/dosen/). Riwayat Modul A dan C mencatat versi awal kode dosen dan perubahan setelahnya. Label pada kode menunjukkan sumber per bagian.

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
| `mod_a_skyship.py`: `main()` harness | `main()` `catmull_rom_p7.py` `[DOSEN]` → `[AI]` | Faris (adaptasi): harness 3D dengan satu `dt`, kamera orbit, HUD, bantuan `H`, dan kawanan tiruan `N`. |
| `main.py`: `angin_global` | `wind_at()` `cloth_p16.py` `[DOSEN]` → `[AI]` | Faris: denyut sin(1,3 t) dipertahankan, arah diputar ke −X, dan `W` mengganti 6 ↔ 9 m/s. |
| `main.py`: `langkah`, `potong_dt`, `impor_opsional`, `cek_tanpa_jendela` | Pola loop dosen + prototipe AI (Claude) `[DOSEN]` + `[AI]` | Faris (adaptasi): urutan A → D → C, F1–F3, `dt` dipotong ke 1/30 s, serta Modul D dan world yang opsional. |
| `main.py`: `KameraCadangan`, HUD, bantuan, `PencatatCSV` | Kamera orbit dosen + prototipe AI (Claude) `[DOSEN]` + `[AI]` | Faris (adaptasi): panel HUD per modul, layar `H`, dan CSV 9 kolom (brief §7.5) dengan kolom Modul D kosong sebelum modul itu ada. |
| `mod_c_cloth.py` | `cloth_p16.py`, bantuan AI pada blok berlabel | Bendera 14 × 20, angin kapal, substep dan iterasi Verlet, serta render dua sisi. |
| `world_scene.py` | Brief tim, contoh kamera dari `cloth_p16.py`, dan bantuan AI pada blok berlabel | Nando memilih C14 dan menetapkan GLB untuk lingkungan statis. Kode world menyediakan landmark, orbit, jalur GLB, dan pembanding W3. |
| `assets/skyport_world.glb` | Ekspor Blender C14 dengan bantuan AI berdasarkan brief dan referensi visual tim | Geometri dan tekstur lingkungan statis. |

## Rujukan

- Parent, R. (2012). *Computer Animation: Algorithms and Techniques* (3rd ed.). Morgan Kaufmann.
- Reynolds, C. W. (1987). Flocks, herds and schools: A distributed behavioral model. *SIGGRAPH '87*.
- Provot, X. (1995). Deformation constraints in a mass-spring model to describe rigid cloth behavior. *Graphics Interface '95*.
- Jakobsen, T. (2001). Advanced character physics. *GDC*.
- Kode praktikum Animasi Komputer (Med Irzal) di repo meliputi `catmull_rom_p7.py`, `spring_mass_p15.py`, `cloth_p16.py`, dan `particles_p17.py`. Rujukan `boids_p18.py` direncanakan untuk Modul D.

## Kontribusi

Aturan cabang, pesan commit, dan pull request ada di [CONTRIBUTING.md](CONTRIBUTING.md).
