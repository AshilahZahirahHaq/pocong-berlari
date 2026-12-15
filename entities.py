"""
entities.py
Definisi kelas karakter utama (Pocong), hierarki Rintangan, dan hierarki Item.
Menerapkan pilar OOP: Encapsulation, Inheritance, dan Polymorphism (Method Overriding).
"""

import math
import pygame
from settings import GRAVITASI_DASAR, KECEPATAN_LOMPAT_DASAR, TANAH_Y

# ==============================================================================
# KARAKTER UTAMA: POCONG (Encapsulation & Inheritance dari pygame.sprite.Sprite)
# ==============================================================================
class Pocong(pygame.sprite.Sprite):
    """
    Kelas karakter utama pemain.
    Menerapkan Encapsulation pada atribut fisika dan status karakter menggunakan
    atribut private (__) serta metode Getter dan Setter.
    """

    def __init__(self, animasi_dict: dict, pos_x: int = 120):
        super().__init__()
        self.__animasi = animasi_dict
        self.__pos_x = pos_x
        self.__pos_y = float(TANAH_Y)

        # Atribut Private (Encapsulation) untuk fisika dan status
        self.__kecepatan_y = 0.0
        self.__gravitasi = GRAVITASI_DASAR
        self.__kecepatan_lompat = KECEPATAN_LOMPAT_DASAR
        self.__sedang_melompat = False
        self.__sedang_menunduk = False
        self.__punya_shield = False

        # Atribut animasi dan status kebal sementara setelah shield pecah
        self.__state_animasi = "idle"
        self.__indeks_frame = 0.0
        self.__timer_kebal = 0
        self.__animasi_mati_selesai = False

        # Inisialisasi sprite pertama
        self.image = self.__animasi["idle"][0]
        self.rect = self.image.get_rect(midbottom=(self.__pos_x, int(self.__pos_y)))

    # --------------------------------------------------------------------------
    # GETTER & SETTER (Implementasi Encapsulation)
    # --------------------------------------------------------------------------
    def get_kecepatan_y(self) -> float:
        return self.__kecepatan_y

    def set_kecepatan_y(self, nilai: float):
        self.__kecepatan_y = float(nilai)

    def get_gravitasi(self) -> float:
        return self.__gravitasi

    def set_gravitasi(self, nilai: float):
        if nilai > 0:
            self.__gravitasi = float(nilai)

    def get_status_lompat(self) -> bool:
        return self.__sedang_melompat

    def get_status_menunduk(self) -> bool:
        return self.__sedang_menunduk

    def has_shield(self) -> bool:
        return self.__punya_shield

    def set_shield(self, status: bool):
        self.__punya_shield = bool(status)

    def is_kebal(self) -> bool:
        return self.__timer_kebal > 0

    def is_animasi_mati_selesai(self) -> bool:
        return self.__animasi_mati_selesai

    def get_state_animasi(self) -> str:
        return self.__state_animasi

    # --------------------------------------------------------------------------
    # AKSI KARAKTER
    # --------------------------------------------------------------------------
    def reset(self):
        """Mengatur ulang seluruh status Pocong saat permainan dimulai kembali."""
        self.__pos_y = float(TANAH_Y)
        self.__kecepatan_y = 0.0
        self.__sedang_melompat = False
        self.__sedang_menunduk = False
        self.__punya_shield = False
        self.__timer_kebal = 0
        self.__animasi_mati_selesai = False
        self.__ganti_animasi("hop")

    def set_mode_menu(self):
        """Mengatur Pocong ke animasi diam (idle) untuk Start Menu."""
        self.__pos_y = float(TANAH_Y)
        self.__kecepatan_y = 0.0
        self.__sedang_melompat = False
        self.__sedang_menunduk = False
        self.__ganti_animasi("idle")

    def lompat(self) -> bool:
        """Membuat Pocong melompat jika sedang berada di tanah."""
        if not self.__sedang_melompat and self.__state_animasi != "die":
            self.__sedang_melompat = True
            self.__sedang_menunduk = False
            self.__kecepatan_y = self.__kecepatan_lompat
            self.__ganti_animasi("jump")
            return True
        return False

    def menunduk(self, aktif: bool):
        """Mengatur status menunduk saat tombol DOWN / S ditekan atau dilepas."""
        if self.__state_animasi == "die":
            return

        if aktif:
            if self.__sedang_melompat:
                # Percepat jatuh saat tombol bawah ditekan di udara
                if self.__kecepatan_y < 8.0:
                    self.__kecepatan_y += 1.2
            elif not self.__sedang_menunduk:
                self.__sedang_menunduk = True
                self.__ganti_animasi("duck_down")
        else:
            if self.__sedang_menunduk:
                self.__sedang_menunduk = False
                if not self.__sedang_melompat:
                    self.__ganti_animasi("duck_up")

    def terkena_hit_dengan_shield(self):
        """Mengaktifkan animasi 'hurt' dan kebal sementara saat Shield pecah."""
        self.__punya_shield = False
        self.__timer_kebal = 55  # Kebal ~0.9 detik agar tidak langsung terkena tabrakan ganda
        self.__ganti_animasi("hurt")

    def mati(self):
        """Memulai animasi 'die' ketika Pocong kalah."""
        self.__sedang_menunduk = False
        self.__animasi_mati_selesai = False
        self.__ganti_animasi("die")

    def __ganti_animasi(self, nama_animasi: str):
        """Mengganti state animasi dan mereset indeks frame."""
        if self.__state_animasi != nama_animasi:
            self.__state_animasi = nama_animasi
            self.__indeks_frame = 0.0

    # --------------------------------------------------------------------------
    # PEMBARUAN LOGIKA & ANIMASI
    # --------------------------------------------------------------------------
    def update(self, mode_menu: bool = False):
        """Memperbarui fisika gravitasi, posisi, hitbox dinamis, dan frame animasi."""
        if mode_menu:
            self.__perbarui_animasi(kecepatan_animasi=0.14, loop=True)
            self.rect = self.image.get_rect(midbottom=(self.__pos_x, TANAH_Y))
            return

        if self.__state_animasi == "die":
            # Pastikan Pocong jatuh ke tanah jika mati saat melompat
            if self.__pos_y < TANAH_Y:
                self.__kecepatan_y += self.__gravitasi
                self.__pos_y = min(float(TANAH_Y), self.__pos_y + self.__kecepatan_y)
            self.__perbarui_animasi(kecepatan_animasi=0.18, loop=False)
            self.rect = self.image.get_rect(midbottom=(self.__pos_x, int(self.__pos_y)))
            return

        # Hitung timer kebal setelah shield pecah
        if self.__timer_kebal > 0:
            self.__timer_kebal -= 1

        # Terapkan fisika gravitasi saat melompat
        if self.__sedang_melompat:
            self.__kecepatan_y += self.__gravitasi
            self.__pos_y += self.__kecepatan_y

            if self.__pos_y >= TANAH_Y:
                self.__pos_y = float(TANAH_Y)
                self.__kecepatan_y = 0.0
                self.__sedang_melompat = False
                if self.__sedang_menunduk:
                    self.__ganti_animasi("duck_down")
                else:
                    self.__ganti_animasi("hop")

        # Pilih kecepatan & transisi animasi sesuai state
        if self.__state_animasi == "hurt":
            selesai = self.__perbarui_animasi(kecepatan_animasi=0.22, loop=False)
            if selesai:
                if self.__sedang_melompat:
                    self.__ganti_animasi("jump")
                elif self.__sedang_menunduk:
                    self.__ganti_animasi("duck_hop")
                else:
                    self.__ganti_animasi("hop")
        elif self.__state_animasi == "duck_down":
            selesai = self.__perbarui_animasi(kecepatan_animasi=0.35, loop=False)
            if selesai:
                self.__ganti_animasi("duck_hop")
        elif self.__state_animasi == "duck_hop":
            self.__perbarui_animasi(kecepatan_animasi=0.22, loop=True)
        elif self.__state_animasi == "duck_up":
            selesai = self.__perbarui_animasi(kecepatan_animasi=0.35, loop=False)
            if selesai:
                self.__ganti_animasi("hop")
        elif self.__state_animasi == "jump":
            self.__perbarui_animasi(kecepatan_animasi=0.18, loop=False)
        else:  # "hop"
            self.__perbarui_animasi(kecepatan_animasi=0.24, loop=True)

        # Hitbox self.rect otomatis mengikuti ukuran frame (berdiri ~75px, menunduk ~40px)
        self.rect = self.image.get_rect(midbottom=(self.__pos_x, int(self.__pos_y)))

    def __perbarui_animasi(self, kecepatan_animasi: float, loop: bool) -> bool:
        """Menggerakkan indeks frame animasi. Mengembalikan True jika animasi non-loop selesai."""
        frames = self.__animasi[self.__state_animasi]
        self.__indeks_frame += kecepatan_animasi
        selesai = False

        if self.__indeks_frame >= len(frames):
            if loop:
                self.__indeks_frame = 0.0
            else:
                self.__indeks_frame = float(len(frames) - 1)
                selesai = True
                if self.__state_animasi == "die":
                    self.__animasi_mati_selesai = True

        self.image = frames[int(self.__indeks_frame)]
        return selesai


