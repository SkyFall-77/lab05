import json
import os
import socket
from urllib.parse import urlparse

import requests


def main():
    base_url = os.environ.get("SERVER_URL", "http://server:8000").rstrip("/")
    hostname = urlparse(base_url).hostname
    print(f"DNS: {hostname} -> {socket.gethostbyname(hostname)}")

    with requests.Session() as session:
        for endpoint in ("/", "/health", "/info", "/image", "/preview"):
            response = session.get(base_url + endpoint, timeout=10)
            response.raise_for_status()
            print(
                f"GET {endpoint}: HTTP {response.status_code}, "
                f"bytes={len(response.content)}"
            )
            if endpoint == "/info":
                print(json.dumps(response.json(), ensure_ascii=False))

    print("All HTTP requests completed successfully.")


if __name__ == "__main__":
    main()
