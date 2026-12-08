# World statis Aether Castle Skyport

## Menjalankan world

Dari root repo, pasang dependensi dari `requirements.txt` lalu jalankan aplikasi atau viewer.

```powershell
python main.py                        # Aplikasi gabungan dengan C14
python world_scene.py                 # GLB statis C14
python world_scene.py --primitives    # World W3 untuk perbandingan
```

Jika pemuatan GLB gagal di `main.py`, aplikasi memakai world primitif W3. Gunakan panah kiri dan kanan untuk memutar kamera.

## Alasan memilih GLB

Primitif Raylib di W3 memudahkan tim menguji skala, posisi landmark, dan kamera. Untuk tampilan akhir, bentuk-bentuk dasar itu belum memberi detail yang cukup pada tebing, halaman, dinding kastil, dan struktur dermaga. GLB memungkinkan lingkungan tersebut dimodelkan di Blender dan dibawa ke Raylib sebagai satu berkas berisi geometri, material, dan tekstur. glTF dirancang untuk pengiriman dan pemuatan aset 3D di aplikasi runtime. [Spesifikasi glTF dari Khronos](https://www.khronos.org/gltf/)

Raylib memuat [`skyport_world.glb`](skyport_world.glb) sekali setelah jendela dibuka. `get_landmarks()` menyediakan titik tambat, pin kain, dan proxy rintangan untuk integrasi.

[`hero_skyship.glb`](hero_skyship.glb) adalah tampilan kapal Modul A (C15). `muat_model_kapal()` di `mod_a_skyship.py` memuatnya sekali setelah jendela dibuka, dan `Skyship.render_3d(model)` menaruhnya di posisi dan arah kapal setiap frame. Jika file ini hilang atau rusak, kapal digambar dengan bentuk dasar Raylib.

Contoh referensi visual untuk pemodelan 3D dapat dilihat di [Poly Haven Models](https://polyhaven.com/models) dan [Kenney 3D Assets](https://kenney.nl/assets/category:3D).