# ==============================================================================
# KELAS INDUK RINTANGAN (Inheritance & Encapsulation)
# ==============================================================================
class Rintangan(pygame.sprite.Sprite):
    """
    Kelas induk (Base Class) untuk seluruh rintangan di dalam game.
    Menyediakan atribut protected _kecepatan dan perilaku gerak horizontal dasar.
    """

    def __init__(self, frames: list, pos_x: int, bottom_y: int, kecepatan: float):
        super().__init__()
        self._frames = frames
        self._indeks_frame = 0.0
        self._kecepatan_animasi = 0.2
        self._kecepatan = float(kecepatan)  # Atribut protected (Encapsulation)
        self._bottom_y = bottom_y

        self.image = self._frames[0]
        self.rect = self.image.get_rect(bottomleft=(pos_x, bottom_y))

    # Getter dan Setter untuk atribut protected _kecepatan
    def get_kecepatan(self) -> float:
        return self._kecepatan

    def set_kecepatan(self, nilai: float):
        if nilai > 0:
            self._kecepatan = float(nilai)

    def _animasikan(self):
        """Memutar frame animasi rintangan secara berulang."""
        self._indeks_frame = (self._indeks_frame + self._kecepatan_animasi) % len(self._frames)
        posisi_lama = self.rect.bottomleft
        self.image = self._frames[int(self._indeks_frame)]
        self.rect = self.image.get_rect(bottomleft=posisi_lama)

    def update(self):
        """Metode dasar pergerakan ke kiri dan pembersihan saat keluar layar."""
        self.rect.x -= int(round(self._kecepatan))
        if self.rect.right < -40:
            self.kill()


