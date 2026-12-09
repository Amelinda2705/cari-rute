<<<<<<< HEAD
# Cari Rute — Navigasi Kampus UI

**Cari Rute** adalah aplikasi web untuk membantu pengguna Universitas Indonesia (UI)
mencari rute antar gedung, termasuk perjalanan **jalan kaki**, **motor/mobil**, dan
**Bikun + jalan kaki**.

## Fitur

- Mencari rute **jalan kaki** antar dua gedung.
- Memberi dukungan perjalanan **motor atau mobil**, dengan leg **jalan kaki dari
  gedung ke jalan** dan **dari jalan ke gedung**.
- Memberdayakan perjalanan **Bikun + jalan kaki**:
  1. Jalan kaki dari gedung asal ke halte Bikun;
  2. Naik Bikun;
  3. Turun di halte sesuai jalur;
  4. Jalan kaki dari halte ke gedung tujuan.
- Menampilkan visualisasi peta:
  - garis **oranye**: jalur jalan kaki / leg jalan kaki;
  - garis **hijau**: jalur Bikun;
  - leg bikun mengikuti urutan jalur satu arah Bikun.

## Cara menggunakan

1. Buka aplikasi.
2. Pilih gedung asal dan gedung tujuan.
3. Pilih mode perjalanan:
   - **Jalan kaki**
   - **Motor / Mobil**
   - **Jalan + Bikun**
4. Tekan **Cari**.

## Mode perjalanan

### Jalan kaki

Rute langsung dari gedung asal ke gedung tujuan.

### Motor / mobil

Rute dari gedung asal → jalan → kendaraan → gedung tujuan, termasuk leg jalan kaki
dari gedung ke jalan dan dari jalan ke gedung.

### Jalan + Bikun

Rute multimodal lengkap:

1. Jalan kaki dari gedung asal ke halte Bikun.
2. Naik Bikun.
3. Turun di halte sesuai jalur.
4. Jalan kaki dari halte ke gedung tujuan.

## Informasi Bikun UI

Bikun UI memiliki dua jalur utama:

- **Merah**
- **Biru**

Kedua jalur umumnya dioperasikan sebagai **jalur satu arah** dan berputar mengelilingi
kampus, dimulai dari area Asrama dan kembali ke Asrama.

## Menjalankan aplikasi

Pastikan Python 3.11+ tersedia.

