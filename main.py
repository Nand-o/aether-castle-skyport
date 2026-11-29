"""
Aether Castle Skyport - program utama. PJ: Faris.
Menyatukan Modul A (kapal langit), Modul C (bendera), dan Modul D (kawanan burung) dengan satu dt.
Modul tidak saling import; hanya file ini yang meng-import modul dan meneruskan data di antara mereka.
Sebagian kode dibantu asisten AI (label [AI]); rinciannya ada di tabel atribusi README.

Jalankan:  python main.py          (cek tanpa jendela, semua interaksi menyala)
           python main.py F1 F3    (sama, tapi interaksi F1 dan F3 dimatikan)
           python main.py W        (sama, dengan angin kencang)
"""
import importlib
import math
import sys

import numpy as np

from mod_a_skyship import Skyship
from mod_c_cloth import Banner


# ---------- Modul opsional ----------
# [AI] Modul D (mod_d_boids.py) dan world_scene.py boleh belum ada: program tetap jalan tanpa keduanya.
#      Hanya "file belum ada" yang diabaikan; error di DALAM modul itu tetap muncul supaya bug tidak tersembunyi.
def impor_opsional(nama):
    """Modul bernama `nama`, atau None bila file-nya tidak ada."""
    try:
        return importlib.import_module(nama)
    except ModuleNotFoundError as e:
        if e.name != nama:                   # yang hilang adalah import lain di dalam modul itu
            raise
        return None


mod_d = impor_opsional("mod_d_boids")
Flock = mod_d.Flock if mod_d is not None else None
world_scene = impor_opsional("world_scene")


# ---------- Angin global ----------
# [DOSEN] -> [AI] wind_at() dari cloth_p16.py: denyut sin(1,3 t) dipertahankan, arahnya diputar ke barat (-X)
#      supaya bendera berkibar ke barat dari tiang (brief §4.3). Tombol W mengganti 6 <-> 9 m/s.
ANGIN_NORMAL = 6.0         # m/s
ANGIN_KENCANG = 9.0        # m/s, saat W menyala


def angin_global(t, kencang):
    """Vektor angin (3,) dalam m/s pada waktu t; sama untuk seluruh dunia."""
    s = ANGIN_KENCANG if kencang else ANGIN_NORMAL
    return np.array([-s, 0.0, 1.5 + math.sin(1.3 * t)])


# ---------- Satu dt untuk semua modul ----------
# Satu frame yang lambat (jendela diseret, layar dikunci) bisa memberi dt 0,5 s. Terukur: satu langkah sebesar itu
# membuat bendera meregang 99 %, dengan batas ini hanya 4,9 %. Simulasi melambat sesaat, tapi tetap stabil (brief §6.2).
DT_MAKS = 1 / 30           # s


def potong_dt(dt_frame, paused=False):
    """dt yang dipakai semua modul pada frame ini: 0 saat jeda, paling besar DT_MAKS."""
    if paused:
        return 0.0
    return min(max(dt_frame, 0.0), DT_MAKS)


# ---------- Interaksi antarmodul ----------
# F1-F3 menyalakan atau mematikan satu interaksi (brief §6.2). Interaksi yang mati dikirim
# sebagai None (atau 0 boid untuk D->A), jadi modul sendiri tidak perlu tahu soal tombol F.
TOMBOL_F = {"F1": "A->C", "F2": "A->D", "F3": "D->A"}


def interaksi_awal():
    """Semua interaksi menyala saat program mulai (dan setelah R)."""
    return {nama: True for nama in TOMBOL_F.values()}


# ---------- Satu langkah simulasi ----------
# [AI] urutan update per frame (brief §6.2): D dibaca dulu untuk D->A, lalu A bergerak,
#      lalu D dan C membaca posisi kapal yang BARU. Semua modul mendapat dt yang sama.
def langkah(kapal, bendera, kawanan, inter, angin, dt):
    """Majukan semua modul satu frame. kawanan boleh None (Modul D belum ada).
    inter: {"A->C", "A->D", "D->A"} -> True/False, diubah oleh F1-F3."""
    if dt <= 0.0:
        return
    ekspor = kapal.get_export_state()
    n_boid = kawanan.hitung_di_depan(ekspor) if kawanan is not None and inter["D->A"] else 0
    kapal.update(dt, n_boid)
    ekspor = kapal.get_export_state()            # posisi setelah kapal bergerak
    if kawanan is not None:
        kawanan.update(dt, ekspor if inter["A->D"] else None)
    bendera.update(dt, angin, ekspor if inter["A->C"] else None)


# ---------- Cek tanpa jendela ----------
# [AI] menjalankan simulasi beberapa detik tanpa menggambar, lalu mencetak angka dari get_metrics().
#      Berguna untuk memeriksa bahwa semua modul tersambung sebelum jendelanya ada.
def cek_tanpa_jendela(mati=(), kencang=False, detik=30.0, dt=1 / 60):
    """30 detik: kapal melewati bendera sekitar detik 15-20 (A->C). Tiap baris = nilai terbesar dalam 10 detik terakhir.
    Di detik 5 ada satu frame tersendat 0,5 s; potong_dt() memotongnya, jadi kolom reset harus tetap 0.
    mati: tombol F yang dimatikan, misalnya ("F1",) -> angin kapal di bendera harus tetap 0.
    kencang: True = angin kencang (tombol W)."""
    kapal, bendera = Skyship(), Banner()
    kawanan = Flock() if Flock is not None else None
    print("Modul D:", "ada" if kawanan is not None else "belum ada (F2 dan F3 tidak berpengaruh)")
    print("world_scene:", "ada" if world_scene is not None else "belum ada")
    inter = interaksi_awal()
    for f in mati:
        inter[TOMBOL_F[f]] = False
    print("Interaksi:", ", ".join(f"{f} {nama} {'on' if inter[nama] else 'off'}" for f, nama in TOMBOL_F.items()))
    print("Angin:", "kencang" if kencang else "normal")
    print(f"{'t (s)':>6} {'kapal m/s':>10} {'regang maks':>12} {'angin kapal':>12} {'reset':>6}")
    t, v_maks, regang_maks, angin_maks = 0.0, 0.0, 0.0, 0.0
    for i in range(1, round(detik / dt) + 1):
        dt_frame = 0.5 if i == round(5.0 / dt) else dt     # frame tersendat, seperti jendela diseret
        dt_sim = potong_dt(dt_frame)
        t += dt_sim
        langkah(kapal, bendera, kawanan, inter, angin_global(t, kencang), dt_sim)
        a, c = kapal.get_metrics(), bendera.get_metrics()
        v_maks = max(v_maks, a["ship_speed"])
        regang_maks = max(regang_maks, c["stretch_max"])
        angin_maks = max(angin_maks, c["ship_wind_at_banner"])
        if i % round(10.0 / dt) == 0:            # satu baris tiap 10 detik simulasi
            print(f"{t:6.1f} {v_maks:10.2f} {100 * regang_maks:11.1f}% {angin_maks:12.2f} {c['resets']:6d}")
            v_maks = regang_maks = angin_maks = 0.0


if __name__ == "__main__":
    argumen = [a.upper() for a in sys.argv[1:]]
    cek_tanpa_jendela([a for a in argumen if a in TOMBOL_F], "W" in argumen)
