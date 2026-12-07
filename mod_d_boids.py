# [AI] Codex, 2026-12-05: dokumentasi modul 3D. Review Nando: 2026-12-07.
"""Kawanan wyvern 3D, berdasarkan boids_p18.py (Med Irzal, Pertemuan 18).

P dan V berbentuk (N, 3), +Y ke atas. Integrator Euler semi-implisit P14:
hitung percepatan dari keadaan lama, perbarui dan batasi kecepatan, lalu
majukan posisi. main.py memberi satu dt dan snapshot kapal dari Modul A.

Jalankan python mod_d_boids.py untuk melihat harness. Tekan H untuk bantuan.
Teori kawanan: Reynolds (1987), Parent (2012) §11.1.1.
"""

# [DOSEN] boids_p18.py, impor modul yang sama.
import math
import time
import numpy as np
import pyray as rl


# [AI] Codex, 2026-12-05: parameter awal Skyport (brief §5.3 dan jalur Modul A).
N_BOIDS = 50                              # ekor, awal yang wajar 20–80
SEED_AWAL = 1                            # untuk mengulang kondisi awal saat R
LO = np.array([-50.0, 5.6, -40.0])        # m, sudut bawah ruang terbang
HI = np.array([48.0, 40.0, 49.0])        # m, sudut atas ruang terbang
SPAWN_LO = (-15.0, 26.0, -36.0)          # m, volume awal di sisi utara
SPAWN_HI = (15.0, 35.0, -24.0)
PARAMS = dict(
    radius=10.0,                         # m, jangkauan melihat tetangga; 4–15
    sep_radius=3.9,                      # m, sekitar 0,35/0,9 kali radius P18
    fov=math.radians(270),               # rad, bukaan total; 120–360 derajat
    min_speed=2.5, max_speed=6.0,        # m/s, jaga 0 < min_speed <= max_speed
    max_force=4.0,                       # m/s², batas tiap steer_to; 2–8
    w_coh=1.0, w_sep=2.5, w_ali=1.0,     # bobot aturan, masing-masing 0–4
    margin=7.0, wall=2.0,                # m dan bobot, zona belok dekat batas
    flee_radius=25.0, w_flee=4.0,        # m (16–28) dan bobot (2–5), hasil uji lintasan 3D
)
JARAK_DEPAN = 25.0                        # m, batas hitungan D -> A; 10–30
SUDUT_DEPAN = 40.0                        # derajat, setengah bukaan; 20–60
MARGIN_MENARA = 6.0                      # m, tambahan radius flee proxy; 3–12
TOMBOL_ATURAN = (rl.KEY_ONE, rl.KEY_TWO, rl.KEY_THREE)
NAMA_ATURAN = ("cohesion", "separation", "alignment")


# [DOSEN] boids_p18.py — limit, tidak diubah.
def limit(v, m):
    """Batasi panjang vektor (baris) ke m."""
    n = np.linalg.norm(v, axis=-1, keepdims=True)
    return np.where(n > m, v * (m / np.maximum(n, 1e-9)), v)


# [DOSEN] boids_p18.py — steer_to, tidak diubah.
def steer_to(desired, vel, p):
    """Reynolds: steering = kecepatan yang diinginkan - kecepatan sekarang."""
    n = np.linalg.norm(desired, axis=-1, keepdims=True)
    desired = desired / np.maximum(n, 1e-9) * p["max_speed"]
    return np.where(n > 1e-9, limit(desired - vel, p["max_force"]), 0.0)


# [AI] Codex, 2026-12-05: wall_force P18 memakai batas LO dan HI untuk tiga sumbu.
def wall_force(P, V, p):
    """Belokkan boid dari sisi kotak yang didekati."""
    inward = (P < LO + p["margin"]).astype(float) - (P > HI - p["margin"])
    near = np.any(inward != 0, axis=1, keepdims=True)
    heading = V / np.maximum(np.linalg.norm(V, axis=1, keepdims=True), 1e-9)
    desired = np.where(near, heading + 2.0 * inward, 0.0)
    return p["wall"] * steer_to(desired, V, p)


# [DOSEN] boids_p18.py — neighbors, tidak diubah.
def neighbors(P, V, p):
    D = P[None, :, :] - P[:, None, :]              # D[i, j] = posisi j - posisi i
    dist = np.linalg.norm(D, axis=-1)
    heading = V / np.maximum(np.linalg.norm(V, axis=1, keepdims=True), 1e-9)
    cos_ang = np.einsum("ijk,ik->ij", D, heading) / np.maximum(dist, 1e-9)
    see = (dist > 0) & (dist < p["radius"]) & (cos_ang > math.cos(p["fov"] / 2))
    return D, dist, see