```bash
python -m venv venv
source venv/bin/activate
pip install django osmnx networkx

=======
<div align="center">

# Cari Rute

### Temukan jalanmu di sekitar kampus UI.

Sistem navigasi kampus Universitas Indonesia berbasis web yang mengintegrasikan perjalanan jalan kaki, kendaraan bermotor, dan Bus Kuning (Bikun).

[![Live Demo](https://img.shields.io/badge/LIVE_DEMO-Cari_Rute-FFDD00?style=for-the-badge&logoColor=black)](https://carirute.up.railway.app/)

<!-- link video YouTube. -->

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-092E20?style=flat-square&logo=django&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=flat-square&logo=javascript&logoColor=black)
![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-06B6D4?style=flat-square&logo=tailwindcss&logoColor=white)
![Leaflet](https://img.shields.io/badge/Leaflet-199900?style=flat-square&logo=leaflet&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white)
![Railway](https://img.shields.io/badge/Railway-131415?style=flat-square&logo=railway&logoColor=white)

<br>

<img src="docs/images/preview.png" width="100%" alt="Tampilan utama Cari Rute">

**[Jelajahi Kampus UI dengan Cari Rute](https://carirute.up.railway.app/)**

</div>

---

## Daftar Isi

- [Latar Belakang](#latar-belakang)
- [Keunikan dan Nilai Tambah](#keunikan-dan-nilai-tambah)
- [User Stories](#user-stories)
- [Fitur dan Demonstrasi](#fitur-dan-demonstrasi)
- [Arsitektur Sistem](#arsitektur-sistem)
- [Teknologi dan Implementasi](#teknologi-dan-implementasi)
- [Algoritma dan Logika Program](#algoritma-dan-logika-program)
- [Database dan Dataset](#database-dan-dataset)
- [Validasi dan Error Handling](#validasi-dan-error-handling)
- [Struktur Repository](#struktur-repository)
- [Pengujian](#pengujian)
- [Panduan Instalasi](#panduan-instalasi)
- [Keterbatasan](#keterbatasan)
- [Pengembangan Selanjutnya](#pengembangan-selanjutnya)
- [Tim Pengembang](#tim-pengembang)
- [Referensi](#referensi)

## Latar Belakang

Luasnya kawasan Universitas Indonesia, Kampus Depok, menjadi tantangan bagi mahasiswa, khususnya mahasiswa baru, dalam menentukan rute perjalanan antargedung.

Selain itu, keberadaan dua jalur Bus Kuning (Bikun), yaitu jalur Merah dan Biru, dapat menyulitkan mahasiswa dalam menentukan halte keberangkatan dan pemberhentian yang sesuai dengan tujuan.

Cari Rute hadir untuk menjawab permasalahan tersebut dengan mengintegrasikan navigasi jalan kaki, kendaraan bermotor, dan transportasi internal kampus dalam satu platform.

Melalui Cari Rute, pengguna diharapkan dapat merencanakan perjalanan dengan lebih mudah, mengurangi kebingungan dalam memilih jalur transportasi, serta memperoleh informasi jarak dan estimasi waktu perjalanan.

<!-- TODO: Tambahkan bukti permasalahan berdasarkan pengalaman langsung, observasi, atau wawancara yang benar-benar dilakukan kelompok. -->

## Keunikan dan Nilai Tambah

Berbeda dengan aplikasi navigasi umum, Cari Rute dirancang khusus untuk kebutuhan mobilitas di Universitas Indonesia, Kampus Depok.

Keunggulan yang ditawarkan meliputi:

- Integrasi jalur Bikun Merah (*Red Line) dan Biru (Blue Line*).
- Rekomendasi halte berdasarkan lokasi asal dan tujuan.
- Navigasi multimodal yang menggabungkan jalan kaki dan Bikun.
- Pemilihan perjalanan dengan mempertimbangkan jarak berjalan kaki dari halte turun ke tujuan dan estimasi waktu total.
- Estimasi biaya ojek pangkalan sebesar *Rp10.000 per perjalanan*; nilai ini masih berupa asumsi tetap, bukan tarif langsung dari penyedia layanan.
- Dataset yang berfokus pada gedung dan fasilitas UI.

## User Stories

| Sebagai | Saya ingin | Sehingga |
| --- | --- | --- |
| Mahasiswa baru | Mengetahui rute menuju gedung perkuliahan | Saya tidak tersesat di lingkungan kampus |
| Mahasiswa | Membandingkan jarak, waktu, dan biaya perjalanan | Saya dapat memilih moda transportasi yang sesuai |
| Pengguna Bikun | Mengetahui jalur serta halte keberangkatan dan pemberhentian | Saya dapat mencapai tujuan dengan lebih mudah |
| Pengunjung kampus | Menemukan lokasi fasilitas UI | Saya tidak harus mengenal seluruh kawasan kampus |

## Fitur dan Demonstrasi

Aplikasi dapat diakses melalui [Live Demo Cari Rute](https://carirute.up.railway.app/).

<!-- TODO: Tambahkan link video demonstrasi YouTube. -->

### Navigasi Jalan Kaki

Menentukan rute terpendek berdasarkan bobot jarak pada graph jalan kaki yang telah ditambah koneksi gedung, dilengkapi estimasi jarak dan waktu tempuh.

<p align="center">
  <img src="docs/images/walking.png" width="40%" alt="Navigasi jalan kaki">
</p>

### Navigasi Motor dan Mobil

Menentukan rute berdasarkan jaringan jalan kendaraan, dilengkapi estimasi waktu, jarak, serta biaya ojek pangkalan untuk moda motor. Keduanya memakai graph kendaraan yang sama, tetapi asumsi kecepatannya berbeda.

Perjalanan mencakup koneksi jalan kaki dari gedung ke node jalan kendaraan dan dari node jalan menuju gedung tujuan. Koneksi ini berupa garis langsung dengan jarak geografis, bukan pencarian rute trotoar tersendiri.

<table align="center">
  <tr><th>Motor</th><th>Mobil</th></tr>
  <tr>
    <td><img src="docs/images/motor.png" width="300" alt="Navigasi motor"></td>
    <td><img src="docs/images/car.png" width="300" alt="Navigasi mobil"></td>
  </tr>
</table>

### Navigasi Bikun

Mode *Halte ke halte* menentukan perjalanan antarhalte pada jalur yang sama, yaitu Red Line atau Blue Line, mengikuti urutan halte satu arah. Jika tujuan berada sebelum asal dalam urutan, rute berputar kembali ke awal jalur (wrap-around).

Hasil memuat jalur, daftar halte, estimasi waktu perjalanan, dan asumsi waktu tunggu. Perpindahan antarjalur belum didukung.

<p align="center">
  <img src="docs/images/bikun.png" width="40%" alt="Navigasi Bikun">
</p>

### Navigasi Multimodal

Mode *Jalan + Bikun* mengintegrasikan perjalanan jalan kaki dan Bikun berdasarkan gedung asal dan tujuan pengguna.

Perjalanan terdiri atas tiga tahap:

1. Berjalan kaki dari lokasi asal menuju halte keberangkatan.
2. Menggunakan Bikun menuju halte pemberhentian.
3. Berjalan kaki dari halte pemberhentian menuju lokasi tujuan.

Garis oranye menunjukkan jalan kaki, sedangkan garis biru atau merah menunjukkan jalur Bikun. Jika API tidak memberikan rekomendasi Bikun yang memenuhi kriteria efisiensi, frontend mencoba menampilkan alternatif jalan kaki.

<p align="center">
  <img src="docs/images/multimodal.png" width="40%" alt="Navigasi multimodal">
</p>

### Cara Menggunakan

1. Pilih gedung asal dan tujuan melalui kotak pencarian dengan daftar saran (custom combobox).
2. Pilih *Jalan kaki, **Motor, **Mobil, atau **Bikun*.
3. Untuk Bikun, pilih *Jalan + Bikun* atau *Halte ke halte*. Pada mode antarhalte, pilih halte asal dan tujuan; daftar tujuan dibatasi pada jalur asal.
4. Tekan *Cari rute* untuk melihat peta dan rincian perjalanan.

## Arsitektur Sistem

Cari Rute menggunakan arsitektur berbasis web yang terdiri atas tiga komponen utama:

- *Frontend:* menerima input pengguna, mengirim permintaan API, dan menampilkan rute pada peta.
- *Backend:* memvalidasi input, memproses data, dan menghitung rekomendasi perjalanan.
- *Data Layer:* SQLite menyimpan informasi gedung dan halte Bikun; GraphML menyimpan jaringan jalan.

### Diagram Arsitektur

mermaid
flowchart TD
    A[Pengguna] --> B[Frontend HTML dan JavaScript]
    B -->|HTTP Request| C[Django API]
    C --> D[Routing Engine]
    C --> E[(SQLite: Gedung dan Halte)]
    D --> E
    F[GraphML] -->|Dimuat dengan OSMnx| D
    D --> G[NetworkX: Pencarian Rute]
    G --> D
    D --> C
    C -->|JSON Response| B
    B --> H[Leaflet.js]
    I[Esri World Street Map] -->|Tile Peta| H
    H --> J[Visualisasi Peta]


## Teknologi dan Implementasi

### Backend

| Teknologi | Alasan Pemilihan dan Implementasi |
| --- | --- |
| Django | Mengelola backend, API JSON berbasis function views, dan integrasi database dalam struktur modular. |
| Django ORM | Mengakses dan mengelola data gedung serta halte tanpa menulis query SQL secara langsung. |
| SQLite | Menyimpan data lokasi secara terstruktur dan ringan. |
| OSMnx | Mengunduh/memuat jaringan OpenStreetMap, mencari node terdekat, dan menghitung jarak geografis. |
| NetworkX | Menghitung rute terpendek berdasarkan bobot jarak pada graph. |

### Frontend

| Teknologi | Alasan Pemilihan dan Implementasi |
| --- | --- |
| HTML dan Django Templates | Membangun struktur antarmuka aplikasi. |
| Tailwind CSS | Membangun antarmuka responsif; saat ini dimuat melalui Play CDN. |
| JavaScript | Mengelola interaksi pengguna dan komunikasi backend melalui Fetch API. |
| Leaflet.js | Menampilkan peta interaktif, marker lokasi, dan visualisasi rute. |
| Esri World Street Map | Menyediakan tile peta dasar; berbeda dari sumber graph routing yang berasal dari OpenStreetMap. |

### Deployment

Railway menjalankan aplikasi melalui Gunicorn. WhiteNoise melayani static files menggunakan penyimpanan CompressedManifestStaticFilesStorage pada konfigurasi STORAGES Django.

Konfigurasi build dan start tersedia di [railway.toml](railway.toml). [WSGI](cari_rute/wsgi.py) juga memiliki bootstrap database saat berjalan di Railway. Untuk produksi, atur SECRET_KEY yang aman, ALLOWED_HOSTS, dan DJANGO_SETTINGS_MODULE=cari_rute.settings_production. Jika membutuhkan SQLite persisten, gunakan volume dan arahkan DB_PATH ke lokasi volume tersebut.

### Referensi Implementasi

- [Model Database](buildings/models.py)
- [Routing Engine](routing/services.py)
- [Routing API](routing/views.py)
- [Frontend Template](frontend/templates/frontend/index.html)
- [Frontend API Integration](frontend/static/frontend/api.js)
- [Map Visualization](frontend/static/frontend/map.js)
- [Application Logic](frontend/static/frontend/app.js)

### Endpoint API

| Endpoint GET | Fungsi |
| --- | --- |
| /api/buildings | Daftar gedung dan fasilitas. |
| /api/routing/bikun-stops/ | Daftar halte beserta jalur dan urutannya. |
| /api/routing/building-route/?from=ASRAMA&to=FIB&mode=walking | Rute antargedung; mode menerima walking, motor, atau car. |
| /api/routing/bikun-trip/?start_id=21&end_id=7 | Perjalanan antarhalte; geometry=0 dapat ditambahkan untuk menghilangkan geometri dari respons. |
| /api/routing/multimodal-route/?from=ASRAMA&to=FIB | Rekomendasi perjalanan jalan kaki dan Bikun. |

Parameter from dan to menggunakan kode gedung, sedangkan start_id dan end_id menggunakan ID halte dari database.

## Algoritma dan Logika Program

### 1. Shortest Path

Jaringan jalan direpresentasikan sebagai weighted graph, dengan titik jalan sebagai node, segmen jalan sebagai edge, dan panjang jalan dalam meter sebagai weight.

Pencarian rute menggunakan nx.shortest_path dengan bobot length. Method default NetworkX untuk pencarian berbobot ini adalah Dijkstra.

python
path = nx.shortest_path(
    G,
    from_node,
    to_node,
    weight="length"
)


Hasil pencarian dikonversi menjadi koordinat geografis, mengikuti geometri edge jika tersedia, untuk divisualisasikan pada peta.

Graph jalan kaki ditambah *node virtual gedung* yang terhubung ke node jalan dalam radius 120 meter, atau node terdekat jika tidak ada kandidat. Gedung yang berdekatan juga diberi koneksi langsung dengan ambang 100 meter untuk fakultas sama dan 80 meter untuk fakultas berbeda. Koneksi ini merupakan pendekatan, bukan verifikasi akses fisik antargedung.

Graph kendaraan dilengkapi edge service dan unclassified dari graph jalan kaki yang memenuhi filter kode. Graph Bikun dibentuk dari graph jalan kaki tak berarah yang difilter ke jenis jalan yang dapat dilalui kendaraan; urutan perjalanan bus tetap ditentukan oleh urutan halte.

### 2. Estimasi Waktu dan Biaya Perjalanan

Estimasi waktu dihitung berdasarkan jarak perjalanan dan asumsi kecepatan rata-rata setiap moda transportasi.

$$t = \frac{d}{v} \times 60$$

Keterangan:

- $t$ = estimasi waktu perjalanan dalam menit.
- $d$ = jarak perjalanan dalam kilometer.
- $v$ = kecepatan rata-rata dalam km/jam.

| Moda | Kecepatan Rata-rata |
| --- | --- |
| Jalan kaki | 4 km/jam |
| Motor | 25 km/jam |
| Mobil | 20 km/jam |
| Bikun | 20 km/jam |

Waktu tunggu Bikun diasumsikan *5 menit. Total waktu multimodal adalah waktu jalan kaki awal + waktu tunggu + waktu di bus + waktu jalan kaki akhir. Tarif opang adalah nilai tetap **Rp10.000*, tidak dihitung berdasarkan jarak.

### 3. Bikun Routing

find_bikun_trip menerima dua halte berbeda pada jalur yang sama, mengurutkannya berdasarkan field order, lalu mengambil urutan perjalanan satu arah termasuk wrap-around bila diperlukan.

Jarak dan geometri dihitung per pasangan halte berurutan pada graph Bikun. Waktu perjalanan diperoleh dari jarak tersebut dan asumsi kecepatan Bikun, kemudian ditambah waktu tunggu.

### 4. Multimodal Routing

Sistem mengevaluasi kombinasi perjalanan melalui tahapan:

1. Menghitung rute jalan kaki dari gedung asal dan gedung tujuan ke seluruh halte yang dapat dijangkau.
2. Membentuk kandidat pasangan halte berbeda pada jalur yang sama.
3. Menentukan jarak jalan kaki dari halte turun ke gedung tujuan yang paling kecil.
4. Menyaring kandidat dengan jarak jalan kaki akhir maksimal *50 meter lebih jauh* dari nilai minimum tersebut.
5. Memilih kandidat dengan *total waktu paling singkat* dari hasil penyaringan, termasuk waktu tunggu.
6. Membandingkannya dengan perjalanan jalan kaki langsung. Bikun tidak direkomendasikan jika jarak jalan kaki langsung ≤400 meter atau waktu Bikun melebihi dua kali waktu jalan kaki ditambah 5 menit.
7. Mengembalikan rincian dan geometri kandidat terpilih, atau status 404 jika tidak ada rekomendasi yang memenuhi kriteria.

Dengan demikian, rekomendasi ini *bukan optimasi waktu minimum global* atas semua kandidat: kedekatan halte turun ke tujuan diprioritaskan terlebih dahulu. Ambang efisiensi juga tidak menjamin Bikun selalu lebih cepat daripada jalan kaki.

mermaid
flowchart TD
    A[Gedung Asal dan Tujuan] --> B[Hitung Rute Jalan Kaki ke Halte]
    B --> C[Bentuk Pasangan Halte Valid pada Jalur Sama]
    C --> D[Saring Berdasarkan Jarak Jalan Kaki Akhir]
    D --> E[Pilih Total Waktu Terpendek dari Hasil Penyaringan]
    E --> F{Memenuhi Kriteria Efisiensi?}
    F -->|Ya| G[Kembalikan Rekomendasi dan Geometri]
    F -->|Tidak| H[API 404]
    H --> I[Frontend Mencoba Alternatif Jalan Kaki]
    G --> J[Visualisasi pada Peta]


*Implementasi:* [routing/services.py](routing/services.py)

## Database dan Dataset

Cari Rute menggunakan SQLite untuk menyimpan data lokasi dan GraphML untuk menyimpan jaringan jalan kampus.

### Model Database

| Model | Fungsi |
| --- | --- |
| Building | Menyimpan kode unik, nama, fakultas, koordinat, walk_node_id, dan drive_node_id. |
| BikunStop | Menyimpan nama halte, jalur, urutan, koordinat, dan node_id. |

### Dataset

Jumlah berikut dihitung dari fixture dan file GraphML yang tersimpan di repository.

| Data | Jumlah | Sumber File |
| --- | --- | --- |
| Gedung dan fasilitas kampus | 69 | data/initial_data.json, data/buildings.csv |
| Halte Red Line (Merah) | 19 entri | data/initial_data.json |
| Halte Blue Line (Biru) | 18 entri | data/initial_data.json |
| Walking Graph | 7.643 node; 19.086 edge | data/ui_walk.graphml |
| Driving Graph | 5.047 node; 11.789 edge | data/ui_drive.graphml |

Total terdapat *37 entri halte*. Halte pada jalur berbeda dicatat sebagai entri tersendiri meskipun memiliki nama yang sama. Jumlah edge mengikuti representasi graph di file, termasuk edge berarah/paralel.

Saat aplikasi berjalan, graph kendaraan dilengkapi jalan tambahan menjadi *6.246 node dan 14.135 edge* untuk dataset ini. Graph jalan kaki juga ditambah node virtual dan koneksi gedung. Karena itu, jumlah graph saat runtime berbeda dari jumlah pada file asli.

data/halte_bikun_data.csv dan data/bikun_routes.geojson juga tersedia sebagai data pendukung. Routing saat ini menggunakan model database dan GraphML, bukan membaca GeoJSON Bikun tersebut sebagai sumber rute.

### Integrasi Database dan Graph

Pencarian node terdekat menggunakan ox.distance.nearest_nodes. Untuk motor dan mobil, node dihitung kembali pada graph kendaraan yang telah dilengkapi. Untuk jalan kaki antargedung, routing menggunakan node virtual gedung; koneksi ke halte memakai node halte pada graph jalan kaki.

### Sumber Data

- OpenStreetMap: sumber jaringan jalan yang diolah melalui OSMnx.
- Informasi jalur dan halte Bikun: mengacu pada [situs Bikun UI](https://bikun.ui.ac.id/).
- Esri World Street Map: penyedia tile peta dasar di antarmuka.


*Implementasi:* [buildings/models.py](buildings/models.py)

## Validasi dan Error Handling

| Kondisi | Penanganan Saat Ini |
| --- | --- |
| Lokasi asal atau tujuan kosong | Frontend meminta pilihan dari daftar; API mengembalikan 400 jika parameter wajib tidak dikirim. |
| Asal dan tujuan gedung sama | Ditolak oleh frontend; belum merupakan validasi khusus pada seluruh endpoint backend. |
| Gedung atau halte tidak ditemukan | API mengembalikan 404. |
| Moda transportasi tidak valid | API rute gedung mengembalikan 400. |
| Node gedung tidak tersedia saat pencarian rute | ValueError pada blok pencarian rute gedung ditangani sebagai 400. |
| Halte sama atau berbeda jalur | API perjalanan Bikun mengembalikan 404; frontend membatasi pilihan tujuan pada jalur asal. |
| Tidak ada rekomendasi Bikun yang memenuhi kriteria | API multimodal mengembalikan 404; frontend mencoba alternatif jalan kaki. |
| Tidak ada jalur pada perhitungan multimodal | NetworkXNoPath ditangani dengan respons 404. |
| Koneksi ke server gagal | Frontend menampilkan pesan kegagalan koneksi. |

Pesan error API yang dikenali diterjemahkan ke bahasa Indonesia pada frontend. Penanganan belum menyeluruh: ID halte nonnumerik dan NetworkXNoPath pada endpoint tertentu masih berpotensi menghasilkan error server, bukan respons validasi terstruktur.

*Implementasi:* [Backend Validation](routing/views.py), [Routing Services](routing/services.py), dan [Frontend Error Handling](frontend/static/frontend/api.js).

## Struktur Repository

text
cari-rute/
├── cari_rute/                   # Settings, URL utama, ASGI, dan WSGI
│   └── settings_production.py   # Konfigurasi Railway dan WhiteNoise
├── buildings/                   # Model gedung/halte dan API daftar gedung
│   ├── management/commands/
│   │   └── import_buildings.py  # Impor/perbarui gedung dari CSV
│   └── migrations/             # Riwayat skema database
├── routing/                     # Routing engine, API, dan smoke tests
├── frontend/
│   ├── static/frontend/         # app.js, api.js, map.js, favicon.svg
│   └── templates/frontend/     # index.html
├── data/                        # Fixture, CSV, GraphML, GeoJSON pendukung
├── scripts/                     # Unduh graph dan pengolahan data Bikun
├── docs/
│   └── images/                 # Dokumentasi visual aplikasi
├── manage.py                    # Django management utility
├── railway.toml                 # Build, start, dan healthcheck deployment
├── requirements.txt             # Dependensi Python
├── .gitignore                   # Pengecualian file dari Git
└── README.md                    # Dokumentasi proyek


Pemisahan modul dilakukan berdasarkan tanggung jawab masing-masing komponen untuk meningkatkan modularitas, keterbacaan, dan kemudahan pemeliharaan program. db.sqlite3, virtual environment, dan hasil collectstatic merupakan file lokal/generated, bukan dataset utama yang disimpan di Git.

## Pengujian

Verifikasi lokal pada *9 Desember 2026* meliputi:

- python manage.py check: tidak menemukan masalah konfigurasi.
- python manage.py test: *3 smoke tests lulus*. Tes ini hanya memastikan graph termuat dan helper routing dapat dipanggil, bukan pengujian menyeluruh seluruh fitur.
- Pemeriksaan tambahan menggunakan Django Test Client dengan database SQLite *in-memory: migrasi, pemuatan fixture, impor CSV, dan **14 skenario request* berhasil sesuai status yang diharapkan. Pemeriksaan tambahan ini dijalankan terpisah dan belum menjadi bagian dari test suite repository.

| Skenario Pengujian | Hasil Aktual | Status |
| --- | --- | --- |
| Halaman utama dan daftar gedung | HTTP 200. | Lulus, Test Client |
| Pencarian rute jalan kaki | HTTP 200 dan geometri rute tersedia. | Lulus, Test Client |
| Pencarian rute motor | HTTP 200, geometri tersedia, biaya Rp10.000. | Lulus, Test Client |
| Pencarian rute mobil | HTTP 200 dan geometri rute tersedia. | Lulus, Test Client |
| Daftar halte dan perjalanan antarhalte | HTTP 200 dan geometri perjalanan tersedia. | Lulus, Test Client |
| Navigasi multimodal | HTTP 200 dan geometri Bikun tersedia untuk ASRAMA → FIB. | Lulus, Test Client |
| Parameter asal/tujuan kosong | HTTP 400. | Lulus, Test Client |
| Gedung/halte tidak ditemukan | HTTP 404. | Lulus, Test Client |
| Moda tidak valid | HTTP 400. | Lulus, Test Client |
| Halte asal dan tujuan sama | HTTP 404. | Lulus, Test Client |
| Rekomendasi Bikun untuk rute dekat | HTTP 404 untuk REKTORAT → PERPUSPUSAT. | Lulus, Test Client |
| Interaksi frontend dan responsivitas | Perlu pemeriksaan browser untuk versi UI final. | Belum diverifikasi ulang pada pemeriksaan ini |
| Deployment Railway | Tersedia tautan live; pemeriksaan lokal bukan jaminan kondisi deployment terbaru. | Perlu pengecekan live final |

*Catatan environment:* pemeriksaan di atas memakai Python *3.14.6* dan Django *6.1.3* yang sudah terpasang secara lokal. Sementara itu, requirements.txt mendeklarasikan Django>=5.1,<6.0. Jadi, hasil ini *belum memverifikasi instalasi dependensi dari fresh clone* sesuai requirements; versi environment perlu diselaraskan dan diuji ulang sebelum penyerahan final.

## Panduan Instalasi

Cari Rute dapat langsung digunakan melalui [website resmi](https://carirute.up.railway.app/).

Untuk menjalankan aplikasi secara lokal, gunakan *Python 3.11 atau lebih baru* yang kompatibel dengan dependensi. Python 3.12 disarankan sebagai pilihan konservatif untuk rentang Django 5.x yang dideklarasikan. Langkah berikut mengikuti konfigurasi repository; instalasi penuh pada environment baru belum diverifikasi pada pemeriksaan ini.

### 1. Clone Repository

bash
git clone https://github.com/Amelinda2705/cari-rute.git
cd cari-rute


### 2. Buat Virtual Environment

bash
python3 -m venv .venv


Aktivasi pada macOS/Linux:

bash
source .venv/bin/activate


Aktivasi pada Windows Command Prompt:

bat
.venv\Scripts\activate.bat


Aktivasi pada Windows PowerShell:

powershell
.\.venv\Scripts\Activate.ps1


### 3. Instalasi Dependensi

bash
python -m pip install -r requirements.txt


Dependensi meliputi Django, OSMnx beserta dukungan nearest neighbors, NetworkX, Gunicorn, dan WhiteNoise. Gunicorn dipakai untuk deployment Linux di Railway, bukan untuk menjalankan development server di Windows.

### 4. Persiapan Database

Pada instalasi baru, jalankan migrasi, muat fixture awal, lalu sinkronkan data gedung dari CSV:

bash
>>>>>>> 2af1e15 (update readme)
python manage.py migrate
python manage.py loaddata data/initial_data.json
python manage.py import_buildings

<<<<<<< HEAD
python manage.py runserver
```

