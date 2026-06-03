# Robot Ring Sorter: Color Mission

## 1. Deskripsi Program
Robot Ring Sorter: Color Mission adalah game 2D yang dibuat dengan Python dan Pygame.
Pemain mengendalikan robot untuk mengambil ring berwarna dan memasukkannya ke dropzone yang sesuai.
Game ini juga menambahkan elemen resource management melalui baterai dan obstacle bergerak berupa PatrolBot.

## 2. Tujuan Game
Selesaikan semua ring ke dropzone warna yang benar sebelum waktu atau baterai habis.
Jika semua ring berhasil diselesaikan, pemain akan lanjut ke level berikutnya sampai menyelesaikan level terakhir.

## 3. Cara Install
Pastikan Python sudah terpasang, lalu install Pygame dengan perintah berikut:

```bash
pip install pygame
```

## 4. Cara Menjalankan Game
Buka terminal di folder proyek, lalu jalankan:

```bash
python main.py
```

## 5. Kontrol Game
- WASD / Arrow Keys: Gerakkan robot.
- SPACE: Ambil ring atau letakkan ring di dropzone.
- R: Mulai ulang permainan pada layar WIN atau GAME OVER.
- ESC: Kembali ke menu utama.

## 6. Fitur Program
- Menu awal dengan tombol Start Game, How to Play, dan Exit.
- Level system dengan tiga level dan peningkatan kesulitan.
- PatrolBot bergerak sebagai rintangan dengan waypoint patrol movement.
- Sistem baterai yang mengikuti sisa waktu permainan.
- Charging station untuk menambah waktu/baterai secara perlahan.
- Greedy Algorithm untuk merekomendasikan ring terdekat.
- Path guidance visual menuju ring atau dropzone.
- Collision detection antara robot, ring, dropzone, charging station, dan PatrolBot.
- Feedback skor dan pesan tampilan.
- End screen lengkap dengan statistik permainan.
- Background music loop untuk menu dan gameplay.
- Sound effect untuk pickup, correct, wrong, hit, win, game over, dan click.
- Sistem audio aman, sehingga game tetap berjalan walaupun beberapa file suara tidak tersedia.

## 7. Level dan Kesulitan
- Level 1: 90 detik, tanpa PatrolBot.
- Level 2: 75 detik, menggunakan 1 PatrolBot.
- Level 3: 60 detik, menggunakan 2 PatrolBot dengan tantangan lebih sulit.

## 8. Alur Permainan
1. Pemain memulai dari menu dan memilih Start Game.
2. Robot bergerak di dalam arena untuk mengambil ring berwarna.
3. Tekan SPACE untuk mengambil ring jika robot menyentuh ring.
4. Garis panduan menunjukkan target ring atau dropzone.
5. Bawa ring ke dropzone yang sesuai dan tekan SPACE untuk meletakkan.
6. Jika warna cocok, skor bertambah.
7. Jika warna salah, skor berkurang.
8. Hindari PatrolBot karena tabrakan akan mengurangi skor.
9. Isi baterai di charging station jika diperlukan.
10. Selesaikan semua ring sebelum waktu habis untuk naik level.
11. Selesaikan level 3 untuk mendapatkan layar YOU WIN.

## 9. Algoritma yang Digunakan
- Greedy Algorithm
- Path Guidance
- Collision Detection
- Color Matching Algorithm
- Scoring Algorithm
- Game State / Finite State Machine
- Patrol Movement
- Resource Management Battery
- Difficulty Scaling

## 10. Penjelasan Greedy Algorithm
Greedy Algorithm digunakan untuk memilih ring berikutnya yang direkomendasikan.
Algoritma ini mencari ring aktif, yaitu ring yang belum selesai dan tidak sedang dibawa, dengan jarak Euclidean paling dekat dari posisi robot.

### Pseudocode Greedy Algorithm
```text
function greedy_find_nearest_ring(rings, player_pos):
    nearest = None
    best_distance = infinity
    for each ring in rings:
        if ring.is_carried or ring.is_completed:
            continue
        distance = euclidean_distance(player_pos, ring.position)
        if distance < best_distance:
            best_distance = distance
            nearest = ring
    return nearest
```

## 11. Penjelasan Path Guidance
Path Guidance menggambar garis dari robot ke target saat ini.
Jika robot belum membawa ring, garis menunjuk ke ring terdekat.
Jika robot sedang membawa ring, garis menunjuk ke dropzone dengan warna yang cocok.

## 12. Penjelasan Collision Detection
Collision Detection menggunakan bounding rectangle (`pygame.Rect`) untuk memeriksa apakah dua objek saling bertabrakan atau bersentuhan.
Fungsi ini digunakan untuk mendeteksi interaksi antara robot, ring, dropzone, charging station, dan PatrolBot.

## 13. Penjelasan Color Matching
Color Matching memeriksa apakah warna ring sama dengan warna dropzone.
Jika cocok, ring dianggap selesai dan skor bertambah.
Jika tidak cocok, skor dikurangi.