# [DOSEN] boids_p18.py — rules_numpy, tidak diubah.
def rules_numpy(P, V, p, on=(True, True, True)):
    D, dist, see = neighbors(P, V, p)
    cnt = see.sum(1, keepdims=True)
    has = cnt > 0
    acc = np.zeros_like(P)
    if on[0]:   # cohesion: menuju pusat massa tetangga
        center = (see @ P) / np.maximum(cnt, 1)
        acc += p["w_coh"] * np.where(has, steer_to(center - P, V, p), 0.0)
    if on[1]:   # separation: menjauh, makin dekat makin kuat (1/d)
        close = see & (dist < p["sep_radius"])
        push = -(D / np.maximum(dist, 1e-9)[..., None] ** 2 * close[..., None]).sum(1)
        acc += p["w_sep"] * steer_to(push, V, p)
    if on[2]:   # alignment: samakan arah dengan rata-rata kecepatan tetangga
        avg_v = (see @ V) / np.maximum(cnt, 1)
        acc += p["w_ali"] * np.where(has, steer_to(avg_v, V, p), 0.0)
    return acc


# [AI] Codex, 2026-12-05: blok predator dari step P18 dijadikan fungsi flee.
def flee(P, V, p, pusat, jari):
    """P18: arah menjauh dari pusat, aktif untuk jarak di bawah jari."""
    away = P - pusat
    d = np.linalg.norm(away, axis=1, keepdims=True)
    return p["w_flee"] * np.where(d < jari, steer_to(away, V, p), 0.0)


# [AI] Codex, 2026-12-05: step P18 di 3D dengan proxy menara dan predator bergerak.
def step(P, V, dt, p, on, predator=None, menara=()):
    acc = rules_numpy(P, V, p, on) + wall_force(P, V, p)
    for pusat, jari in menara:
        acc += flee(P, V, p, pusat, jari + MARGIN_MENARA)
    if predator is not None:
        acc += flee(P, V, p, predator, p["flee_radius"])

    # P14/P18: semi-implisit. Batasi laju baru sebelum memakainya untuk posisi.
    V += acc * dt
    sp = np.linalg.norm(V, axis=1, keepdims=True)
    mati = sp[:, 0] <= 1e-9
    V[mati] = (p["min_speed"], 0.0, 0.0)  # V nol belum punya arah. Pakai +X.
    sp[mati] = p["min_speed"]
    V[:] = V / np.maximum(sp, 1e-9) * np.clip(sp, p["min_speed"], p["max_speed"])
    P += V * dt
    np.clip(P, LO, HI, out=P)


# [AI] Codex, 2026-12-05: inisialisasi P18 pada volume 3D di sisi utara.
def spawn(n, rng):
    P = rng.uniform(SPAWN_LO, SPAWN_HI, size=(n, 3))
    arah = rng.normal(size=(n, 3))
    # Normalisasi vektor Gaussian memberi arah acak tanpa memilih sumbu utama.
    arah /= np.maximum(np.linalg.norm(arah, axis=1, keepdims=True), 1e-9)
    V = arah * (PARAMS["min_speed"] + PARAMS["max_speed"]) / 2
    return P, V


# [DOSEN] boids_p18.py — polarization, tidak diubah.
def polarization(V):
    """1 = semua searah, ~0 = arah acak."""
    u = V / np.linalg.norm(V, axis=1, keepdims=True)
    return float(np.linalg.norm(u.mean(0)))


# [DOSEN] boids_p18.py — nearest_dist, tidak diubah.
def nearest_dist(P):
    d = np.linalg.norm(P[None] - P[:, None], axis=-1)
    np.fill_diagonal(d, np.inf)
    return float(d.min(1).mean())


# [AI] Codex, 2026-12-05: ukuran wyvern segitiga dan kamera harness.
PANJANG_BADAN = 1.8                       # m, panjang tampak; 1–3
RENTANG_SAYAP = 2.6                       # m, ujung ke ujung; 2–4
WARNA_BADAN = (88, 39, 41, 255)
WARNA_SAYAP = (177, 79, 52, 255)
WARNA_SAYAP_GELAP = (134, 54, 47, 255)
LEBAR, TINGGI = 1280, 720
KAMERA_TARGET = (0.0, 17.0, -4.0)
KAMERA_R = 96.0                          # m, radius orbit; 70–120
KAMERA_H = 32.0                          # m, tinggi di atas target; 20–45
KAMERA_PUTAR = 1.2                        # rad/s, laju panah kiri/kanan