Jika graph belum tersedia:

```bash
python scripts/download_graph.py
```

## API

Aplikasi menyediakan API routing:

- `GET /api/buildings`
- `GET /api/routing/bikun-stops/`
- `GET /api/routing/bikun-trip/?start_id=&end_id=`
- `GET /api/routing/building-route/?from=&to=&mode=`
- `GET /api/routing/multimodal-route/?from=&to=`

## Deploy

Untuk deployment gratis, aplikasi ini direkomendasikan menggunakan **Render Free Tier**.

Tahapan singkat:

1. Buat web service di Render dari repository.
2. Runtime: **Python**.
3. Build command:

```bash
pip install -r requirements.txt && python manage.py collectstatic --noinput
```

4. Start command:

```bash
gunicorn cari_rute.wsgi:application --bind 0.0.0.0:$PORT
```

5. Set environment variable:

```env
DJANGO_SETTINGS_MODULE=cari_rute.settings_production
```

Render akan membuat secret `SECRET_KEY` secara otomatis.

Catatan:

- Free plan Render dapat membuat service **sleep** jika tidak ada traffic.
- Static files di‑handle dengan **WhiteNoise**.
- Database saat ini masih menggunakan SQLite; untuk persistence ekstra bisa memakai **Render Free Postgres**.
=======

