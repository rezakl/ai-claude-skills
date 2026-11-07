import argparse
import base64
import json
import mimetypes
import os
import subprocess
import sys
import urllib.error
import urllib.request

try:
    from PIL import Image
except ImportError:
    try:
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "-q", "Pillow"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    except subprocess.CalledProcessError:
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "-q", "--break-system-packages", "Pillow"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    from PIL import Image


def load_and_encode_image(image_path: str, max_dim: int = 1600):
    if not os.path.isfile(image_path):
        raise FileNotFoundError(f"Image not found: {image_path}")

    with Image.open(image_path) as img:
        orig_size = img.size
        img_format = img.format or "PNG"
        mode = img.mode

        if max(img.size) > max_dim:
            img.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)

        import io
        buf = io.BytesIO()
        save_fmt = "JPEG" if img_format.upper() in ("JPEG", "JPG") else "PNG"
        if save_fmt == "JPEG" and img.mode in ("RGBA", "P"):
            img = img.convert("RGB")
        img.save(buf, format=save_fmt, quality=88)
        b64 = base64.b64encode(buf.getvalue()).decode("utf-8")
        mime = "image/jpeg" if save_fmt == "JPEG" else "image/png"

    return b64, mime, {"original_size": orig_size, "format": img_format, "mode": mode}


def call_vision_api(b64_data: str, mime: str, prompt: str, model: str, base_url: str, api_key: str):
    endpoint = base_url.rstrip("/") + "/chat/completions"
    payload = {
        "model": model,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:{mime};base64,{b64_data}"},
                    },
                ],
            }
        ],
        "max_tokens": 1500,
    }

    req = urllib.request.Request(
        endpoint,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )

    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        return data["choices"][0]["message"]["content"]


def main():
    parser = argparse.ArgumentParser(description="Analyze an image via a Vision LLM API.")
    parser.add_argument("image", help="Path to the image file")
    parser.add_argument("prompt", nargs="?", default="Describe this image in detail, including any visible text, UI elements, or errors.")
    parser.add_argument("--model", default=os.getenv("VISION_MODEL", "gpt-4o"))
    parser.add_argument(
        "--base-url",
        default=os.getenv("VISION_BASE_URL") or os.getenv("OPENAI_BASE_URL") or "https://api.openai.com/v1",
    )
    args = parser.parse_args()

    api_key = (
        os.getenv("VISION_API_KEY")
        or os.getenv("PROXY_SHARED_API_KEY")
        or os.getenv("OPENAI_API_KEY")
    )

    b64_data, mime, meta = load_and_encode_image(args.image)
    print(f"[Metadata] File: {args.image} | Dimensions: {meta['original_size'][0]}x{meta['original_size'][1]} | Format: {meta['format']}")

    if not api_key:
        print("[Warning] No API key found (set VISION_API_KEY, PROXY_SHARED_API_KEY, or OPENAI_API_KEY). Returning metadata only.")
        sys.exit(0)

    try:
        result = call_vision_api(b64_data, mime, args.prompt, args.model, args.base_url, api_key)
        print("\n--- Vision Analysis ---\n")
        print(result)
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="replace")
        print(f"[HTTP Error {e.code}] {err_body}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"[Error] {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
