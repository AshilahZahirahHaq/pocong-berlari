"""
settings.py
Konfigurasi global, konstanta game, pemotong SpriteSheet, dan pemuat aset (AssetLoader).
"""

import os
import pygame

# ==============================================================================
# KONSTANTA LAYAR & PERMAINAN
# ==============================================================================
JUDUL_GAME = "Pocong Berlari"
LEBAR_LAYAR = 800
TINGGI_LAYAR = 400
FPS = 60
TANAH_Y = 340

# Konfigurasi Fisika & Kecepatan
GRAVITASI_DASAR = 0.85
KECEPATAN_LOMPAT_DASAR = -15.5
KECEPATAN_AWAL = 6.0
KECEPATAN_MAKSIMAL = 14.0
KENAIKAN_KECEPATAN_PER_LEVEL = 0.8
JARAK_PER_LEVEL = 100  # Setiap 100 meter level dan kecepatan naik

# Palet Warna UI
PUTIH = (255, 255, 255)
HITAM = (15, 15, 25)
ABU_GELAP = (30, 30, 45)
EMAS = (255, 215, 0)
MERAH_DARAH = (220, 45, 55)
HIJAU_MISTIS = (110, 235, 160)
TOSKA = (64, 224, 208)

# Status Permainan (Game States)
STATE_START_MENU = "START_MENU"
STATE_PLAYING = "PLAYING"
STATE_PAUSED = "PAUSED"
STATE_GAME_OVER = "GAME_OVER"

# Lokasi Folder Aset
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMG_DIR = os.path.join(BASE_DIR, "assets", "images")
SFX_DIR = os.path.join(BASE_DIR, "assets", "sounds")
HIGHSCORE_FILE = os.path.join(BASE_DIR, "highscore.json")


# ==============================================================================
# KELAS PEMBANTU: SPRITE SHEET
# ==============================================================================
class SpriteSheet:
    """
    Kelas pembantu untuk memuat gambar sprite sheet dan memotongnya
    menjadi daftar (list) frame menggunakan pygame.Surface.subsurface().
    """

    def __init__(self, filepath: str):
        """Memuat sprite sheet dengan dukungan alpha transparency."""
        self.__sheet = pygame.image.load(filepath).convert_alpha()
        self.__lebar_sheet, self.__tinggi_sheet = self.__sheet.get_size()

    def potong_grid(
        self,
        baris: int,
        kolom: int,
        target_tinggi: int = None,
        target_ukuran: tuple = None,
        skip_kosong: bool = True,
        crop_sisi_transparan: bool = False,
        skala_seragam_berdasarkan_baris: int = None,
    ) -> list:
        """
        Memotong sprite sheet berukuran (baris x kolom) menjadi list 2D berisi frame.
        Setiap sel kosong (sepenuhnya transparan) dilewati secara otomatis
        agar animasi tidak berkedip kosong.
        """
        lebar_sel = self.__lebar_sheet // kolom
        tinggi_sel = self.__tinggi_sheet // baris

        # Hitung faktor skala seragam jika diminta (agar proporsi karakter konsisten
        # antara posisi berdiri dan menunduk)
        faktor_skala = None
        if skala_seragam_berdasarkan_baris is not None and target_tinggi is not None:
            sel_ref = self.__sheet.subsurface(
                pygame.Rect(0, skala_seragam_berdasarkan_baris * tinggi_sel, lebar_sel, tinggi_sel)
            )
            bbox_ref = sel_ref.get_bounding_rect()
            if bbox_ref.height > 0:
                faktor_skala = target_tinggi / float(bbox_ref.height)

        hasil_baris = []

        for r in range(baris):
            # Gunakan struktur data list untuk menampung frame pada tiap baris animasi
            frame_baris = []
            for c in range(kolom):
                rect_sel = pygame.Rect(c * lebar_sel, r * tinggi_sel, lebar_sel, tinggi_sel)
                frame = self.__sheet.subsurface(rect_sel).copy()

                # Lewati sel kosong yang sepenuhnya transparan
                bbox = frame.get_bounding_rect()
                if skip_kosong and (bbox.width == 0 or bbox.height == 0):
                    continue

                # Terapkan penskalaan
                if target_ukuran is not None:
                    frame = pygame.transform.scale(frame, target_ukuran)
                elif faktor_skala is not None:
                    w_baru = max(1, int(round(lebar_sel * faktor_skala)))
                    h_baru = max(1, int(round(tinggi_sel * faktor_skala)))
                    frame = pygame.transform.scale(frame, (w_baru, h_baru))
                elif target_tinggi is not None:
                    rasio = target_tinggi / float(tinggi_sel)
                    w_baru = max(1, int(round(lebar_sel * rasio)))
                    frame = pygame.transform.scale(frame, (w_baru, target_tinggi))

                # Pangkas ruang transparan di atas & kiri-kanan, sambil mempertahankan
                # dasar pijakan (bottom) sel agar karakter menapak tanah secara konsisten
                if crop_sisi_transparan:
                    bbox_skala = frame.get_bounding_rect()
                    if bbox_skala.width > 0 and bbox_skala.height > 0:
                        rect_crop = pygame.Rect(
                            bbox_skala.left,
                            bbox_skala.top,
                            bbox_skala.width,
                            frame.get_height() - bbox_skala.top,
                        )
                        frame = frame.subsurface(rect_crop).copy()

                frame_baris.append(frame)

            hasil_baris.append(frame_baris)

        return hasil_baris

    def potong_flat(self, baris: int, kolom: int, **kwargs) -> list:
        """Menggabungkan seluruh frame non-kosong dari semua baris menjadi satu list 1D."""
        grid = self.potong_grid(baris, kolom, **kwargs)
        semua_frame = []
        for row in grid:
            semua_frame.extend(row)
        return semua_frame


