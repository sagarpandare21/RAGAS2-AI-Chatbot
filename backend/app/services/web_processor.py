import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse
import socket
import ipaddress


def process_website(url):
    parsed = urlparse(url)

    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise ValueError("Enter a valid website URL.")

    hostname = parsed.hostname

    try:
        addresses = socket.getaddrinfo(hostname, None)

        for address in addresses:
            ip = ipaddress.ip_address(address[4][0])

            if not ip.is_global:
                raise ValueError("Private or local websites are not allowed.")

    except ValueError:
        raise
    except Exception:
        raise ValueError("Could not verify website address.")

    response = requests.get(
        url,
        timeout=15,
        headers={
            "User-Agent": "RAGAS2-Website-Reader/1.0",
            "Accept-Encoding": "identity"
        },
        allow_redirects=False,
        stream=True
    )

    try:
        if response.status_code in (301, 302, 303, 307, 308):
            raise ValueError("Redirects are not supported.")

        response.raise_for_status()

        if "text/html" not in response.headers.get("Content-Type", "").lower():
            raise ValueError("URL must point to an HTML webpage.")

        content = response.raw.read(5_000_001, decode_content=True)

        if len(content) > 5_000_000:
            raise ValueError("Website page is too large.")

    finally:
        response.close()

    soup = BeautifulSoup(content, "html.parser")

    for tag in soup(["script", "style", "nav", "footer", "header"]):
        tag.decompose()

    text = soup.get_text(separator=" ", strip=True)

    if not text:
        raise ValueError("No readable text found.")

    return text