Fixture memuat gedung dan halte beserta ID node. Impor CSV memperbarui data gedung tanpa mengosongkan ID node tersimpan jika kolom node tidak tersedia di CSV. Jangan memuat ulang fixture sembarangan pada database berisi perubahan pengguna karena data dengan primary key sama dapat tertimpa.

File data/ui_walk.graphml dan data/ui_drive.graphml sudah tersedia di repository. Jalankan seluruh perintah dari direktori yang berisi manage.py, karena routing membaca GraphML melalui path relatif.

scripts/download_graph.py dapat mengunduh ulang graph dari OpenStreetMap, tetapi *bukan langkah wajib instalasi*. Script ini menimpa file GraphML; perubahan graph perlu diikuti pemeriksaan kecocokan ID node gedung/halte.

### 5. Jalankan Aplikasi

bash
python manage.py runserver


Buka http://127.0.0.1:8000/ melalui browser. Konfigurasi development tidak memerlukan environment variable tambahan. Koneksi internet tetap diperlukan untuk CDN Tailwind/Leaflet, font eksternal, dan tile peta.

### 6. Jalankan Pemeriksaan

bash
python manage.py check
python manage.py test


Pada development dengan DEBUG=True, Django melayani static files aplikasi. Untuk produksi, gunakan cari_rute.settings_production dan jalankan collectstatic; konfigurasi build Railway sudah memuat langkah tersebut.