# ==============================================================================
# PEMUAT SELURUH ASET GAMBAR & AUDIO
# ==============================================================================
class AssetLoader:
    """Kelas utilitas untuk memuat seluruh aset gambar (.png) dan audio (.mp3)."""

    def __init__(self):
        self.images = {}
        self.animations = {}
        self.sounds = {}
        self.bgm_path = os.path.join(SFX_DIR, "bgm_malam.mp3")
        self.__muat_gambar()
        self.__muat_audio()

    def __muat_gambar(self):
        """Memuat gambar statis dan seluruh sprite sheet beranimasi."""
        # 1. Gambar Latar Belakang & HUD Statis
        langit = pygame.image.load(os.path.join(IMG_DIR, "langit_malam_bg.png")).convert()
        self.images["langit"] = pygame.transform.scale(langit, (LEBAR_LAYAR, TINGGI_LAYAR))

        pohon = pygame.image.load(os.path.join(IMG_DIR, "bg_pohon.png")).convert_alpha()
        self.images["pohon"] = pygame.transform.scale(pohon, (LEBAR_LAYAR, 300))

        lantai = pygame.image.load(os.path.join(IMG_DIR, "lantai_lintasan.png")).convert_alpha()
        self.images["lantai"] = pygame.transform.scale(lantai, (LEBAR_LAYAR, 60))

        shield_hud = pygame.image.load(os.path.join(IMG_DIR, "hud_shield.png")).convert_alpha()
        self.images["hud_shield"] = pygame.transform.scale(shield_hud, (32, 32))

        bar_bingkai = pygame.image.load(os.path.join(IMG_DIR, "hud_bar_bingkai.png")).convert_alpha()
        self.images["hud_bar_bingkai"] = pygame.transform.scale(bar_bingkai, (180, 22))

        bar_isi = pygame.image.load(os.path.join(IMG_DIR, "hud_bar_isi.png")).convert_alpha()
        self.images["hud_bar_isi"] = pygame.transform.scale(bar_isi, (166, 12))

        # 2. Sprite Sheet Pocong (8 baris x 9 kolom)
        # Menggunakan skala seragam berdasarkan baris 'hop' (baris 1) setinggi 75 px
        # sehingga saat menunduk tingginya otomatis proporsional (~40 px)
        pocong_sheet = SpriteSheet(os.path.join(IMG_DIR, "pocong.png"))
        grid_pocong = pocong_sheet.potong_grid(
            baris=8,
            kolom=9,
            target_tinggi=75,
            skip_kosong=True,
            crop_sisi_transparan=True,
            skala_seragam_berdasarkan_baris=1,
        )
        self.animations["pocong"] = {
            "idle": grid_pocong[0],
            "hop": grid_pocong[1],
            "jump": grid_pocong[2],
            "duck_down": grid_pocong[3],
            "duck_hop": grid_pocong[4],
            "duck_up": grid_pocong[5],
            "hurt": grid_pocong[6],
            "die": grid_pocong[7],
        }

        # 3. Sprite Sheet Rintangan
        kuburan_sheet = SpriteSheet(os.path.join(IMG_DIR, "kuburan_spritesheet.png"))
        self.animations["kuburan"] = kuburan_sheet.potong_flat(
            baris=6,
            kolom=8,
            target_tinggi=70,
            skip_kosong=True,
            crop_sisi_transparan=True,
        )

        tuyul_sheet = SpriteSheet(os.path.join(IMG_DIR, "tuyul_sheet.png"))
        self.animations["tuyul"] = tuyul_sheet.potong_flat(
            baris=1,
            kolom=4,
            target_ukuran=(40, 50),
            skip_kosong=True,
        )

        kuyang_sheet = SpriteSheet(os.path.join(IMG_DIR, "kuyang_sheet_v2.png"))
        self.animations["kuyang"] = kuyang_sheet.potong_flat(
            baris=1,
            kolom=6,
            target_ukuran=(55, 55),
            skip_kosong=True,
        )

        # 4. Sprite Sheet Item Power-Up & Bonus
        sesajen_sheet = SpriteSheet(os.path.join(IMG_DIR, "sesajen_sheet.png"))
        self.animations["sesajen"] = sesajen_sheet.potong_flat(
            baris=1,
            kolom=8,
            target_ukuran=(40, 40),
            skip_kosong=True,
        )

        jimat_sheet = SpriteSheet(os.path.join(IMG_DIR, "jimat_sheet.png"))
        self.animations["jimat"] = jimat_sheet.potong_flat(
            baris=1,
            kolom=8,
            target_ukuran=(40, 40),
            skip_kosong=True,
        )

    def __muat_audio(self):
        """Memuat seluruh file audio .mp3 secara aman dengan try-except."""
        daftar_sfx = {
            "lompat": "lompat.mp3",
            "ambil_item": "ambil_item.mp3",
            "shield_pecah": "shield_pecah.mp3",
            "game_over": "game_over.mp3",
        }
        for kunci, nama_file in daftar_sfx.items():
            try:
                path_file = os.path.join(SFX_DIR, nama_file)
                self.sounds[kunci] = pygame.mixer.Sound(path_file)
            except Exception:
                self.sounds[kunci] = None

    def putar_sfx(self, nama_sfx: str):
        """Memutar efek suara jika tersedia."""
        sfx = self.sounds.get(nama_sfx)
        if sfx is not None:
            try:
                sfx.play()
            except Exception:
                pass

    def putar_bgm(self):
        """Memutar musik latar secara berulang (looping)."""
        try:
            if os.path.exists(self.bgm_path):
                pygame.mixer.music.load(self.bgm_path)
                pygame.mixer.music.set_volume(0.45)
                pygame.mixer.music.play(-1)
        except Exception:
            pass

    def jeda_bgm(self):
        """Menjeda musik latar saat permainan di-pause."""
        try:
            pygame.mixer.music.pause()
        except Exception:
            pass

    def lanjut_bgm(self):
        """Melanjutkan musik latar setelah di-pause."""
        try:
            pygame.mixer.music.unpause()
        except Exception:
            pass

    def hentikan_bgm(self):
        """Menghentikan musik latar saat Game Over."""
        try:
            pygame.mixer.music.stop()
        except Exception:
            pass