import subprocess
import sys

try:
    import chime
except ImportError:
    cmd = [sys.executable, "-m", "pip", "install", "-q", "chime"]
    try:
        subprocess.check_call(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except subprocess.CalledProcessError:
        subprocess.check_call(
            cmd + ["--break-system-packages"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    import chime

chime.theme("zelda")  # Options: "zelda", "mario", "big-sur", "material", "sonic"

sound = sys.argv[1] if len(sys.argv) > 1 else "info"
getattr(chime, sound, chime.info)(sync=True)
