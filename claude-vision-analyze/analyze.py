import base64
import io
import json
import os
import subprocess
import sys
import urllib.request

try:
    from PIL import Image
except ImportError:
    cmd = [sys.executable, "-m", "pip", "install", "-q", "Pillow"]
    try:
        subprocess.check_call(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except subprocess.CalledProcessError:
        subprocess.check_call(
            cmd + ["--break-system-packages"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    from PIL import Image

def encode_image(image_path: str, max_dim: int = 1600) -> str:
    with Image.open(image_path) as img:
        img = img.convert("RGB")
        if max(img.size) > max_dim:
            img.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=85)
        return base64.b64encode(buf.getvalue()).decode("utf-8")

def main():
    if len(sys.argv) < 2:
        print("Usage: python analyze.py <image_path> [prompt]", file=sys.stderr)
        sys.exit(1)

    image_path = sys.argv[1]
    prompt = sys.argv[2] if len(sys.argv) > 2 else "Describe this image in detail and transcribe any visible text or errors."

    if not os.path.exists(image_path):
        print(f"File not found: {image_path}", file=sys.stderr)
        sys.exit(1)

    api_key = os.environ.get("VISION_API_KEY") or os.environ.get("PROXY_SHARED_API_KEY") or os.environ.get("OPENAI_API_KEY")
    base_url = (os.environ.get("VISION_BASE_URL") or os.environ.get("OPENAI_BASE_URL") or "https://api.openai.com/v1").rstrip("/")
    model = os.environ.get("VISION_MODEL") or "gpt-4o-mini"

    if not api_key:
        print("Missing API key: set VISION_API_KEY, PROXY_SHARED_API_KEY, or OPENAI_API_KEY.", file=sys.stderr)
        sys.exit(1)

    b64 = encode_image(image_path)
    payload = {
        "model": model,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64}"}},
                ],
            }
        ],
        "max_tokens": 1024,
    }

    req = urllib.request.Request(
        f"{base_url}/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )

    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        print(data["choices"][0]["message"]["content"])

if __name__ == "__main__":
    main()
