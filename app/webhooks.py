import os
import time

import httpx
from dotenv import load_dotenv

load_dotenv()

MAX_ATTEMPTS = 3


def send_webhook(event, data):
    url = os.environ.get("WEBHOOK_URL")
    if not url:
        return False
    payload = {"event": event, "data": data}
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            r = httpx.post(url, json=payload, timeout=5)
            if r.status_code < 400:
                return True
        except httpx.HTTPError:
            pass
        if attempt < MAX_ATTEMPTS:
            time.sleep(2**attempt)
    return False