# ==============================================================================
# KELAS TURUNAN RINTANGAN (Inheritance & Polymorphism - Method Overriding)
# ==============================================================================
class Kuburan(Rintangan):
    """Rintangan darat standar berupa makam dengan animasi tangan zombie."""

    def __init__(self, frames: list, pos_x: int, kecepatan: float):
        super().__init__(frames, pos_x, TANAH_Y, kecepatan)
        self._kecepatan_animasi = 0.25

    def update(self):
        """Override metode update(): menggerakkan makam sekaligus menganimasikan tangan."""
        self._animasikan()
        super().update()


class Tuyul(Rintangan):
    """Rintangan darat berukuran kecil dengan kecepatan gerak 1.3x lebih cepat."""

    def __init__(self, frames: list, pos_x: int, kecepatan_dasar: float):
        # Tuyul bergerak 1.3x lebih cepat dari kecepatan dasar lintasan
        super().__init__(frames, pos_x, TANAH_Y, kecepatan_dasar * 1.3)
        self._kecepatan_animasi = 0.28

    def set_kecepatan(self, nilai: float):
        """Override setter agar rasio kecepatan 1.3x tetap terjaga saat level naik."""
        if nilai > 0:
            self._kecepatan = float(nilai) * 1.3

    def update(self):
        """Override metode update(): berlari cepat di permukaan tanah."""
        self._animasikan()
        super().update()