## Keterbatasan

- Cakupan navigasi ditujukan untuk kampus UI Depok; graph yang diunduh mencakup area sekitar titik pusat kampus dengan jarak 2.500 meter.
- Estimasi waktu, waktu tunggu Bikun, dan tarif opang menggunakan asumsi tetap, bukan data layanan real-time.
- Motor dan mobil berbagi graph kendaraan; pembatasan akses khusus setiap moda belum dimodelkan secara terpisah.
- Belum mendukung informasi lalu lintas, pelacakan posisi Bikun, jadwal kedatangan, atau perpindahan antarjalur secara langsung.
- Koneksi virtual antargedung dan koneksi langsung gedung–jalan adalah pendekatan geometris, belum memverifikasi pintu masuk, pagar, atau akses pejalan kaki sebenarnya.
- Akurasi rute bergantung pada kelengkapan OpenStreetMap serta ketepatan koordinat dan urutan halte.
- Kriteria efisiensi multimodal merupakan heuristik, bukan jaminan rute paling cepat secara global.
- Sebagian validasi backend dan kasus tidak ada jalur masih perlu dilengkapi; cakupan automated tests juga masih terbatas.
- Frontend bergantung pada CDN dan penyedia tile eksternal; Tailwind Play CDN belum diganti dengan build CSS produksi.
- SQLite pada filesystem sementara Railway dapat hilang saat redeploy jika tidak menggunakan volume. Fixture dapat dimuat kembali, tetapi perubahan data pengguna tidak otomatis tersimpan permanen.

