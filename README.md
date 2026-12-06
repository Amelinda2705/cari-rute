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

python manage.py migrate
python manage.py loaddata data/initial_data.json
python manage.py import_buildings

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
