"""
Aether Castle Skyport - program utama. PJ: Faris.
Menyatukan Modul A (kapal langit), Modul C (bendera), dan Modul D (kawanan burung) dengan satu dt.
Modul tidak saling import; hanya file ini yang meng-import modul dan meneruskan data di antara mereka.
Sebagian kode dibantu asisten AI (label [AI]); rinciannya ada di tabel atribusi README.

Jalankan:  python main.py                program lengkap dalam jendela 1280 x 720
           python main.py --cek          cek 30 detik tanpa jendela, semua interaksi menyala
           python main.py --cek F1 W     sama, tapi F1 dimatikan dan angin kencang
"""
import csv
import importlib
import math
import os
import sys
import time

import numpy as np
import pyray as rl

from mod_a_skyship import Skyship, muat_model_kapal
from mod_c_cloth import Banner, DT as DT_PEGAS    # [AI] Claude (2026-12-07): langkah terbesar mode pegas, untuk HUD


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
    """Uji A->C selama 30 detik. Tiap baris = nilai terbesar dalam 10 detik terakhir.
    Di detik 5 ada satu frame tersendat 0,5 s; potong_dt() memotongnya, jadi kolom reset harus tetap 0.
    mati: tombol F yang dimatikan, misalnya ("F1",) -> angin kapal di bendera harus tetap 0.
    kencang: True = angin kencang (tombol W)."""
    # [AI] Codex (2026-12-05): jalur cek memakai landmark yang sama dengan aplikasi.
    kapal, bendera, kawanan = buat_modul()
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


# ---------- Rekam CSV (L) ----------
# [AI] pola rekam CSV dari prototipe AI, kolomnya mengikuti brief §7.5. Satu baris tiap 0,1 s waktu simulasi
#      (±10 baris per detik), jadi saat jeda tidak ada baris baru. File di logs/ (diabaikan git).
#      Kolom Modul D ditulis kosong selama mod_d_boids.py belum ada, jadi format file tidak berubah saat D masuk.
KOLOM_CSV = ["t", "fps", "ship_speed", "speed_scale", "stretch_mean", "stretch_max", "ship_wind_at_banner",
             "polarization", "nn_dist"]
JEDA_CSV = 0.1             # s


def angka_csv(x):
    """Angka ringkas untuk CSV: 6 digit bermakna (regangan berupa pecahan kecil, misalnya 0.00412)."""
    return f"{x:.6g}"


class PencatatCSV:
    def __init__(self, folder="logs"):
        self.folder = folder
        self.file = None
        self.penulis = None
        self.t_terakhir = None

    @property
    def aktif(self):
        return self.file is not None

    def mulai(self):
        """Buka logs/run_<waktu>.csv, tulis baris judul, kembalikan path-nya."""
        os.makedirs(self.folder, exist_ok=True)
        nama = time.strftime("run_%Y%m%d_%H%M%S")
        path, i = os.path.join(self.folder, nama + ".csv"), 2
        while os.path.exists(path):                    # L ditekan dua kali dalam satu detik: jangan menimpa
            path, i = os.path.join(self.folder, f"{nama}_{i}.csv"), i + 1
        self.file = open(path, "w", newline="")
        self.penulis = csv.writer(self.file)
        self.penulis.writerow(KOLOM_CSV)
        self.t_terakhir = None
        return path

    def berhenti(self):
        if self.file is not None:
            self.file.close()
            self.file = self.penulis = None

    def catat(self, t, fps, mA, mC, mD):
        """Satu baris bila sudah 0,1 s sejak baris terakhir. t mundur (tombol R) tetap dicatat."""
        if not self.aktif:
            return
        if self.t_terakhir is not None and 0.0 <= t - self.t_terakhir < JEDA_CSV - 1e-9:
            return
        self.t_terakhir = t
        nilai = {**mA, **mC, **(mD or {}), "t": t, "fps": fps}   # t terakhir: mA juga punya "t" (parameter kurva)
        self.penulis.writerow([angka_csv(nilai[k]) if k in nilai else "" for k in KOLOM_CSV])


# ---------- Jendela: kamera dan dunia ----------
LEBAR, TINGGI = 1280, 720
# [AI] Codex (2026-12-05): target FPS untuk jadwal frame di main().
FPS_TARGET = 60
LANGIT_CADANGAN = rl.Color(178, 214, 240, 255)     # sama dengan world_scene.LANGIT


