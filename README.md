Markdown
# 👻 Pocong Berlari

**Pocong Berlari** adalah game *endless runner* berbasis Python yang dibangun dengan konsep Pemrograman Berorientasi Objek (PBO). Pemain mengendalikan karakter pocong untuk melompati dan menghindari berbagai rintangan guna meraih skor tertinggi (*high score*).

## ✨ Fitur Utama
- **Arsitektur Modular (OOP):** Pemisahan logika entitas, pengaturan, dan manajemen permainan ke dalam modul terpisah.
- **Sistem High Score:** Menyimpan skor tertinggi pemain secara otomatis ke dalam file `highscore.json`.
- **Aset Visual & Audio:** Dilengkapi sprite karakter/rintangan (`assets/`) serta efek suara (`sfx/`).

## 📁 Struktur Proyek
```text
pocong-berlari/
├── assets/               # Aset gambar dan sprite game
├── sfx/                  # Efek suara (sound effects)
├── POCONG_BERLARI.py     # File utama untuk menjalankan game
├── entities.py           # Definisi kelas objek/karakter dalam game
├── managers.py           # Pengelola alur permainan, skor, dan rintangan
├── settings.py           # Konfigurasi layar, kecepatan, dan konstanta game
└── highscore.json        # Penyimpanan data skor tertinggi
```

## 🛠️ Prasyarat & Instalasi
Pastikan Python sudah terinstal (disarankan Python 3.10 atau versi terbaru).

Clone repository ini:

```text
Bash
git clone [https://github.com/AshilahZahirahHaq/pocong-berlari.git](https://github.com/AshilahZahirahHaq/pocong-berlari.git)
cd pocong-berlari
```

Instal library yang dibutuhkan (umumnya pygame):
```text
Bash
pip install pygame
```

## ▶️ Cara Menjalankan Game
Jalankan perintah berikut di terminal pada direktori utama proyek:
```text
Bash
python POCONG_BERLARI.py
```

## 🎮 Kontrol Permainan
```text
Spasi / Panah Atas: Melompat menghindari rintangan (sesuaikan dengan tombol di POCONG_BERLARI.py)
Esc / Tombol Close: Keluar dari permainan
```

## 📤 Mengunggah README.md ke GitHub
Setelah file README.md disimpan di dalam folder pocong-berlari, jalankan perintah berikut di terminal VS Code:

```text
Bash
git add README.md
git commit -m "Menambahkan README penjelasan dan cara instalasi game"
git push origin main
```
Jika Anda ingin bagian fitur, library, dan tombol kontrol pada README.md disesuaikan persis dengan isi kode Anda, silakan tempelkan isi file POCONG_BERLARI.py atau settings.py di sini agar saya bantu lengkapi.