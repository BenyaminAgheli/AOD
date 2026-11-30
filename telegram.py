import json
import os
import re
from html import escape
import requests
from dotenv import load_dotenv
from config import RESULTS_FILE, RESULTS_DIR, TELEGRAM_AD_LIMIT

load_dotenv()

BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
CHANNEL_ID = os.environ.get("TELEGRAM_CHANNEL_ID", "")
PROXY = os.environ.get("TELEGRAM_PROXY", "")
QUEUE_FILE = RESULTS_DIR / "telegram_queue.json"
SENT_FILE = RESULTS_DIR / "telegram_sent.json"
def _load(path, default):
    if not path.exists(): return default
    try:
        with path.open(encoding="utf-8") as file: value = json.load(file)
        return value if isinstance(value, type(default)) else default
    except (OSError, json.JSONDecodeError): return default

def _save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8") as file: json.dump(value, file, ensure_ascii=False, indent=2)
    os.replace(temporary, path)

def _key(ad): return ad.get("url") or f"{ad.get('title', '')}|{ad.get('price', '')}"

def _english_digits(value):
    if not value:
        return value
    return str(value).translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789"))


def _clean_price(value):
    value = _english_digits(value or "N/A")
    value = re.sub(r"\s*\(?(?:تومان|مقطوع)\)?", "", value)
    return value.strip()


def _text(ad):
    models = ", ".join(ad.get("cpu_models") or []) or "N/A"
    brand = ad.get("brand") or "N/A"
    ram = _english_digits(ad.get("ram") or "N/A").replace("گیگابایت", "GB")
    storage = _english_digits(ad.get("storage") or "N/A").replace("گیگابایت", "GB")
    url = ad.get("url", "")
    code = url.rstrip("/").rsplit("/", 1)[-1] if url else "N/A"
    return (f"{escape(ad.get('title') or 'N/A')}\n\n"
            f"Brand: {escape(str(brand))}\n"
            f"CPU: {_english_digits(models)}\n"
            f"RAM: {ram}\n"
            f"Storage: {storage}\n"
            f"Price: {_clean_price(ad.get('price'))}\n"
            f"Code: {code}\n\n"
            f'<a href="{escape(url, quote=True)}">Link</a>')

def enqueue_results(limit=None):
    queue = _load(QUEUE_FILE, []); known = {_key(ad) for ad in queue}; sent = set(_load(SENT_FILE, []))
    results = _load(RESULTS_FILE, [])
    if limit is not None and limit != -1:
        results = results[:limit]
    for ad in results:
        key = _key(ad)
        if key and key not in known and key not in sent: queue.append(ad); known.add(key)
    _save(QUEUE_FILE, queue)

def publish_results(limit=None):
    enqueue_results(limit=limit)
    if not BOT_TOKEN or not CHANNEL_ID: raise RuntimeError("Telegram credentials are required")
    queue = _load(QUEUE_FILE, []); sent = set(_load(SENT_FILE, []))
    proxies = {"http": PROXY, "https": PROXY} if PROXY else None
    sent_this_run = 0
    while queue and (limit is None or limit == -1 or sent_this_run < limit):
        ad = queue[0]; key = _key(ad)
        image = ad.get("image")
        if image:
            endpoint = f"https://api.telegram.org/bot{BOT_TOKEN}/sendPhoto"
            payload = {"chat_id": CHANNEL_ID, "photo": image, "caption": _text(ad), "parse_mode": "HTML"}
        else:
            endpoint = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
            payload = {"chat_id": CHANNEL_ID, "text": _text(ad), "parse_mode": "HTML"}
        response = requests.post(endpoint, data=payload, proxies=proxies, timeout=30)
        response.raise_for_status()
        if not response.json().get("ok"): raise RuntimeError(response.text)
        sent.add(key); queue.pop(0); _save(SENT_FILE, sorted(sent)); _save(QUEUE_FILE, queue)
        sent_this_run += 1


if __name__ == "__main__":
    publish_results(limit=TELEGRAM_AD_LIMIT)