# [DOSEN] -> [AI] kamera orbit dosen (cam_ang + panah kiri/kanan), hanya dipakai bila world_scene.py tidak ada.
#      Target, jarak, dan laju putar sama dengan world_scene.Kamera, jadi tampilannya tidak berubah.
class KameraCadangan:
    def __init__(self):
        self.sudut = 0.6
        self.cam = rl.Camera3D(rl.Vector3(0, 0, 0), rl.Vector3(0, 10, 0), rl.Vector3(0, 1, 0), 45.0,
                               rl.CAMERA_PERSPECTIVE)
        self.update(0.0)

    def update(self, dt):
        self.sudut += (rl.is_key_down(rl.KEY_RIGHT) - rl.is_key_down(rl.KEY_LEFT)) * 1.2 * dt
        self.cam.position = rl.Vector3(100 * math.sin(self.sudut), 45.0, 100 * math.cos(self.sudut))


def muat_dunia():
    """(kamera, model GLB atau None). Dipanggil sekali setelah init_window()."""
    if world_scene is None:
        return KameraCadangan(), None
    try:
        model = world_scene.muat_model_dunia()
    except (FileNotFoundError, RuntimeError) as e:     # GLB hilang/rusak: world_scene menggambar bentuk primitif
        print("GLB tidak dimuat, dunia digambar dengan bentuk primitif:", e)
        model = None
    return world_scene.Kamera(), model


def gambar_latar(model):
    """Langit; dipanggil sebelum begin_mode_3d()."""
    if world_scene is not None:
        world_scene.gambar_langit(model)
    else:
        rl.clear_background(LANGIT_CADANGAN)


def gambar_dunia(model):
    """Pulau dan kastel; dipanggil di dalam mode 3D. Tanpa world_scene: grid sebagai lantai."""
    if world_scene is not None:
        world_scene.gambar_dunia(model)
    else:
        rl.draw_grid(16, 5.0)                         # 80 x 80 m, sedikit lebih lebar dari pulau (r 32 m)


def gambar_modul(kapal, bendera, kawanan, model_kapal=None):
    """Semua modul di dalam mode 3D. Rute kapal digambar tipis supaya arc-length (penanda berjarak sama) terlihat.
    model_kapal: GLB kapal; None = kapal bentuk dasar."""
    kapal.render_rute()
    kapal.render_3d(model_kapal)
    if kawanan is not None:
        kawanan.render_3d()
    bendera.render_3d()


# [AI] Codex (2026-12-05): pasok landmark world yang sama saat mulai, reset, dan cek.
def buat_modul():
    """Buat state baru dengan tiang bendera dan proxy menara dari world bila tersedia."""
    if world_scene is None:
        bendera = Banner()
        menara = ()
    else:
        landmark = world_scene.get_landmarks()
        bendera = Banner(TIANG=landmark["tiang_bendera"])
        menara = landmark["menara"]
    kawanan = Flock(menara=menara) if Flock is not None else None
    return Skyship(), bendera, kawanan


# ---------- HUD ----------
# [AI] isi HUD dari get_metrics() tiap modul (brief §5, §7.5): satu panel per modul, status F1-F3 di bawah.
#      Teksnya dibuat terpisah dari kode gambar, supaya bisa dites tanpa jendela.
# [AI] Claude (2026-12-07): mode pegas menampilkan langkahnya sendiri (substep x iterasi hanya milik Verlet),
#      dan panel D menampilkan status aturan 1 2 3 dari Flock.get_metrics().
# [AI] Claude (2026-12-07): daftar HUD brief §5.1 dan §5.2 dilengkapi: parameter t, jarak s (0..1 per putaran),
#      panjang rute (A), serta jumlah partikel dan constraint aktif (C; B mematikan constraint lentur).
def isi_hud(mA, mC, mD, t_lap):
    """[(judul, [baris, ...]), ...] untuk tiga panel modul. mD = None bila Modul D belum ada."""
    if mC["mode"] == "verlet":
        metode = f"{mC['substeps']} substep x {mC['iters']} iterasi (+ -)"
    else:
        metode = f"langkah <= {1000 * DT_PEGAS:.2f} ms"
    panel = [("Modul A - kapal langit", [
        f"mode (T): {'arc-length' if mA['mode_arc'] else 't seragam'}   ease (E): {'on' if mA['ease'] else 'off'}",
        f"kecepatan {mA['ship_speed']:.2f} m/s   simpangan {mA['speed_sigma']:.1f} %",
        f"putaran ([ ]) {t_lap:.1f} s   boid di depan {mA['boids_ahead']}   skala {mA['speed_scale']:.2f}",
        f"parameter t {mA['t']:.2f}   jarak s {mA['s']:.3f}   rute {mA['path_length']:.1f} m",
        f"update {mA['step_ms']:.2f} ms"]),
        ("Modul C - bendera", [
        f"metode (M): {mC['mode']}   {metode}",
        f"{mC['partikel']} partikel   {mC['constraint']} constraint",
        f"regang rata-rata {100 * mC['stretch_mean']:.2f} %   maks {100 * mC['stretch_max']:.1f} %",
        f"angin kapal {mC['ship_wind_at_banner']:.2f} m/s   ujung {mC['tip_speed']:.2f} m/s",
        f"lentur (B): {'on' if mC['bending'] else 'off'}   reset {mC['resets']}   update {mC['step_ms']:.2f} ms"])]
    if mD is None:
        panel.append(("Modul D - kawanan", ["belum ada (F2 dan F3 tidak berpengaruh)"]))
    else:
        panel.append(("Modul D - kawanan", [
            f"boid {mD['n_boids']}   polarisasi {mD['polarization']:.2f}",
            f"jarak tetangga {mD['nn_dist']:.2f} m   ke kapal {mD['min_ship_dist']:.1f} m",
            "  ".join(f"{i} {nama} {'on' if aktif else 'off'}"
                      for i, (nama, aktif) in enumerate(zip(NAMA_ATURAN, mD["aturan"]), 1)),
            f"update {mD['step_ms']:.2f} ms"]))
    return panel


