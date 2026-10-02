"""Owned lab fixture over Unix socket: no DNS, TCP, TLS, redirects or proxies."""
import json
import os
import socket
from pathlib import Path

ENDPOINT = "/lab/fixture.sock"
ASSET = "lab.example.test"

def collect(job):
    if os.environ.get("IXTLI_LAB_ENABLED") != "1" or job["mode"] != "LAB_VERIFY" or job["asset"] != ASSET or job["operation"] != "fixture_lab":
        raise ValueError("Destino de laboratorio no permitido")
    with socket.socket(socket.AF_UNIX) as client:
        client.settimeout(3)
        client.connect(ENDPOINT)
        client.sendall(b"certificate-v1\n")
        chunks = bytearray()
        while True:
            data = client.recv(4096)
            if not data:
                break
            chunks.extend(data)
            if len(chunks) > 16384:
                raise ValueError("Respuesta de laboratorio excede presupuesto")
    return json.loads(chunks)

def main():
    path = Path(ENDPOINT)
    path.unlink(missing_ok=True)
    with socket.socket(socket.AF_UNIX) as server:
        server.bind(ENDPOINT)
        path.chmod(0o660)
        server.listen(4)
        while True:
            connection, _ = server.accept()
            with connection:
                connection.settimeout(3)
                if connection.recv(64) == b"certificate-v1\n":
                    connection.sendall(json.dumps({"asset": ASSET,"source":"isolated-lab-v1",
                        "observed_at":"2026-09-01T00:00:00Z","synthetic":True}).encode())

if __name__ == "__main__":
    main()
