"""
Aether Castle Skyport - program utama. PJ: Faris.
Menyatukan Modul A (kapal langit), Modul C (bendera), dan Modul D (kawanan burung) dengan satu dt.
Modul tidak saling import; hanya file ini yang meng-import modul dan meneruskan data di antara mereka.
Sebagian kode dibantu asisten AI (label [AI]); rinciannya ada di tabel atribusi README.

Jalankan:  python main.py
"""
import numpy as np

from mod_a_skyship import Skyship
from mod_c_cloth import Banner


# ---------- Satu langkah simulasi ----------
# [AI] urutan update per frame (brief §6.2): D dibaca dulu untuk D->A, lalu A bergerak,
#      lalu D dan C membaca posisi kapal yang BARU. Semua modul mendapat dt yang sama.
def langkah(kapal, bendera, kawanan, angin, dt):
    """Majukan semua modul satu frame. kawanan boleh None (Modul D belum ada)."""
    if dt <= 0.0:
        return
    ekspor = kapal.get_export_state()
    n_boid = kawanan.hitung_di_depan(ekspor) if kawanan is not None else 0
    kapal.update(dt, n_boid)
    ekspor = kapal.get_export_state()            # posisi setelah kapal bergerak
    if kawanan is not None:
        kawanan.update(dt, ekspor)
    bendera.update(dt, angin, ekspor)


# ---------- Cek tanpa jendela ----------
# [AI] menjalankan simulasi beberapa detik tanpa menggambar, lalu mencetak angka dari get_metrics().
#      Berguna untuk memeriksa bahwa semua modul tersambung sebelum jendelanya ada.
def cek_tanpa_jendela(detik=30.0, dt=1 / 60):
    """30 detik: kapal melewati bendera sekitar detik 15-20 (A->C). Tiap baris = nilai terbesar dalam 10 detik terakhir."""
    kapal, bendera = Skyship(), Banner()
    angin = np.array([-6.0, 0.0, 1.5])
    print(f"{'t (s)':>6} {'kapal m/s':>10} {'regang maks':>12} {'angin kapal':>12} {'reset':>6}")
    v_maks = regang_maks = angin_maks = 0.0
    for i in range(1, round(detik / dt) + 1):
        langkah(kapal, bendera, None, angin, dt)
        a, c = kapal.get_metrics(), bendera.get_metrics()
        v_maks = max(v_maks, a["ship_speed"])
        regang_maks = max(regang_maks, c["stretch_max"])
        angin_maks = max(angin_maks, c["ship_wind_at_banner"])
        if i % round(10.0 / dt) == 0:            # satu baris tiap 10 detik simulasi
            print(f"{i * dt:6.1f} {v_maks:10.2f} {100 * regang_maks:11.1f}% {angin_maks:12.2f} {c['resets']:6d}")
            v_maks = regang_maks = angin_maks = 0.0


if __name__ == "__main__":
    cek_tanpa_jendela()