# [AI] Codex, 2026-12-05: konversi koordinat untuk gambar saja.
def v3(p):
    return rl.Vector3(float(p[0]), float(p[1]), float(p[2]))


# [AI] Codex, 2026-12-05: hitung titik ketiga segitiga untuk seluruh kawanan sekaligus.
def titik_wyvern(P, V):
    laju = np.linalg.norm(V, axis=1, keepdims=True)
    maju = V / np.maximum(laju, 1e-9)
    maju[laju[:, 0] <= 1e-9] = (1.0, 0.0, 0.0)
    # Pilih acuan Z untuk heading hampir vertikal agar cross tetap punya panjang.
    vertikal = np.abs(maju[:, 1]) > 0.98
    acuan = np.zeros_like(maju)
    acuan[:, 1] = ~vertikal
    acuan[:, 2] = vertikal
    kanan = np.cross(maju, acuan)
    kanan /= np.linalg.norm(kanan, axis=1, keepdims=True)
    atas = np.cross(kanan, maju)
    kepala = P + maju * (PANJANG_BADAN / 2)
    pangkal = P - maju * (PANJANG_BADAN / 2)
    kiri = P - kanan * 0.25 - maju * 0.27
    kanan_badan = P + kanan * 0.25 - maju * 0.27
    tepi = P - maju * 0.42 + atas * 0.16
    sayap_kiri = tepi - kanan * (RENTANG_SAYAP / 2)
    sayap_kanan = tepi + kanan * (RENTANG_SAYAP / 2)
    return kepala, kiri, kanan_badan, pangkal, sayap_kiri, sayap_kanan


# [AI] Codex, 2026-12-05: orientasi dari kecepatan dan tiga segitiga per wyvern.
def draw_boid(titik, warna):
    kepala, kiri, kanan_badan, pangkal, sayap_kiri, sayap_kanan = map(v3, titik)
    rl.draw_triangle_3d(kepala, kiri, kanan_badan, warna[0])
    rl.draw_triangle_3d(kepala, sayap_kiri, pangkal, warna[1])
    rl.draw_triangle_3d(kepala, pangkal, sayap_kanan, warna[2])


# [AI] Codex, 2026-12-05: pola orbit kamera P16 untuk harness D.
def posisi_kamera(sudut):
    x, y, z = KAMERA_TARGET
    return v3((x + KAMERA_R * math.sin(sudut), y + KAMERA_H,
               z + KAMERA_R * math.cos(sudut)))


