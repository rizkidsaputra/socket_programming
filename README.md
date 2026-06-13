# Tugas Besar Jaringan Komputer - Socket Programming

Proyek ini berisi 3 program socket sederhana:

```text
Client -> Proxy Server -> Web Server
   |                         |
   +------ UDP QoS Ping -----+
```

## Isi Folder

```text
client.py       : client untuk test HTTP, cache, concurrent, UDP, dan 404
proxy.py        : proxy HTTP dengan cache sederhana
webserver.py    : web server TCP + echo server UDP
www/            : file HTML yang dilayani web server
tubes-jarkom.pdf: spesifikasi tugas
```

## Port Default

```text
Web Server HTTP : 8000
Web Server UDP  : 9000
Proxy Server    : 8080
```

## Cara Menjalankan

Buka 3 terminal di folder proyek ini.

Terminal 1:

```bash
python webserver.py
```

Terminal 2:

```bash
python proxy.py
```

Terminal 3:

```bash
python client.py
```

## Perintah Client Tanpa Menu

HTTP GET:

```bash
python client.py http /
python client.py http /about.html
```

Test cache:

```bash
python client.py cache /
```

Request pertama biasanya `MISS`, request kedua biasanya `HIT`.

Concurrent request:

```bash
python client.py concurrent
```

UDP QoS ping:

```bash
python client.py udp 10
```

Test 404:

```bash
python client.py http /file-tidak-ada.html
```

## Bagian Kode yang Mudah Dihapus Saat COTS

Di `client.py`:

- Hapus fungsi `test_cache()` jika cache tidak diminta.
- Hapus fungsi `test_concurrent()` jika multithreading client tidak diminta.
- Hapus fungsi `udp_ping()` jika UDP/QoS tidak diminta.
- Hapus menu nomor terkait di fungsi `menu()`.
- Hapus cabang command terkait di fungsi `main()`.

Di `proxy.py`:

- Hapus fungsi `get_cache()` dan `save_cache()` jika cache tidak diminta.
- Hapus blok `if method == "GET": ...` di `handle_client()` jika cache tidak diminta.
- Hapus penanganan `504` jika timeout tidak diminta.

Di `webserver.py`:

- Hapus fungsi `udp_server()` dan baris thread UDP di `main()` jika UDP tidak diminta.
- Hapus pengecekan method `GET` jika error `405` tidak diminta.
- Hapus pengecekan path traversal jika hanya diminta demo lokal sederhana.

## Alur Program

1. Client mengirim HTTP GET ke proxy port `8080`.
2. Proxy mengecek cache.
3. Jika cache HIT, proxy langsung membalas client.
4. Jika cache MISS, proxy meneruskan request ke web server port `8000`.
5. Web server membaca file dari folder `www`.
6. Response dikirim kembali ke proxy, lalu ke client.
7. Untuk UDP, client langsung mengirim ping ke web server port `9000`.

## Troubleshooting

Jika muncul `Connection refused`:

- Jalankan `webserver.py` dulu.
- Setelah itu jalankan `proxy.py`.
- Baru jalankan `client.py`.

Jika mendapat `404 Not Found`:

- Pastikan file ada di folder `www`.
- Contoh path benar: `/about.html`.

Jika UDP timeout:

- Pastikan `webserver.py` masih berjalan.
- Pastikan port UDP yang dipakai adalah `9000`.
