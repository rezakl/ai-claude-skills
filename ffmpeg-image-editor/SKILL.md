---
name: ffmpeg-image-editor
description: Edit, resize, crop, convert, compress, rotate, watermark, or batch-process images/GIFs via local ffmpeg.
allowed-tools: Bash
effort: low
---

# FFmpeg Image Editor
**CRITICAL: Never spawn subagents or `Read` images. Run ONE `Bash` call (`timeout: 15000`).**

1. **Binary (`<skill>/bin` only -> stop if missing):**
   `B="${USERPROFILE:-$HOME}/.claude/skills/ffmpeg-image-editor/bin"; [ -x "$B/ffmpeg" ] && F="$B/ffmpeg" || { [ -f "$B/ffmpeg.exe" ] && F="$B/ffmpeg.exe"; } || { echo "ERROR: Put ffmpeg/ffmpeg.exe in $B first." >&2; exit 1; }`
2. **Rules:** Never overwrite input. Add `-frames:v 1 -update 1` before static outputs (omit for animated GIF). Use `-2` for even auto-dimensions.

## Commands (`"$F"`)
- **Inspect:** `"$F" -i in.jpg`
- **Scale 2x / Width:** `"$F" -y -i in.png -vf "scale=trunc(iw*2/2)*2:trunc(ih*2/2)*2:flags=lanczos" -frames:v 1 -update 1 out_2x.png` | `scale=1200:-2:flags=lanczos`
- **Fit / Pad / Blur-BG:** `scale='min(1080,iw)':'min(1080,ih)':force_original_aspect_ratio=decrease` | `pad=1080:1080:(ow-iw)/2:(oh-ih)/2:color=white`
- **Crop:** `crop=600:400:100:50` | Square `crop='min(iw,ih)':'min(iw,ih)'` | 16:9 `crop='min(iw,ih*16/9)':'min(ih,iw*9/16)'`
- **Convert / Compress:** JPG `-q:v 4` | WebP `-c:v libwebp -quality 82` | AVIF `-c:v libaom-av1 -crf 28 -still-picture 1` | PNG `-compression_level 9`
- **Alpha -> White JPG:** `-filter_complex "split[a][b];[a]drawbox=c=white:t=fill[bg];[bg][b]overlay" -q:v 3` | **Colorkey:** `-vf "format=rgba,colorkey=0xFFFFFF:0.12:0.1"`
- **Rotate / Flip / Color:** `transpose=1` (90° CW) | `transpose=2` (90° CCW) | `hflip` | `vflip` | `eq=brightness=0.05:contrast=1.15:saturation=1.2` | `format=gray`
- **Filter / Overlay / Stack:** `unsharp=5:5:1.0:5:5:0.0` | `gblur=sigma=8` | Watermark `-i base.jpg -i logo.png -filter_complex "overlay=W-w-20:H-h-20"` | `hstack=inputs=2` | `vstack=inputs=2`
- **GIF / EXIF / Batch:** GIF `-vf "scale=480:-2:flags=lanczos,split[s0][s1];[s0]palettegen[p];[s1][p]paletteuse"` | Strip EXIF `-map_metadata -1` | `for f in *.png; do [ -f "$f" ] && "$F" -y -i "$f" -c:v libwebp -quality 82 -frames:v 1 -update 1 "${f%.png}.webp"; done`
