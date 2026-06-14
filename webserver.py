"""
WEB SERVER
- TCP 8000: melayani file HTML dari folder HTML
- UDP 9000: echo untuk uji QoS
"""

import mimetypes
import socket
import threading
from datetime import datetime, timezone
from pathlib import Path


HOST = "0.0.0.0"
TCP_PORT = 8000
WEB_UDP_PORT = 9000
BUFFER = 4096
WEB_ROOT = Path(__file__).parent / "HTML"


def make_response(status, body, content_type="text/html"):
    if isinstance(body, str):
        body = body.encode()

    date = datetime.now(timezone.utc).strftime("%a, %d %b %Y %H:%M:%S GMT")
    header = (
        f"HTTP/1.1 {status}\r\n"
        f"Date: {date}\r\n"
        f"Content-Type: {content_type}\r\n"
        f"Content-Length: {len(body)}\r\n"
        "Connection: close\r\n"
        "\r\n"
    )
    return header.encode() + body


def error_page(status):
    code = status.split()[0]
    file_path = WEB_ROOT / "status" / f"{code}.html"
    if file_path.exists():
        return file_path.read_bytes()
    return f"<h1>{status}</h1>".encode()


def read_request(conn):
    data = b""
    conn.settimeout(5)
    while b"\r\n\r\n" not in data:
        chunk = conn.recv(BUFFER)
        if not chunk:
            break
        data += chunk
    return data


def handle_tcp(conn, addr):
    try:
        request = read_request(conn)
        if not request:
            return

        line = request.decode(errors="ignore").splitlines()[0]
        method, path, _ = line.split()
        print(f"[TCP] {addr} {method} {path}")

        if method != "GET":
            conn.sendall(make_response("405 Method Not Allowed", "<h1>405 Method Not Allowed</h1>"))
            return

        if path == "/":
            path = "/index.html"
        path = path.split("?", 1)[0]

        file_path = (WEB_ROOT / path.lstrip("/")).resolve()

        # Cegah akses file di luar folder HTML
        if WEB_ROOT.resolve() not in file_path.parents and file_path != WEB_ROOT.resolve():
            conn.sendall(make_response("403 Forbidden", "<h1>403 Forbidden</h1>"))
            return

        if not file_path.exists():
            conn.sendall(make_response("404 Not Found", error_page("404 Not Found")))
            return

        body = file_path.read_bytes()
        content_type = mimetypes.guess_type(file_path)[0] or "application/octet-stream"
        conn.sendall(make_response("200 OK", body, content_type))

    except Exception as error:
        print("[TCP ERROR]", error)
        conn.sendall(make_response("500 Internal Server Error", error_page("500 Internal Server Error")))
    finally:
        conn.close()


def tcp_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, TCP_PORT))
    server.listen(5)
    print(f"[TCP] Web server aktif di {HOST}:{TCP_PORT}")

    while True:
        conn, addr = server.accept()
        threading.Thread(target=handle_tcp, args=(conn, addr)).start()


def udp_server():
    # Web server menerima UDP dari proxy dan mengirim isi paket yang sama.
    # Echo ini dipakai client untuk menghitung RTT, packet loss, dan jitter.
    server = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    server.bind((HOST, WEB_UDP_PORT))
    print(f"[UDP] Echo server aktif di {HOST}:{WEB_UDP_PORT}")

    while True:
        data, addr = server.recvfrom(BUFFER)
        print(f"[UDP] echo ke {addr}: {data.decode(errors='ignore')}")
        server.sendto(data, addr)


def main():
    WEB_ROOT.mkdir(exist_ok=True)
    threading.Thread(target=udp_server, daemon=True).start()
    tcp_server()


if __name__ == "__main__":
    main()
