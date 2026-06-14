"""
CLIENT TESTER
1. HTTP GET lewat proxy
2. Test cache proxy
3. Concurrent HTTP request
4. UDP QoS ping
5. Test 404
"""

import socket
import sys
import threading
import time


PROXY_HOST = "192.168.1.80"
PROXY_PORT = 8080
UDP_PROXY_HOST = PROXY_HOST      # UDP QoS tetap menuju device proxy
UDP_PROXY_PORT = 9001            # Port UDP di proxy, berbeda dari port UDP web server
BUFFER = 4096


def http_get(path="/"):
    if not path.startswith("/"):
        path = "/" + path

    request = (
        f"GET {path} HTTP/1.1\r\n"
        f"Host: {PROXY_HOST}\r\n"
        "Connection: close\r\n"
        "\r\n"
    )

    start = time.time()
    try:
        client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client.settimeout(10)
        client.connect((PROXY_HOST, PROXY_PORT))
        client.sendall(request.encode())

        response = b""
        while True:
            data = client.recv(BUFFER)
            if not data:
                break
            response += data

        rtt = (time.time() - start) * 1000
        status = response.split(b"\r\n")[0].decode(errors="ignore")
        print(f"GET {path:<20} {status:<25} RTT={rtt:.2f} ms")
        return rtt

    except Exception as error:
        print("HTTP error:", error)
        return 0
    finally:
        client.close()


def test_cache(path="/"):
    print("Request 1 (biasanya MISS)")
    http_get(path)
    print("Request 2 (biasanya HIT)")
    http_get(path)


def test_concurrent():
    paths = ["/", "/qos.html", "/implementation.html", "/", "/tcpip.html"]
    threads = []

    for path in paths:
        thread = threading.Thread(target=http_get, args=(path,))
        threads.append(thread)
        thread.start()

    for thread in threads:
        thread.join()


def udp_ping(count=10):
    # Client hanya mengirim ping UDP ke proxy.
    # RTT dihitung dari waktu kirim sampai balasan echo diterima lagi dari proxy.
    client = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    client.settimeout(2)

    sent = 0
    received = 0
    rtts = []
    total_bytes = 0
    test_start = time.time()

    for seq in range(1, count + 1):
        message = f"PING {seq} {time.time()}"
        start = time.time()
        sent += 1

        try:
            client.sendto(message.encode(), (UDP_PROXY_HOST, UDP_PROXY_PORT))
            data, addr = client.recvfrom(BUFFER)
            rtt = (time.time() - start) * 1000
            received += 1
            rtts.append(rtt)
            total_bytes += len(data)
            print(f"seq={seq} from={addr[0]} reply={data.decode()} RTT={rtt:.2f} ms")
        except socket.timeout:
            print(f"seq={seq} timeout")

        time.sleep(0.1)

    client.close()

    loss = (sent - received) / sent * 100
    duration = time.time() - test_start
    rtt_min = min(rtts) if rtts else 0
    rtt_avg = sum(rtts) / len(rtts) if rtts else 0
    rtt_max = max(rtts) if rtts else 0
    throughput = total_bytes / duration if duration > 0 else 0
    jitter = 0
    if len(rtts) > 1:
        selisih = [abs(rtts[i] - rtts[i - 1]) for i in range(1, len(rtts))]
        jitter = sum(selisih) / len(selisih)

    print("\nUDP QoS")
    print(f"Sent={sent} Received={received} Loss={loss:.1f}%")
    print(f"RTT min={rtt_min:.2f} ms avg={rtt_avg:.2f} ms max={rtt_max:.2f} ms")
    print(f"Jitter={jitter:.2f} ms Throughput={throughput:.2f} B/s")


def menu():
    while True:
        print("\nMENU CLIENT")
        print("1. HTTP GET")
        print("2. Test cache")
        print("3. Concurrent request")
        print("4. UDP QoS ping")
        print("5. Test 404")
        print("0. Keluar")

        pilih = input("Pilih: ")

        if pilih == "1":
            path = input("Path [/]: ") or "/"
            http_get(path)
        elif pilih == "2":
            path = input("Path [/]: ") or "/"
            test_cache(path)
        elif pilih == "3":
            test_concurrent()
        elif pilih == "4":
            udp_ping(10)
        elif pilih == "5":
            http_get("/file-tidak-ada.html")
        elif pilih == "0":
            break
        else:
            print("Pilihan tidak valid")


def main():
    if len(sys.argv) == 1:
        menu()
    elif sys.argv[1] == "http":
        path = sys.argv[2] if len(sys.argv) > 2 else "/"
        http_get(path)
    elif sys.argv[1] == "cache":
        path = sys.argv[2] if len(sys.argv) > 2 else "/"
        test_cache(path)
    elif sys.argv[1] == "concurrent":
        test_concurrent()
    elif sys.argv[1] == "udp":
        count = int(sys.argv[2]) if len(sys.argv) > 2 else 10
        udp_ping(count)
    else:
        print("Perintah: http [path] | cache [path] | concurrent | udp [jumlah]")


if __name__ == "__main__":
    main()