# [AI] Claude (2026-12-07): satu isian panel D yang disusun di main.py. Jarak diukur di sini supaya tetap ada
#      saat F2 mati (Flock hanya menerima posisi kapal ketika A->D menyala, jadi metriknya sendiri menjadi inf).
NAMA_ATURAN = ("kohesi", "separasi", "alignment")


def tambahan_hud_d(kawanan, kapal):
    """Jarak (m) pusat kapal ke wyvern terdekat. Menimpa metrik Flock yang bernilai inf saat F2 mati."""
    d = kawanan.get_export_state()["pos"] - kapal.get_export_state()["pos"]
    return {"min_ship_dist": float(np.min(np.linalg.norm(d, axis=1)))}


# [AI] Claude (2026-12-07): jam simulasi di baris bawah (0 setelah R, berhenti saat jeda).
def teks_status(inter, kencang, paused, rekam=False, t=0.0):
    """Baris bawah: waktu simulasi, F1-F3, angin, jeda, rekam CSV."""
    f = "   ".join(f"{k} {nama} {'on' if inter[nama] else 'off'}" for k, nama in TOMBOL_F.items())
    angin = f"kencang {ANGIN_KENCANG:.0f} m/s" if kencang else f"normal {ANGIN_NORMAL:.0f} m/s"
    return (f"t {t:.1f} s   |   {f}   |   angin (W) {angin}" + ("   |   JEDA (P)" if paused else "")
            + ("   |   REKAM CSV (L)" if rekam else ""))


def gambar_hud(panel, status):
    y = 10
    for judul, baris in panel:
        tinggi = 32 + 20 * len(baris)
        rl.draw_rectangle(10, y, 410, tinggi, rl.fade(rl.RAYWHITE, 0.85))
        rl.draw_text(judul, 20, y + 7, 18, rl.DARKGRAY)
        for i, teks in enumerate(baris):
            rl.draw_text(teks, 20, y + 30 + 20 * i, 16, rl.DARKGRAY)
        y += tinggi + 8
    rl.draw_rectangle(0, TINGGI - 32, LEBAR, 32, rl.fade(rl.RAYWHITE, 0.85))
    rl.draw_text(status, 20, TINGGI - 24, 16, rl.DARKGRAY)
    rl.draw_text("H = bantuan", LEBAR - 120, TINGGI - 24, 16, rl.GRAY)
    rl.draw_fps(LEBAR - 100, 16)


# ---------- Layar bantuan (H) ----------
# Peta tombol brief §7.4: (tombol, arti, pemilik). Tombol modul dibaca oleh handle_input() modul itu.
BANTUAN = [("H", "bantuan ini on/off", "global"), ("P", "jeda", "global"),
           ("R", "ulang semua modul", "global"), ("<-  ->", "putar kamera", "global"),
           ("W", "angin kencang on/off", "global"), ("L", "rekam CSV ke logs/ on/off", "global"),
           ("F1", "A->C: angin kapal menggerakkan bendera", "global"),
           ("F2", "A->D: kawanan menghindari kapal", "global"),
           ("F3", "D->A: boid di depan memperlambat kapal", "global"),
           ("T", "arc-length <-> t seragam", "Modul A"), ("E", "ease ke dermaga on/off", "Modul A"),
           ("[  ]", "putaran lebih lambat / cepat", "Modul A"),
           ("M", "Verlet <-> pegas", "Modul C"), ("B", "pegas lentur on/off", "Modul C"),
           ("+  -", "iterasi Verlet", "Modul C"),
           ("1  2  3", "kohesi / separasi / alignment on/off", "Modul D")]


