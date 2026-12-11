# download_robots.py
import os, hashlib, time, random, string
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

import requests

## Đổi PROVIDER nếu mún (có vài nguồn cần API key)
# ====== CONFIG ======
OUT_DIR   = "robot_images"
TOTAL     = 200
SIZE      = (512, 512)  # (w,h)
TIMEOUT   = 20
WORKERS   = 16
PROVIDER  = "robohash"  # one of: "robohash", "loremflickr", "unsplash_source"
# ====================

session = requests.Session()
session.headers.update({
    "User-Agent": "Mozilla/5.0 (robot-image-downloader)"
})

def url_for(i: int) -> str:
    w, h = SIZE
    if PROVIDER == "robohash":
        # Synthetic but “robot-themed” & no key needed, unique by seed
        # Docs: https://robohash.org/
        seed = f"robot_{i}_{random.randint(0, 10_000_000)}"
        return f"https://robohash.org/{seed}?set=set1&size={w}x{h}"
    elif PROVIDER == "loremflickr":
        # Random robot images from Flickr (license varies)
        # Docs: https://loremflickr.com/
        # add a cache-buster to reduce repeats
        return f"https://loremflickr.com/{w}/{h}/robot?lock={i}&_={random.randint(0,1_000_000)}"
    elif PROVIDER == "unsplash_source":
        # Random images from Unsplash Source (no API key, but usage under Unsplash License)
        # Docs: https://source.unsplash.com/
        return f"https://source.unsplash.com/{w}x{h}/?robot&sig={i}"
    else:
        raise ValueError("Unknown PROVIDER")

def sha1(data: bytes) -> str:
    return hashlib.sha1(data).hexdigest()

def download_one(i: int, out_dir: Path):
    url = url_for(i)
    try:
        r = session.get(url, timeout=TIMEOUT)
        r.raise_for_status()
        content = r.content
        # basic sanity: skip tiny responses
        if len(content) < 5_000:
            return None
        h = sha1(content)
        ext = ".jpg"  # most providers return jpeg
        out_path = out_dir / f"robot_{i:03d}_{h[:10]}{ext}"
        if not out_path.exists():
            with open(out_path, "wb") as f:
                f.write(content)
        return out_path
    except Exception as e:
        return f"ERR {i}: {e}"

def main():
    out_dir = Path(OUT_DIR); out_dir.mkdir(parents=True, exist_ok=True)
    print(f"Provider: {PROVIDER} | target: {TOTAL} images -> {out_dir.resolve()}")
    saved = 0
    attempts = 0
    futures = []
    with ThreadPoolExecutor(max_workers=WORKERS) as ex:
        for i in range(TOTAL):
            futures.append(ex.submit(download_one, i, out_dir))
        for f in as_completed(futures):
            attempts += 1
            res = f.result()
            if isinstance(res, Path):
                saved += 1
                print(f"[{saved:03d}/{TOTAL}] saved: {res.name}")
            else:
                print(res)
    print(f"Done. Saved {saved}/{TOTAL} files.")

if __name__ == "__main__":
    main()