### Pseudocode Color Matching
```text
function check_color_match(ring_color, zone_color):
    return ring_color == zone_color
```

## 14. Penjelasan Scoring Algorithm
Scoring Algorithm memberikan poin berdasarkan aksi pemain:
- +100 untuk ring yang dikirim ke dropzone benar.
- -50 untuk ring yang dimasukkan ke dropzone salah.
- -25 untuk tabrakan dengan PatrolBot.
- Bonus waktu ditambahkan ketika pemain menang di level terakhir.

## 15. Penjelasan Game State
Game State dikelola menggunakan finite state machine.
State yang digunakan:
- MENU
- HOW_TO_PLAY
- PLAYING
- WIN
- GAME_OVER

## 16. Penjelasan Patrol Movement
PatrolBot bergerak bolak-balik antara dua waypoint.
Algoritma ini menghitung arah menuju target waypoint, menggerakkan PatrolBot ke arah tersebut, lalu mengganti target ketika titik tujuan sudah tercapai.

### Pseudocode Patrol Movement
```text
function update_patrolbot(patrol, dt):
    target = patrol.current_target
    direction = normalize(target - patrol.position)
    patrol.position += direction * patrol.speed * dt
    if distance(patrol.position, target) < threshold:
        patrol.current_target = other_waypoint
```

## 17. Penjelasan Resource Management Battery
Sistem baterai membuat pemain harus menyelesaikan permainan sebelum baterai habis.
Baterai disinkronkan dengan sisa waktu permainan.
Ketika robot menyentuh charging station, waktu/baterai bertambah secara perlahan.
Jika baterai mencapai 0, permainan berakhir.

### Pseudocode Battery System
```text
if player touches charging station:
    add time based on recharge rate
sync battery percentage with remaining time
if battery <= 0:
    end game
```

## 18. Penjelasan Difficulty Scaling
Difficulty Scaling dilakukan dengan level system:
- Level 1: waktu lebih panjang dan tanpa PatrolBot.
- Level 2: waktu lebih pendek dan terdapat 1 PatrolBot.
- Level 3: waktu paling pendek dan terdapat 2 PatrolBot.

## 19. Penjelasan Class dan Fungsi Utama
- `Player`: Mengelola posisi robot, gerakan, dan ring yang sedang dibawa.
- `Ring`: Menyimpan informasi posisi, warna, dan status ring.
- `DropZone`: Area tujuan untuk ring berwarna.
- `PatrolBot`: Obstacle bergerak dengan waypoint patrol movement.
- `ChargingStation`: Area pengisian baterai.
- `Game`: Mengelola state game, loop utama, input, update, draw, sound, skor, level, dan baterai.
- `greedy_find_nearest_ring()`: Mencari ring aktif terdekat.
- `check_collision()`: Memeriksa tabrakan area.
- `check_color_match()`: Memeriksa kecocokan warna.
- `draw_text()`: Menggambar teks di layar.
- `find_sound_file()`: Mencari file suara di `assets/sounds/` dengan pencocokan case-insensitive dan ekstensi `.wav`, `.mp3`, atau `.ogg`.
- `load_sound_safe()`: Memuat efek suara secara aman tanpa membuat game crash jika file tidak ditemukan.
- `play_sound()`: Memainkan efek suara jika tersedia.
- `play_bgm()`: Memainkan background music secara loop saat menu dan gameplay.
- `stop_bgm()`: Menghentikan background music sebelum memainkan efek win/game over.

## 20. Audio dan Sound Effect
Background music menggunakan file `gamebacksound` dari folder `assets/sounds/` dan diputar berulang.

Sound effect yang digunakan:
- `pickup`: Suara saat robot mengambil ring.
- `correct`: Suara saat ring masuk dropzone yang benar.
- `Wrong`: Suara saat ring masuk dropzone yang salah.
- `hit`: Suara saat robot terkena PatrolBot.
- `win`: Suara saat game dimenangkan.
- `gameover`: Suara saat game over.
- `click`: Suara saat tombol menu diklik.

Volume audio:
- Background music: 0.35
- Sound effect: 0.75

## 21. Struktur File Project
- `main.py`: Kode utama game.
- `test_init.py`: File tes sederhana untuk memverifikasi konstanta layout dan perhitungan posisi.
- `README.md`: Dokumentasi utama project.
- `assets/sounds/`: Folder untuk menyimpan file suara game.
- `__pycache__/`: Folder cache otomatis dari Python.

## 22. Daftar Screenshot yang Disarankan
- Menu awal.
- Halaman How to Play.
- Gameplay level 1.
- Highlight ring terdekat.
- Robot mengambil ring.
- Robot membawa ring ke dropzone.
- Ring benar masuk dropzone.
- Ring salah dropzone.
- PatrolBot bergerak.
- Robot terkena PatrolBot.
- Battery berkurang.
- Charging station mengisi baterai.
- Level naik.
- YOU WIN.
- GAME OVER.
