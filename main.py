"""
main.py
File utama (Entry Point) game "Pocong Berlari".
Mengatur loop permainan, state machine, spawning, deteksi tabrakan, dan UI/HUD.
"""

import random
import sys
import pygame
from entities import Jimat, Kuburan, Kuyang, Pocong, Sesajen, Tuyul
from managers import LeaderboardManager, ParallaxBackground, ScoreManager
from settings import (
    ABU_GELAP,
    AssetLoader,
    EMAS,
    FPS,
    HIJAU_MISTIS,
    HITAM,
    JUDUL_GAME,
    KECEPATAN_AWAL,
    KECEPATAN_MAKSIMAL,
    KENAIKAN_KECEPATAN_PER_LEVEL,
    LEBAR_LAYAR,
    MERAH_DARAH,
    PUTIH,
    STATE_GAME_OVER,
    STATE_PAUSED,
    STATE_PLAYING,
    STATE_START_MENU,
    TANAH_Y,
    TINGGI_LAYAR,
    TOSKA,
)


class GameController:
    """
    Kelas pengendali utama permainan (Game State Machine & Main Loop).
    """

    def __init__(self):
        pygame.init()
        try:
            pygame.mixer.init()
        except Exception:
            pass

        self.__layar = pygame.display.set_mode((LEBAR_LAYAR, TINGGI_LAYAR))
        pygame.display.set_caption(JUDUL_GAME)
        self.__clock = pygame.time.Clock()

        # Font UI
        self.__font_judul = pygame.font.SysFont("arial", 40, bold=True)
        self.__font_subjudul = pygame.font.SysFont("arial", 22, bold=True)
        self.__font_hud = pygame.font.SysFont("arial", 18, bold=True)
        self.__font_kecil = pygame.font.SysFont("arial", 15)

        # Inisialisasi Aset, Pengelola Skor, Leaderboard, & Parallax
        self.__assets = AssetLoader()
        self.__score_manager = ScoreManager()
        self.__leaderboard = LeaderboardManager()
        self.__parallax = ParallaxBackground(
            self.__assets.images["langit"],
            self.__assets.images["pohon"],
            self.__assets.images["lantai"],
        )

        # Sprite Groups
        self.__pocong = Pocong(self.__assets.animations["pocong"], pos_x=125)
        self.__grup_pemain = pygame.sprite.GroupSingle(self.__pocong)
        self.__grup_rintangan = pygame.sprite.Group()
        self.__grup_item = pygame.sprite.Group()

        # Atribut Private State & Kecepatan
        self.__state = STATE_START_MENU
        self.__kecepatan_dasar = KECEPATAN_AWAL
        self.__cooldown_spawn_rintangan = 70
        self.__cooldown_spawn_item = 110
        self.__is_new_high_score = False
        self.__pesan_event = ""
        self.__timer_pesan = 0

        self.__pocong.set_mode_menu()

    # --------------------------------------------------------------------------
    # GETTER & SETTER KECEPATAN GAME (Encapsulation)
    # --------------------------------------------------------------------------
    def get_kecepatan(self) -> float:
        return self.__kecepatan_dasar

    def set_kecepatan(self, nilai: float):
        """Mengatur kecepatan dasar game dan menyelaraskan semua objek aktif."""
        self.__kecepatan_dasar = min(KECEPATAN_MAKSIMAL, max(KECEPATAN_AWAL, float(nilai)))
        for rintangan in self.__grup_rintangan:
            rintangan.set_kecepatan(self.__kecepatan_dasar)
        for item in self.__grup_item:
            item.set_kecepatan(self.__kecepatan_dasar)

    # --------------------------------------------------------------------------
    # MANAJEMEN SESI & SPAWNING
    # --------------------------------------------------------------------------
    def __mulai_permainan_baru(self):
        """Memulai atau mengulang sesi permainan dari awal."""
        self.__grup_rintangan.empty()
        self.__grup_item.empty()
        self.__score_manager.reset()
        self.__pocong.reset()
        self.set_kecepatan(KECEPATAN_AWAL)

        self.__cooldown_spawn_rintangan = 60
        self.__cooldown_spawn_item = 100
        self.__is_new_high_score = False
        self.__pesan_event = ""
        self.__timer_pesan = 0

        self.__state = STATE_PLAYING
        self.__assets.putar_bgm()

    def __tampilkan_notifikasi(self, teks: str, durasi: int = 75):
        self.__pesan_event = teks
        self.__timer_pesan = durasi

    def __spawn_rintangan(self):
        """Memunculkan variasi rintangan secara adil sesuai jarak antar objek."""
        level = self.__score_manager.get_level()
        pilihan = ["kuburan", "kuyang_rendah", "tuyul"]
        if level >= 2:
            pilihan.append("kuyang_tinggi")

        jenis = random.choice(pilihan)
        pos_x = LEBAR_LAYAR + random.randint(30, 80)

        if jenis == "kuburan":
            obj = Kuburan(self.__assets.animations["kuburan"], pos_x, self.__kecepatan_dasar)
        elif jenis == "tuyul":
            obj = Tuyul(self.__assets.animations["tuyul"], pos_x, self.__kecepatan_dasar)
        elif jenis == "kuyang_rendah":
            obj = Kuyang(self.__assets.animations["kuyang"], pos_x, self.__kecepatan_dasar, "rendah")
        else:
            obj = Kuyang(self.__assets.animations["kuyang"], pos_x, self.__kecepatan_dasar, "tinggi")

        self.__grup_rintangan.add(obj)

        # Hitung jeda aman sebelum rintangan berikutnya muncul
        jeda_min = max(48, int(92 - self.__kecepatan_dasar * 3.0))
        jeda_maks = max(72, int(132 - self.__kecepatan_dasar * 3.0))
        self.__cooldown_spawn_rintangan = random.randint(jeda_min, jeda_maks)

    def __spawn_item(self):
        """Memunculkan item Sesajen atau Jimat tanpa bertumpuk dengan rintangan."""
        pos_x = LEBAR_LAYAR + 60
        # Pastikan tidak terlalu dekat dengan rintangan yang baru spawn
        for r in self.__grup_rintangan:
            if abs(r.rect.centerx - pos_x) < 110:
                self.__cooldown_spawn_item = 30
                return

        tinggi_y = random.choice([TANAH_Y - 25, TANAH_Y - 95])
        # Peluang Jimat muncul ~25% jika belum punya shield, sisanya Sesajen
        if not self.__pocong.has_shield() and random.random() < 0.28:
            item = Jimat(self.__assets.animations["jimat"], pos_x, tinggi_y, self.__kecepatan_dasar)
        else:
            item = Sesajen(self.__assets.animations["sesajen"], pos_x, tinggi_y, self.__kecepatan_dasar)

        self.__grup_item.add(item)
        self.__cooldown_spawn_item = random.randint(130, 220)

    # --------------------------------------------------------------------------
    # EVENT LOOP & LOGIKA UPDATE
    # --------------------------------------------------------------------------
    def __proses_event(self):
        """Menangani seluruh input keyboard dan event jendela Pygame."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if self.__state == STATE_START_MENU:
                    if event.key == pygame.K_SPACE:
                        self.__mulai_permainan_baru()

                elif self.__state == STATE_PLAYING:
                    if event.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_w):
                        if self.__pocong.lompat():
                            self.__score_manager.catat_lompatan()
                            self.__assets.putar_sfx("lompat")
                    elif event.key == pygame.K_p:
                        self.__state = STATE_PAUSED
                        self.__assets.jeda_bgm()

                elif self.__state == STATE_PAUSED:
                    if event.key == pygame.K_p:
                        self.__state = STATE_PLAYING
                        self.__assets.lanjut_bgm()

                elif self.__state == STATE_GAME_OVER:
                    if event.key == pygame.K_SPACE and self.__pocong.is_animasi_mati_selesai():
                        self.__mulai_permainan_baru()

        # Input tahan tombol (menunduk selama DOWN / S ditekan)
        if self.__state == STATE_PLAYING:
            keys = pygame.key.get_pressed()
            sedang_tekan_bawah = keys[pygame.K_DOWN] or keys[pygame.K_s]
            self.__pocong.menunduk(sedang_tekan_bawah)

    def __update_playing(self):
        """Memperbarui seluruh objek dan mekanik saat permainan berlangsung."""
        self.__parallax.update(self.__kecepatan_dasar)
        self.__pocong.update(mode_menu=False)
        self.__grup_rintangan.update()
        self.__grup_item.update()

        if self.__timer_pesan > 0:
            self.__timer_pesan -= 1

        # Perbarui jarak & cek kenaikan level tiap 100 meter
        naik_level = self.__score_manager.perbarui_jarak(self.__kecepatan_dasar)
        if naik_level:
            kecepatan_baru = self.get_kecepatan() + KENAIKAN_KECEPATAN_PER_LEVEL
            self.set_kecepatan(kecepatan_baru)
            self.__tampilkan_notifikasi(f"LEVEL {self.__score_manager.get_level()}! KECEPATAN NAIK!")

        # Spawning rintangan dan item
        self.__cooldown_spawn_rintangan -= 1
        if self.__cooldown_spawn_rintangan <= 0:
            self.__spawn_rintangan()

        self.__cooldown_spawn_item -= 1
        if self.__cooldown_spawn_item <= 0:
            self.__spawn_item()

        # Deteksi pengambilan Item dengan collide_rect_ratio(0.8)
        item_terambil = pygame.sprite.spritecollide(
            self.__pocong,
            self.__grup_item,
            True,
            pygame.sprite.collide_rect_ratio(0.8),
        )
        for item in item_terambil:
            self.__score_manager.catat_item()
            self.__assets.putar_sfx("ambil_item")
            if isinstance(item, Sesajen):
                # Pemanggilan Method Overloading (2 argumen)
                self.__score_manager.tambah_skor(0, bonus=item.get_nilai_bonus())
                self.__tampilkan_notifikasi("+25 SESAJEN!", durasi=50)
            elif isinstance(item, Jimat):
                self.__pocong.set_shield(True)
                self.__tampilkan_notifikasi("JIMAT AKTIF (SHIELD)!", durasi=60)

        # Deteksi tabrakan dengan Rintangan (hitbox 80% agar adil)
        if not self.__pocong.is_kebal():
            tabrakan = pygame.sprite.spritecollide(
                self.__pocong,
                self.__grup_rintangan,
                False,
                pygame.sprite.collide_rect_ratio(0.8),
            )
            if tabrakan:
                if self.__pocong.has_shield():
                    self.__pocong.terkena_hit_dengan_shield()
                    self.__assets.putar_sfx("shield_pecah")
                    self.__tampilkan_notifikasi("SHIELD PECAH!", durasi=55)
                else:
                    self.__picu_game_over()

    def __picu_game_over(self):
        """Memicu transisi ke status GAME_OVER, menyimpan skor, dan memutar SFX."""
        self.__pocong.mati()
        self.__assets.hentikan_bgm()
        self.__assets.putar_sfx("game_over")

        skor_akhir = self.__score_manager.get_skor()
        jarak_akhir = self.__score_manager.get_jarak()
        self.__is_new_high_score = self.__leaderboard.tambah_rekor(skor_akhir, jarak_akhir)
        self.__state = STATE_GAME_OVER

    # --------------------------------------------------------------------------
    # RENDERING UI & HUD
    # --------------------------------------------------------------------------
    def __gambar_hud(self):
        """Menggambar HUD skor, jarak, progress bar level, dan ikon Shield."""
        # Panel latar tipis HUD
        overlay_hud = pygame.Surface((LEBAR_LAYAR, 46), pygame.SRCALPHA)
        overlay_hud.fill((10, 10, 20, 140))
        self.__layar.blit(overlay_hud, (0, 0))

        # Skor & Jarak (Kiri)
        teks_skor = self.__font_hud.render(
            f"SKOR: {self.__score_manager.get_skor()}", True, EMAS
        )
        teks_jarak = self.__font_hud.render(
            f"JARAK: {self.__score_manager.get_jarak()} m", True, PUTIH
        )
        self.__layar.blit(teks_skor, (16, 12))
        self.__layar.blit(teks_jarak, (155, 12))

        # Progress Bar Level Kecepatan (Tengah-Kanan)
        bar_x, bar_y = 335, 13
        bingkai = self.__assets.images["hud_bar_bingkai"]
        isi = self.__assets.images["hud_bar_isi"]

        progres = self.__score_manager.get_progres_level()
        lebar_isi = int(isi.get_width() * progres)
        self.__layar.blit(bingkai, (bar_x, bar_y))
        if lebar_isi > 0:
            self.__layar.blit(
                isi,
                (bar_x + 7, bar_y + 5),
                area=pygame.Rect(0, 0, lebar_isi, isi.get_height()),
            )

        teks_lvl = self.__font_kecil.render(
            f"LVL {self.__score_manager.get_level()} ({self.__score_manager.get_sisa_meter_level()}/100m)",
            True,
            TOSKA,
        )
        self.__layar.blit(teks_lvl, (bar_x + 190, 14))

        # Ikon Shield Aktif (Pojok Kanan)
        if self.__pocong.has_shield():
            self.__layar.blit(self.__assets.images["hud_shield"], (LEBAR_LAYAR - 48, 7))

        # Notifikasi melayang (Level Up / Bonus / Shield)
        if self.__timer_pesan > 0 and self.__pesan_event:
            teks_notif = self.__font_subjudul.render(self.__pesan_event, True, EMAS)
            rect_notif = teks_notif.get_rect(center=(LEBAR_LAYAR // 2, 75))
            self.__layar.blit(teks_notif, rect_notif)

    def __gambar_start_menu(self):
        """Menggambar tampilan awal (START_MENU) beserta tabel Top 5 High Score."""
        # Overlay gelap transparan agar teks kontras di atas langit malam
        overlay = pygame.Surface((LEBAR_LAYAR, TINGGI_LAYAR), pygame.SRCALPHA)
        overlay.fill((10, 10, 22, 110))
        self.__layar.blit(overlay, (0, 0))

        # Judul Utama
        judul_shadow = self.__font_judul.render("POCONG BERLARI", True, HITAM)
        judul = self.__font_judul.render("POCONG BERLARI", True, EMAS)
        self.__layar.blit(judul_shadow, (LEBAR_LAYAR // 2 - judul.get_width() // 2 + 3, 25))
        self.__layar.blit(judul, (LEBAR_LAYAR // 2 - judul.get_width() // 2, 22))

        sub = self.__font_kecil.render("Endless Runner Horor Nusantara", True, TOSKA)
        self.__layar.blit(sub, (LEBAR_LAYAR // 2 - sub.get_width() // 2, 68))

        # Kartu Panduan Kontrol (Kiri-Tengah)
        kartu_kontrol = pygame.Surface((260, 130), pygame.SRCALPHA)
        kartu_kontrol.fill((20, 20, 35, 190))
        pygame.draw.rect(kartu_kontrol, TOSKA, kartu_kontrol.get_rect(), 2, border_radius=8)
        self.__layar.blit(kartu_kontrol, (220, 110))

        daftar_kontrol = [
            ("KONTROL PERMAINAN", EMAS),
            ("SPASI / W / ATAS : Lompat", PUTIH),
            ("S / BAWAH         : Menunduk", PUTIH),
            ("P                 : Jeda / Lanjut", PUTIH),
            ("Ambil Sesajen (+25) & Jimat (Shield)", HIJAU_MISTIS),
        ]
        for i, (teks, warna) in enumerate(daftar_kontrol):
            render = self.__font_kecil.render(teks, True, warna)
            self.__layar.blit(render, (234, 120 + i * 22))

        # Kartu Top 5 High Score (Kanan)
        kartu_skor = pygame.Surface((265, 160), pygame.SRCALPHA)
        kartu_skor.fill((20, 20, 35, 190))
        pygame.draw.rect(kartu_skor, EMAS, kartu_skor.get_rect(), 2, border_radius=8)
        self.__layar.blit(kartu_skor, (505, 110))

        judul_top = self.__font_hud.render("TOP 5 HIGH SCORE", True, EMAS)
        self.__layar.blit(judul_top, (550, 118))

        top_scores = self.__leaderboard.get_top_scores()
        if not top_scores:
            kosong = self.__font_kecil.render("Belum ada rekor tersimpan.", True, PUTIH)
            self.__layar.blit(kosong, (552, 165))
        else:
            for idx, entri in enumerate(top_scores, start=1):
                baris = self.__font_kecil.render(
                    f"{idx}. Skor: {entri['skor']}  ({entri['jarak']} m)", True, PUTIH
                )
                self.__layar.blit(baris, (525, 126 + idx * 24))

        # Instruksi Mulai (berkedip halus)
        if (pygame.time.get_ticks() // 450) % 2 == 0:
            mulai = self.__font_subjudul.render("Tekan [SPASI] untuk Mulai Berlari!", True, PUTIH)
            self.__layar.blit(mulai, (LEBAR_LAYAR // 2 - mulai.get_width() // 2, 290))

    def __gambar_paused(self):
        """Menggambar overlay saat permainan dijeda (PAUSED)."""
        overlay = pygame.Surface((LEBAR_LAYAR, TINGGI_LAYAR), pygame.SRCALPHA)
        overlay.fill((10, 10, 20, 165))
        self.__layar.blit(overlay, (0, 0))

        teks_jeda = self.__font_judul.render("PERMAINAN DIJEDA", True, EMAS)
        teks_lanjut = self.__font_subjudul.render("Tekan [P] untuk Melanjutkan", True, PUTIH)
        self.__layar.blit(teks_jeda, teks_jeda.get_rect(center=(LEBAR_LAYAR // 2, 165)))
        self.__layar.blit(teks_lanjut, teks_lanjut.get_rect(center=(LEBAR_LAYAR // 2, 220)))

    def __gambar_game_over(self):
        """Menggambar layar GAME_OVER setelah animasi 'die' Pocong selesai diputar."""
        if not self.__pocong.is_animasi_mati_selesai():
            return

        overlay = pygame.Surface((LEBAR_LAYAR, TINGGI_LAYAR), pygame.SRCALPHA)
        overlay.fill((12, 8, 16, 175))
        self.__layar.blit(overlay, (0, 0))

        # Kartu Ringkasan Game Over
        kartu = pygame.Surface((460, 265), pygame.SRCALPHA)
        kartu.fill((24, 20, 34, 230))
        pygame.draw.rect(kartu, MERAH_DARAH, kartu.get_rect(), 3, border_radius=12)
        self.__layar.blit(kartu, (170, 65))

        teks_go = self.__font_subjudul.render("Pocong Kembali Ke Alamnya!", True, MERAH_DARAH)
        self.__layar.blit(teks_go, teks_go.get_rect(center=(LEBAR_LAYAR // 2, 95)))

        if self.__is_new_high_score:
            teks_hs = self.__font_hud.render("NEW HIGH SCORE!", True, EMAS)
            self.__layar.blit(teks_hs, teks_hs.get_rect(center=(LEBAR_LAYAR // 2, 125)))

        # Ringkasan Statistik Sesi
        stats = [
            f"Skor Akhir     : {self.__score_manager.get_skor()}",
            f"Jarak Tempuh   : {self.__score_manager.get_jarak()} meter",
            f"Total Lompatan : {self.__score_manager.get_total_lompatan()} kali",
            f"Item Diambil   : {self.__score_manager.get_total_item()} item",
        ]
        for i, baris in enumerate(stats):
            render_stat = self.__font_hud.render(baris, True, PUTIH)
            self.__layar.blit(render_stat, (265, 152 + i * 28))

        teks_ulang = self.__font_hud.render("Tekan [SPASI] untuk Bermain Lagi", True, HIJAU_MISTIS)
        self.__layar.blit(teks_ulang, teks_ulang.get_rect(center=(LEBAR_LAYAR // 2, 295)))

    def __render(self):
        """Merender seluruh lapisan visual sesuai state permainan."""
        self.__parallax.draw(self.__layar)
        self.__grup_rintangan.draw(self.__layar)
        self.__grup_item.draw(self.__layar)

        # Efek berkedip saat Pocong dalam masa kebal setelah Shield pecah
        if not (self.__pocong.is_kebal() and (pygame.time.get_ticks() // 60) % 2 == 0):
            self.__grup_pemain.draw(self.__layar)

        if self.__state == STATE_START_MENU:
            self.__gambar_start_menu()
        elif self.__state == STATE_PLAYING:
            self.__gambar_hud()
        elif self.__state == STATE_PAUSED:
            self.__gambar_hud()
            self.__gambar_paused()
        elif self.__state == STATE_GAME_OVER:
            self.__gambar_hud()
            self.__gambar_game_over()

        pygame.display.flip()

    # --------------------------------------------------------------------------
    # MAIN LOOP
    # --------------------------------------------------------------------------
    def jalankan(self):
        """Menjalankan game loop utama pada 60 FPS."""
        while True:
            self.__proses_event()

            if self.__state == STATE_START_MENU:
                self.__pocong.update(mode_menu=True)
            elif self.__state == STATE_PLAYING:
                self.__update_playing()
            elif self.__state == STATE_GAME_OVER:
                # Lanjutkan animasi 'die' Pocong hingga selesai di tanah
                if not self.__pocong.is_animasi_mati_selesai():
                    self.__pocong.update(mode_menu=False)

            self.__render()
            self.__clock.tick(FPS)


if __name__ == "__main__":
    game = GameController()
    game.jalankan()