## Pengembangan Selanjutnya

- [ ] Integrasi GPS pengguna.
- [ ] Pelacakan posisi Bikun secara real-time.
- [ ] Integrasi jadwal kedatangan Bikun.
- [ ] Dukungan perpindahan antarjalur Bikun.
- [ ] Penyajian beberapa alternatif perjalanan dan perbandingan antarmoda dalam satu tampilan.
- [ ] Navigasi turn-by-turn.
- [ ] Verifikasi akses gedung dan pemisahan pembatasan jalan motor/mobil.
- [ ] Perluasan validasi input, pengujian integrasi, dan pengujian frontend.
- [ ] Penyelarasan versi dependensi dan verifikasi instalasi dari fresh clone.
- [ ] Build Tailwind CSS untuk produksi dan penyimpanan database persisten.

## Tim Pengembang

Cari Rute dikembangkan sebagai proyek Tugas Kelompok mata kuliah Dasar-Dasar Pemrograman 1, Fakultas Ilmu Komputer, Universitas Indonesia.

| Nama | GitHub | Kontribusi |
| --- | --- | --- |
| Amelinda | Profil GitHub | Deskripsi kontribusi |
| Satrio Panji Wicaksono | Profil GitHub | Deskripsi kontribusi |
| Bima Ibnu Anarghya | Profil GitHub | Deskripsi kontribusi |

## Referensi

- [OpenStreetMap](https://www.openstreetmap.org/)
- [OSMnx Documentation](https://osmnx.readthedocs.io/)
- [NetworkX Documentation](https://networkx.org/)
- [Django Documentation](https://docs.djangoproject.com/)
- [Leaflet.js](https://leafletjs.com/)
- [Esri World Street Map](https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer)
- [Tailwind CSS](https://tailwindcss.com/)
- [Bus Kuning Universitas Indonesia](https://bikun.ui.ac.id/)
- [NavUS — National University of Singapore](https://github.com/alvintan01/NavUS)

---

<div align="center">

### Cari Rute

*Dari kampus, untuk kita.*

[Live Demo](https://carirute.up.railway.app/)

Developed for Universitas Indonesia.

</div>
>>>>>>> 2af1e15 (update readme)