class Kuyang(Rintangan):
    """
    Rintangan udara yang bergerak naik-turun menggunakan gelombang sinus (math.sin).
    Memiliki 2 variasi ketinggian: 'tinggi' (menghadang lompatan) dan 'rendah' (harus menunduk).
    """

    def __init__(self, frames: list, pos_x: int, kecepatan: float, variasi_tinggi: str = "rendah"):
        # Variasi ketinggian Kuyang:
        # - 'rendah': melayang sejajar kepala Pocong berdiri (wajib ditunduki!)
        # - 'tinggi': melayang lebih tinggi untuk menjebak lompatan terburu-buru
        pusat_y = 290 if variasi_tinggi == "rendah" else 245
        super().__init__(frames, pos_x, pusat_y, kecepatan)
        self.__variasi = variasi_tinggi
        self.__pusat_y = pusat_y
        self.__fase_sinus = 0.0
        self.__amplitudo = 7.0
        self._kecepatan_animasi = 0.22

    def get_variasi(self) -> str:
        return self.__variasi

    def update(self):
        """Override metode update(): bergerak ke kiri sambil berosilasi secara vertikal."""
        self._animasikan()
        self.__fase_sinus += 0.12
        offset_y = math.sin(self.__fase_sinus) * self.__amplitudo
        self.rect.bottom = int(self.__pusat_y + offset_y)
        super().update()


# ==============================================================================
# KELAS INDUK ITEM & TURUNANNYA (Inheritance & Polymorphism)
# ==============================================================================
class Item(pygame.sprite.Sprite):
    """Kelas induk untuk seluruh item collectible/power-up di lintasan."""

    def __init__(self, frames: list, pos_x: int, center_y: int, kecepatan: float):
        super().__init__()
        self._frames = frames
        self._indeks_frame = 0.0
        self._kecepatan_animasi = 0.22
        self._kecepatan = float(kecepatan)
        self._pusat_y = float(center_y)
        self._fase_melayang = 0.0

        self.image = self._frames[0]
        self.rect = self.image.get_rect(center=(pos_x, center_y))

    def get_kecepatan(self) -> float:
        return self._kecepatan

    def set_kecepatan(self, nilai: float):
        if nilai > 0:
            self._kecepatan = float(nilai)

    def _animasikan_dan_gerak(self, kecepatan_sinus: float, amplitudo: float):
        """Memutar animasi sprite sheet item, gerak melayang, dan scroll ke kiri."""
        self._indeks_frame = (self._indeks_frame + self._kecepatan_animasi) % len(self._frames)
        self.image = self._frames[int(self._indeks_frame)]

        self._fase_melayang += kecepatan_sinus
        self.rect.x -= int(round(self._kecepatan))
        self.rect.centery = int(self._pusat_y + math.sin(self._fase_melayang) * amplitudo)

        if self.rect.right < -40:
            self.kill()

    def update(self):
        self._animasikan_dan_gerak(0.08, 4.0)


class Sesajen(Item):
    """Item bonus yang memberikan tambahan +25 poin langsung saat diambil."""

    def __init__(self, frames: list, pos_x: int, center_y: int, kecepatan: float):
        super().__init__(frames, pos_x, center_y, kecepatan)
        self.__nilai_bonus = 25

    def get_nilai_bonus(self) -> int:
        return self.__nilai_bonus

    def update(self):
        """Override metode update(): animasi asap kemenyan mengepul lembut."""
        self._animasikan_dan_gerak(kecepatan_sinus=0.07, amplitudo=3.5)


class Jimat(Item):
    """Item pelindung (Shield) yang melindungi Pocong dari 1 kali tabrakan."""

    def __init__(self, frames: list, pos_x: int, center_y: int, kecepatan: float):
        super().__init__(frames, pos_x, center_y, kecepatan)
        self._kecepatan_animasi = 0.26

    def update(self):
        """Override metode update(): animasi kilau emas dengan efek melayang lebih dinamis."""
        self._animasikan_dan_gerak(kecepatan_sinus=0.12, amplitudo=6.0)