# [AI] Codex, 2026-12-05: Flock mengemas state P18 dan kontrak brief §5.3/§6.2.
class Flock:
    # [AI] Codex, 2026-12-05: state per instance, seed, dan salinan proxy dari pemanggil.
    def __init__(self, n=N_BOIDS, seed=SEED_AWAL, menara=()):
        if n < 1:
            raise ValueError("Jumlah boid harus minimal satu.")
        self.rng = np.random.default_rng(seed)
        self.P, self.V = spawn(n, self.rng)
        self.p = PARAMS.copy()
        self.menara = tuple((np.array(pusat, dtype=float), float(jari)) for pusat, jari in menara)
        self.on = [True, True, True]
        self.step_ms = 0.0
        self.min_ship_dist = math.inf
        self.resets = 0

    # [AI] Codex, 2026-12-05: tiga sakelar P18, dibaca dari harness atau main.py.
    def handle_input(self):
        for i, key in enumerate(TOMBOL_ATURAN):
            if rl.is_key_pressed(key):
                self.on[i] = not self.on[i]

    # [AI] Codex, 2026-12-05: shared dt, input F2, reset numerik dan timer.
    def update(self, dt, kapal=None):
        if dt <= 0.0:
            return
        t0 = time.perf_counter()
        predator = kapal["pos"] if kapal is not None else None
        step(self.P, self.V, dt, self.p, self.on, predator, self.menara)
        if not (np.all(np.isfinite(self.P)) and np.all(np.isfinite(self.V))):
            self.P, self.V = spawn(len(self.P), self.rng)
            self.resets += 1
        self.min_ship_dist = math.inf
        if predator is not None:
            self.min_ship_dist = float(np.min(np.linalg.norm(self.P - predator, axis=1)))
        self.step_ms = (time.perf_counter() - t0) * 1000.0

    # [AI] Codex, 2026-12-05: hitungan kerucut F3 dari brief §5.3.
    def hitung_di_depan(self, kapal, jarak=JARAK_DEPAN, sudut=SUDUT_DEPAN):
        d = self.P - kapal["pos"]
        dist = np.linalg.norm(d, axis=1)
        # Dot pada forward satuan dibagi jarak menghasilkan cosinus sudut.
        cosang = (d @ kapal["forward"]) / np.maximum(dist, 1e-9)
        return int(np.count_nonzero((dist > 0.0) & (dist < jarak)
                                    & (cosang > math.cos(math.radians(sudut)))))

    # [AI] Codex, 2026-12-05: snapshot mandiri untuk menguji clearance.
    def get_export_state(self):
        return {"pos": self.P.copy(), "vel": self.V.copy()}

    # [AI] Codex, 2026-12-05: gabungkan metrik P18 dengan metrik integrasi.
    def get_metrics(self):
        bergerak = np.linalg.norm(self.V, axis=1) > 1e-9
        n_bergerak = int(np.count_nonzero(bergerak))
        # V nol memberi kontribusi nol pada rata-rata N arah, tanpa 0/0 di P18.
        phi = polarization(self.V[bergerak]) * n_bergerak / len(self.V) if n_bergerak else 0.0
        return {"polarization": min(1.0, phi), "nn_dist": nearest_dist(self.P),
                "n_boids": len(self.P), "min_ship_dist": self.min_ship_dist,
                "resets": self.resets, "step_ms": self.step_ms,
                # [AI] Claude (2026-12-07): status tombol 1 2 3 (kohesi, separasi, alignment) untuk HUD.
                "aturan": tuple(self.on)}

    # [AI] Codex, 2026-12-05: gambar dua sisi dengan flush seperti Modul C.
    def render_3d(self):
        warna = tuple(rl.Color(*rgba) for rgba in (WARNA_BADAN, WARNA_SAYAP, WARNA_SAYAP_GELAP))
        titik = titik_wyvern(self.P, self.V)
        rl.rl_draw_render_batch_active()
        rl.rl_disable_backface_culling()
        try:
            for boid in zip(*titik):
                draw_boid(boid, warna)
        finally:
            rl.rl_draw_render_batch_active()
            rl.rl_enable_backface_culling()


# [AI] Codex, 2026-12-05: fixture mandiri untuk mengulang satu lintasan uji.
MENARA_UJI = (
    ((0.0, 14.0, -16.0), 3.5),           # m, proxy badan spire
    ((0.0, 24.0, -16.0), 3.5),           # m, proxy bagian atas spire
    ((-21.0, 10.5, -19.0), 2.8),         # m, proxy menara sudut barat
    ((21.0, 10.5, -19.0), 2.8),          # m, proxy menara sudut timur
)
KAPAL_UJI_MULAI = (42.0, 30.0, -31.0)    # m, di timur lintasan utara
KAPAL_UJI_X_AKHIR = -42.0                # m, ujung lintasan ke barat
KAPAL_UJI_LAJU = 8.0                     # m/s, 4–10 untuk uji penghindaran
KAPAL_UJI_RADIUS = 4.5                   # m, mengikuti radius ekspor A


# [AI] Codex, 2026-12-05: kapal uji bergerak ke -X dan memakai format ekspor A.
def kapal_tiruan(t):
    x, y, z = KAPAL_UJI_MULAI
    x -= KAPAL_UJI_LAJU * t
    if x < KAPAL_UJI_X_AKHIR:
        return None
    forward = np.array([-1.0, 0.0, 0.0])
    return {"pos": np.array([x, y, z]), "vel": forward * KAPAL_UJI_LAJU,
            "forward": forward, "radius": KAPAL_UJI_RADIUS}


