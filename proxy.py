"""
PROXY SERVER
- TCP 8080: menerima request dari client
- Forward ke web server TCP 8000
- Cache response GET 200 OK selama CACHE_TTL detik
- UDP 9001: meneruskan ping QoS dari client ke web server UDP 9000
"""

import socket
import threading
import time
from datetime import datetime, timezone


HOST = "0.0.0.0"
PROXY_PORT = 8080
PROXY_UDP_PORT = 9001
WEB_HOST = "172.20.10.10"
WEB_PORT = 8000
WEB_UDP_PORT = 9000
BUFFER = 4096
TIMEOUT = 10
CACHE_TTL = 60

cache = {}
cache_lock = threading.Lock()


def make_error(status, message):
    body = f"<h1>{status}</h1><p>{message}</p>".encode()
    date = datetime.now(timezone.utc).strftime("%a, %d %b %Y %H:%M:%S GMT")
    header = (
        f"HTTP/1.1 {status}\r\n"
        f"Date: {date}\r\n"
        "Content-Type: text/html\r\n"
        f"Content-Length: {len(body)}\r\n"
        "Connection: close\r\n"
        "\r\n"
    )
    return header.encode() + body


def read_request(conn):
    data = b""
    conn.settimeout(5)
    while b"\r\n\r\n" not in data:
        chunk = conn.recv(BUFFER)
        if not chunk:
            break
        data += chunk
    return data


def parse_request(request):
    line = request.decode(errors="ignore").splitlines()[0]
    parts = line.split()
    method = parts[0] if len(parts) > 0 else ""
    path = parts[1] if len(parts) > 1 else "/"
    return method, path


def get_cache(path):
    with cache_lock:
        item = cache.get(path)
        if item is None:
            return None

        response, saved_time = item
        if time.time() - saved_time <= CACHE_TTL:
            return response

        del cache[path]
        return None


def save_cache(path, response):
    with cache_lock:
        cache[path] = (response, time.time())


def forward_to_webserver(request):
    web = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    web.settimeout(TIMEOUT)
    web.connect((WEB_HOST, WEB_PORT))
    web.sendall(request)

    response = b""
    while True:
        data = web.recv(BUFFER)
        if not data:
            break
        response += data

    web.close()
    return response


def handle_client(conn, addr):
    try:
        request = read_request(conn)
        if not request:
            return

        method, path = parse_request(request)
        print(f"[PROXY] {addr} {method} {path}")

        if method == "GET":
            cached_response = get_cache(path)
            if cached_response is not None:
                print("[CACHE] HIT")
                conn.sendall(cached_response)
                return
            print("[CACHE] MISS")

        try:
            response = forward_to_webserver(request)
        except socket.timeout:
            conn.sendall(make_error("504 Gateway Timeout", "Web server terlalu lama merespons."))
            return
        except OSError:
            conn.sendall(make_error("502 Bad Gateway", "Proxy gagal terhubung ke web server."))
            return

        if method == "GET" and response.startswith(b"HTTP/1.1 200"):
            save_cache(path, response)

        conn.sendall(response)

    except Exception as error:
        print("[PROXY ERROR]", error)
        conn.sendall(make_error("500 Internal Server Error", "Terjadi error pada proxy."))
    finally:
        conn.close()


def udp_proxy():
    # Proxy UDP hanya bertugas sebagai relay:
    # Client -> Proxy -> Web Server -> Proxy -> Client.
    # Tidak ada cache untuk UDP karena UDP dipakai untuk pengukuran QoS.
    server = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    server.bind((HOST, PROXY_UDP_PORT))
    print(f"[UDP PROXY] aktif di {HOST}:{PROXY_UDP_PORT}")
    print(f"[UDP PROXY] forward ke {WEB_HOST}:{WEB_UDP_PORT}")

    while True:
        data, client_addr = server.recvfrom(BUFFER)
        print(f"[UDP PROXY] dari client {client_addr}: {data.decode(errors='ignore')}")

        web = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            web.settimeout(2)

            # Teruskan paket ping dari client ke web server.
            web.sendto(data, (WEB_HOST, WEB_UDP_PORT))

            # Terima echo dari web server, lalu kirim balik ke client.
            reply, web_addr = web.recvfrom(BUFFER)
            server.sendto(reply, client_addr)
            print(f"[UDP PROXY] echo dari web server {web_addr}, dikirim balik ke client")

        except socket.timeout:
            print("[UDP PROXY] timeout menunggu balasan web server")
        finally:
            web.close()


def main():
    threading.Thread(target=udp_proxy, daemon=True).start()

    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PROXY_PORT))
    server.listen(5)

    print(f"[PROXY] aktif di {HOST}:{PROXY_PORT}")
    print(f"[PROXY] forward ke {WEB_HOST}:{WEB_PORT}")

    while True:
        conn, addr = server.accept()
        threading.Thread(target=handle_client, args=(conn, addr)).start()


if __name__ == "__main__":
    main()
