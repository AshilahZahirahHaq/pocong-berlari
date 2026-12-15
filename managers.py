"""
managers.py
Pengelola skor (ScoreManager), papan peringkat (LeaderboardManager),
dan latar belakang parallax multi-lapisan (ParallaxBackground).
"""

import json
import os
from datetime import datetime
from settings import HIGHSCORE_FILE, JARAK_PER_LEVEL, LEBAR_LAYAR, TANAH_Y


# ==============================================================================
# PENGELOLA SKOR & STATISTIK SESI (Encapsulation & Method Overloading)
# ==============================================================================
class ScoreManager:
    """
    Mengelola skor, jarak tempuh (meter), level kecepatan, dan statistik sesi.
    """

    def __init__(self):
        self.__skor = 0.0
        self.__jarak_meter = 0.0
        self.__total_lompatan = 0
        self.__total_item_diambil = 0
        self.__level_sekarang = 1

    def reset(self):
        """Mereset seluruh statistik untuk sesi permainan baru."""
        self.__skor = 0.0
        self.__jarak_meter = 0.0
        self.__total_lompatan = 0
        self.__total_item_diambil = 0
        self.__level_sekarang = 1

    # Getter (Encapsulation)
    def get_skor(self) -> int:
        return int(self.__skor)

    def get_jarak(self) -> int:
        return int(self.__jarak_meter)

    def get_level(self) -> int:
        return self.__level_sekarang

    def get_total_lompatan(self) -> int:
        return self.__total_lompatan

    def get_total_item(self) -> int:
        return self.__total_item_diambil

    def catat_lompatan(self):
        self.__total_lompatan += 1

    def catat_item(self):
        self.__total_item_diambil += 1

    # --------------------------------------------------------------------------
    # IMPLEMENTASI METHOD OVERLOADING (Gaya Python dengan Default Parameters)
    # --------------------------------------------------------------------------
    def tambah_skor(self, poin: float, bonus: float = 0.0, multiplier: float = 1.0):
        """
        Implementasi Method Overloading pada Python menggunakan default parameter.
        Metode ini dapat dipanggil dengan berbagai kombinasi argumen:
        1. tambah_skor(poin)                    -> skor progresif jarak per frame
        2. tambah_skor(poin, bonus)             -> skor + bonus item Sesajen
        3. tambah_skor(poin, bonus, multiplier) -> skor dengan pengali bonus level
        """
        total_tambahan = (poin + bonus) * multiplier
        self.__skor += total_tambahan

    def perbarui_jarak(self, kecepatan_saat_ini: float) -> bool:
        """
        Menambah jarak tempuh berdasarkan kecepatan saat ini.
        Mengembalikan True jika pemain baru saja mencapai kelipatan 100 meter (naik level).
        """
        # Konversi piksel per frame menjadi satuan meter yang nyaman dibaca
        tambahan_meter = kecepatan_saat_ini * 0.025
        self.__jarak_meter += tambahan_meter
        self.tambah_skor(tambahan_meter)  # Pemanggilan overloading dengan 1 argumen

        level_baru = int(self.__jarak_meter // JARAK_PER_LEVEL) + 1
        if level_baru > self.__level_sekarang:
            self.__level_sekarang = level_baru
            return True
        return False

    def get_progres_level(self) -> float:
        """Mengembalikan persentase progres jarak (0.0 s.d. 1.0) menuju 100m berikutnya."""
        sisa_jarak = self.__jarak_meter % JARAK_PER_LEVEL
        return sisa_jarak / float(JARAK_PER_LEVEL)

    def get_sisa_meter_level(self) -> int:
        """Mengembalikan jarak saat ini pada rentang 0-99 meter dalam level berjalan."""
        return int(self.__jarak_meter % JARAK_PER_LEVEL)


# ==============================================================================
# PENGELOLA LEADERBOARD TOP 5 (Struktur Data List & Dict + JSON)
# ==============================================================================
class LeaderboardManager:
    """
    Mengelola penyimpanan dan pengurutan Top 5 High Score ke file highscore.json
    menggunakan struktur data Python list dan dict.
    """

    def __init__(self, filepath: str = HIGHSCORE_FILE, batas_maks: int = 5):
        self.__filepath = filepath
        self.__batas_maks = batas_maks
        self.__daftar_skor = []  # Struktur data list berisi dict skor
        self.muat_skor()

    def muat_skor(self):
        """Memuat data Top 5 High Score dari file JSON lokal."""
        if not os.path.exists(self.__filepath):
            self.__daftar_skor = []
            return

        try:
            with open(self.__filepath, "r", encoding="utf-8") as file:
                data = json.load(file)
                if isinstance(data, list):
                    self.__daftar_skor = data[: self.__batas_maks]
                else:
                    self.__daftar_skor = []
        except Exception:
            self.__daftar_skor = []

    def __simpan_ke_file(self):
        """Menyimpan list Top 5 High Score ke dalam file highscore.json."""
        try:
            with open(self.__filepath, "w", encoding="utf-8") as file:
                json.dump(self.__daftar_skor, file, indent=4)
        except Exception:
            pass

    def tambah_rekor(self, skor: int, jarak: int) -> bool:
        """
        Menambahkan skor baru ke list, mengurutkan secara descending,
        dan membatasi maksimal 5 rekor terbaik.
        Mengembalikan True jika skor berhasil menjadi rekor tertinggi #1 (NEW HIGH SCORE).
        """
        if skor <= 0:
            return False

        skor_tertinggi_lama = self.get_high_score_tertinggi()
        is_new_high_score = skor > skor_tertinggi_lama

        entri_baru = {
            "skor": int(skor),
            "jarak": int(jarak),
            "tanggal": datetime.now().strftime("%d/%m %H:%M"),
        }
        self.__daftar_skor.append(entri_baru)

        # Sorting descending berdasarkan nilai 'skor'
        self.__daftar_skor.sort(key=lambda item: item["skor"], reverse=True)
        self.__daftar_skor = self.__daftar_skor[: self.__batas_maks]
        self.__simpan_ke_file()

        return is_new_high_score

    def get_top_scores(self) -> list:
        """Mengembalikan salinan list Top 5 High Score."""
        return list(self.__daftar_skor)

    def get_high_score_tertinggi(self) -> int:
        """Mengembalikan skor tertinggi (#1), atau 0 jika belum ada data."""
        if not self.__daftar_skor:
            return 0
        return int(self.__daftar_skor[0].get("skor", 0))


# ==============================================================================
# PENGELOLA LATAR BELAKANG PARALLAX (3 Lapisan Seamless)
# ==============================================================================
class ParallaxBackground:
    """
    Mengatur efek gulir parallax 3 lapisan:
    1. Langit malam & bulan purnama (paling lambat)
    2. Siluet pohon beringin & bambu (kecepatan sedang)
    3. Lantai lintasan berumput (sejajar kecepatan rintangan)
    """

    def __init__(self, img_langit, img_pohon, img_lantai):
        self.__langit = img_langit
        self.__pohon = img_pohon
        self.__lantai = img_lantai

        self.__offset_langit = 0.0
        self.__offset_pohon = 0.0
        self.__offset_lantai = 0.0

    def update(self, kecepatan_dasar: float):
        """Memperbarui offset gulir masing-masing lapisan menggunakan modulo agar mulus."""
        self.__offset_langit = (self.__offset_langit + kecepatan_dasar * 0.15) % LEBAR_LAYAR
        self.__offset_pohon = (self.__offset_pohon + kecepatan_dasar * 0.45) % LEBAR_LAYAR
        self.__offset_lantai = (self.__offset_lantai + kecepatan_dasar * 1.0) % LEBAR_LAYAR

    def draw(self, surface):
        """Menggambar seluruh lapisan parallax berurutan dari belakang ke depan."""
        # Lapisan 1: Langit Malam (800x400)
        x_langit = -int(self.__offset_langit)
        surface.blit(self.__langit, (x_langit, 0))
        surface.blit(self.__langit, (x_langit + LEBAR_LAYAR, 0))

        # Lapisan 2: Pohon Beringin & Bambu (800x300, menyentuh tanah di y = 340)
        y_pohon = TANAH_Y - self.__pohon.get_height()
        x_pohon = -int(self.__offset_pohon)
        surface.blit(self.__pohon, (x_pohon, y_pohon))
        surface.blit(self.__pohon, (x_pohon + LEBAR_LAYAR, y_pohon))

        # Lapisan 3: Lantai Lintasan (800x60, tepat di y = 340)
        x_lantai = -int(self.__offset_lantai)
        surface.blit(self.__lantai, (x_lantai, TANAH_Y))
        surface.blit(self.__lantai, (x_lantai + LEBAR_LAYAR, TANAH_Y))