# [AI] Codex, 2026-12-05: HUD untuk aturan P18 dan interaksi kapal tiruan.
def gambar_hud(kawanan, paused, kapal):
    m = kawanan.get_metrics()
    aturan = "   ".join(f"{i} {nama}: {'on' if aktif else 'off'}"
                        for i, (nama, aktif) in enumerate(zip(NAMA_ATURAN, kawanan.on), 1))
    rl.draw_rectangle(10, 10, 660, 112, rl.fade(rl.RAYWHITE, 0.9))
    rl.draw_text(f"Modul D - Wyvern   |   {aturan}", 20, 20, 18, rl.DARKGRAY)
    rl.draw_text(f"boid {m['n_boids']}   polarisasi {m['polarization']:.2f}   "
                 f"jarak tetangga {m['nn_dist']:.2f} m", 20, 44, 18, rl.DARKGRAY)
    status = "   JEDA" if paused else ""
    rl.draw_text(f"update {m['step_ms']:.2f} ms   reset {m['resets']}{status}   |   H bantuan",
                 20, 68, 18, rl.DARKGRAY)
    if kapal is not None and math.isfinite(m["min_ship_dist"]):
        depan = kawanan.hitung_di_depan(kapal)
        info = f"kapal uji   jarak terdekat {m['min_ship_dist']:.2f} m   boid di depan {depan}"
    else:
        info = "Klik kiri untuk memulai lintasan kapal uji"
    rl.draw_text(info, 20, 92, 18, rl.DARKGRAY)
    rl.draw_fps(LEBAR - 100, 16)


# [AI] Codex, 2026-12-05: daftar kontrol harness berdasarkan peta tombol proyek.
def gambar_bantuan():
    x, y = LEBAR // 2 - 240, TINGGI // 2 - 100
    rl.draw_rectangle(x, y, 480, 200, rl.fade(rl.BLACK, 0.85))
    rl.draw_text("Kontrol Modul D", x + 18, y + 15, 24, rl.RAYWHITE)
    rl.draw_text("1 cohesion   2 separation   3 alignment", x + 18, y + 52, 20, rl.RAYWHITE)
    rl.draw_text("Kiri/kanan orbit   P jeda   R ulang", x + 18, y + 84, 20, rl.RAYWHITE)
    rl.draw_text("Klik kiri jalankan kapal uji", x + 18, y + 116, 20, rl.RAYWHITE)
    rl.draw_text("H tutup bantuan", x + 18, y + 148, 20, rl.RAYWHITE)


# [AI] Codex, 2026-12-05: main P18 diadaptasi menjadi harness 3D tanpa import modul lain.
def main():
    rl.init_window(LEBAR, TINGGI, "Aether Castle Skyport - Modul D")
    try:
        rl.set_target_fps(60)
        kawanan = Flock(menara=MENARA_UJI)
        sudut = math.pi + 0.6
        kamera = rl.Camera3D(posisi_kamera(sudut), v3(KAMERA_TARGET),
                             v3((0.0, 1.0, 0.0)), 45.0, rl.CAMERA_PERSPECTIVE)
        paused = bantuan = False
        t_kapal = None
        while not rl.window_should_close():
            dt = min(rl.get_frame_time(), 1 / 30)
            if rl.is_key_pressed(rl.KEY_H):
                bantuan = not bantuan
            if rl.is_key_pressed(rl.KEY_P):
                paused = not paused
            if rl.is_key_pressed(rl.KEY_R):
                kawanan = Flock(menara=MENARA_UJI)
                t_kapal = None
            if t_kapal is None and rl.is_mouse_button_pressed(rl.MOUSE_BUTTON_LEFT):
                t_kapal = 0.0
            arah = int(rl.is_key_down(rl.KEY_RIGHT)) - int(rl.is_key_down(rl.KEY_LEFT))
            sudut += arah * KAMERA_PUTAR * dt
            kamera.position = posisi_kamera(sudut)
            kawanan.handle_input()
            kapal = kapal_tiruan(t_kapal) if t_kapal is not None else None
            if not paused:
                kawanan.update(dt, kapal)
                t_kapal = t_kapal + dt if kapal is not None else None

            rl.begin_drawing()
            rl.clear_background(rl.Color(181, 215, 239, 255))
            rl.begin_mode_3d(kamera)
            rl.draw_grid(20, 5.0)
            # Bola menggambarkan proxy yang dipakai untuk uji clearance.
            for pusat, jari in MENARA_UJI:
                rl.draw_sphere(v3(pusat), jari, rl.GRAY)
            if kapal is not None:
                rl.draw_sphere(v3(kapal["pos"]), kapal["radius"], rl.BLUE)
            kawanan.render_3d()
            rl.end_mode_3d()
            gambar_hud(kawanan, paused, kapal)
            if bantuan:
                gambar_bantuan()
            rl.end_drawing()
    finally:
        rl.close_window()


# [DOSEN] boids_p18.py, pola pemanggilan harness mandiri.
if __name__ == "__main__":
    main()
