import os
from fastapi import FastAPI, HTTPException, Query
from bingart import BingArt, Model, Aspect, AuthCookieError, PromptRejectedError


def _load_env(path=".env"):
    if not os.path.exists(path):
        return
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, value = line.partition("=")
            os.environ.setdefault(key.strip(), value.strip())


_load_env()

app = FastAPI()


def _get_bing_art():
    cookie = os.getenv("BING_AUTH_COOKIE_U")
    auto = os.getenv("BING_AUTO_COOKIE", "false").lower() == "true"
    return BingArt(auth_cookie_U=cookie, auto=auto)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/generate")
async def generate(
    prompt: str = Query(..., min_length=1),
    aspect: str = Query(default="square"),
    x_api_key: str | None = Query(default=None),
):
    expected_key = os.getenv("API_KEY")
    if not expected_key or x_api_key != expected_key:
        raise HTTPException(status_code=401, detail="Invalid API key")

    # Supported aspect values: "square", "landscape", "portrait"
    aspect_map = {
        "square": Aspect.SQUARE,
        "landscape": Aspect.LANDSCAPE,
        "portrait": Aspect.PORTRAIT,
    }
    aspect_enum = aspect_map.get(aspect.lower(), Aspect.SQUARE)

    bing_art = _get_bing_art()
    try:
        result = await bing_art.generate(prompt, aspect=aspect_enum)
        return {
            "prompt": result.get("prompt", prompt),
            "images": result.get("images", []),
            "model": result.get("model"),
            "aspect": result.get("aspect"),
            "requested_aspect": aspect.lower(),
            "status": "ok",
        }
    except AuthCookieError:
        raise HTTPException(status_code=401, detail="Bing auth cookie missing or invalid. Set BING_AUTH_COOKIE_U env var.")
    except PromptRejectedError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        await bing_art.close()
