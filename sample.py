import os
import urllib.request
import urllib.error
from urllib.parse import urlencode


def load_env(path=".env"):
    if not os.path.exists(path):
        return
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, value = line.partition("=")
            os.environ.setdefault(key.strip(), value.strip())


def main():
    load_env()
    api_key = os.getenv("API_KEY")
    if not api_key:
        print("API_KEY not found in .env")
        return

    # Supported aspect values: "square", "landscape", "portrait"
    prompt = "blur garden"
    aspect = "portrait"
    params = {"prompt": prompt, "aspect": aspect, "x_api_key": api_key}
    url = "https://bing-works.onrender.com/generate?" + urlencode(params)
    req = urllib.request.Request(url)
    try:
        with urllib.request.urlopen(req, timeout=180) as resp:
            print(resp.status)
            print(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        print(e.code)
        print(e.read().decode("utf-8", errors="replace"))
    except urllib.error.URLError as e:
        print("URL error:", e)


if __name__ == "__main__":
    main()
