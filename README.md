# Tugas Besar Jaringan Komputer - Socket Programming

Proyek ini berisi 3 program socket sederhana:

```text
Client -> Proxy Server -> Web Server

HTTP/TCP dan UDP QoS sama-sama lewat proxy.
```

## Isi Folder

```text
client.py       : client untuk test HTTP, cache, concurrent, UDP, dan 404
proxy.py        : proxy HTTP dengan cache sederhana
webserver.py    : web server TCP + echo server UDP
HTML/           : file HTML yang dilayani web server
```

## Port Default

```text
Web Server HTTP : 8000
Web Server UDP  : 9000
Proxy Server    : 8080
Proxy UDP       : 9001
```

## Cara Menjalankan

Buka 3 terminal di folder proyek ini.

Jika memakai 3 device berbeda, atur IP seperti ini:

```python
# client.py
PROXY_HOST = "IP_PROXY"
UDP_PROXY_HOST = PROXY_HOST

# proxy.py
WEB_HOST = "IP_WEB_SERVER"
```

`UDP_PROXY_HOST` di client mengarah ke proxy karena paket UDP QoS wajib lewat proxy. Port UDP proxy memakai `9001`, lalu proxy meneruskan ke UDP web server port `9000`.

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
python client.py http /qos.html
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

Output UDP menampilkan `Sent`, `Received`, `Loss`, `RTT min/avg/max`, `Jitter`, dan `Throughput`.

Test 404:

```bash
python client.py http /file-tidak-ada.html
```

## Alur Program

1. Client mengirim HTTP GET ke proxy port `8080`.
2. Proxy mengecek cache.
3. Jika cache HIT, proxy langsung membalas client.
4. Jika cache MISS, proxy meneruskan request ke web server port `8000`.
5. Web server membaca file dari folder `HTML`.
6. Response dikirim kembali ke proxy, lalu ke client.
7. Untuk UDP, client mengirim ping ke proxy port `9001`.
8. Proxy meneruskan UDP ping ke web server port `9000`.
9. Web server mengirim echo ke proxy, lalu proxy mengirim balik ke client.

## Troubleshooting

Jika muncul `Connection refused`:

- Jalankan `webserver.py` dulu.
- Setelah itu jalankan `proxy.py`.
- Baru jalankan `client.py`.

Jika mendapat `404 Not Found`:

- Pastikan file ada di folder `HTML`.
- Contoh path benar: `/qos.html`, `/osi.html`, atau `/implementation.html`.

Jika UDP timeout:

- Pastikan `webserver.py` masih berjalan.
- Pastikan client mengirim UDP ke proxy port `9001`.
- Pastikan proxy meneruskan UDP ke web server port `9000`.