def gambar_bantuan():
    """Kotak gelap di tengah layar, tiga kolom (huruf raylib tidak sama lebar, jadi kolom diberi x tetap)."""
    w, h = 640, 56 + 26 * len(BANTUAN)
    x, y = (LEBAR - w) // 2, (TINGGI - h) // 2
    rl.draw_rectangle(x, y, w, h, rl.fade(rl.BLACK, 0.8))
    rl.draw_text("Tombol", x + 24, y + 16, 20, rl.RAYWHITE)
    for i, (tombol, arti, pemilik) in enumerate(BANTUAN):
        yy = y + 46 + 26 * i
        rl.draw_text(tombol, x + 24, yy, 18, rl.GOLD)
        rl.draw_text(arti, x + 120, yy, 18, rl.RAYWHITE)
        rl.draw_text(pemilik, x + 530, yy, 18, rl.GRAY)


# ---------- Program utama ----------
KEY_F = {"F1": rl.KEY_F1, "F2": rl.KEY_F2, "F3": rl.KEY_F3}


def main():
    rl.init_window(LEBAR, TINGGI, "Aether Castle Skyport")
    # [AI] Codex (2026-12-05): pakai timer Python untuk mengatur interval frame.
    rl.set_target_fps(0)
    kamera, model = muat_dunia()
    model_kapal = muat_model_kapal()               # GLB kapal, dimuat sekali dan tetap dipakai setelah R
    kapal, bendera, kawanan = buat_modul()
    inter, kencang, paused, bantuan, t = interaksi_awal(), False, False, False, 0.0
    pencatat = PencatatCSV()
    # [AI] Codex (2026-12-05): satu jadwal untuk loop gambar, dalam detik.
    interval_frame = 1 / FPS_TARGET
    jadwal_frame = time.perf_counter()
    try:
        while not rl.window_should_close():
            # tombol global (brief §7.4). Tombol milik modul (T E [ ] / M B + - / 1 2 3) dibaca oleh
            # handle_input() modul itu sendiri, jadi main.py tidak memprosesnya dua kali.
            if rl.is_key_pressed(rl.KEY_H):
                bantuan = not bantuan
            if rl.is_key_pressed(rl.KEY_P):
                paused = not paused
            if rl.is_key_pressed(rl.KEY_W):
                kencang = not kencang
            if rl.is_key_pressed(rl.KEY_L):
                if pencatat.aktif:
                    pencatat.berhenti()
                else:
                    print("Rekam CSV:", pencatat.mulai())
            if rl.is_key_pressed(rl.KEY_R):                # ulang: modul baru, semua interaksi menyala lagi
                kapal, bendera, kawanan = buat_modul()
                inter, t = interaksi_awal(), 0.0
            for f, nama in TOMBOL_F.items():
                if rl.is_key_pressed(KEY_F[f]):
                    inter[nama] = not inter[nama]
            kapal.handle_input()
            bendera.handle_input()
            if kawanan is not None:
                kawanan.handle_input()

            dt_frame = rl.get_frame_time()
            kamera.update(dt_frame)                    # kamera tetap bisa diputar saat jeda
            dt = potong_dt(dt_frame, paused)           # SATU dt untuk semua modul
            t += dt
            langkah(kapal, bendera, kawanan, inter, angin_global(t, kencang), dt)

            rl.begin_drawing()
            gambar_latar(model)
            rl.begin_mode_3d(kamera.cam)
            gambar_dunia(model)
            gambar_modul(kapal, bendera, kawanan, model_kapal)
            rl.end_mode_3d()
            mA, mC = kapal.get_metrics(), bendera.get_metrics()
            mD = kawanan.get_metrics() if kawanan is not None else None
            if mD is not None:
                mD.update(tambahan_hud_d(kawanan, kapal))      # [AI] Claude (2026-12-07)
            pencatat.catat(t, rl.get_fps(), mA, mC, mD)
            gambar_hud(isi_hud(mA, mC, mD, kapal.t_lap), teks_status(inter, kencang, paused, pencatat.aktif, t))
            if bantuan:
                gambar_bantuan()
            rl.end_drawing()
            # [AI] Codex (2026-12-05): tunggu sisa anggaran frame. Jika terlambat,
            # mulai jadwal baru dari waktu aktual agar frame tidak mengejar utang.
            jadwal_frame += interval_frame
            selesai_frame = time.perf_counter()
            sisa_frame = jadwal_frame - selesai_frame
            if sisa_frame > 0.0:
                time.sleep(sisa_frame)
            else:
                jadwal_frame = selesai_frame
    finally:
        pencatat.berhenti()
        if model is not None:
            rl.unload_model(model)
        if model_kapal is not None:
            rl.unload_model(model_kapal)
        rl.close_window()


if __name__ == "__main__":
    argumen = [a.upper() for a in sys.argv[1:]]
    if "--CEK" in argumen:
        cek_tanpa_jendela([a for a in argumen if a in TOMBOL_F], "W" in argumen)
    else:
        main()
