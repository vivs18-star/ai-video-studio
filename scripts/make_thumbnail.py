"""Generate high-CTR YouTube thumbnails (1280x720) or Reels/Shorts covers (1080x1920) using Pillow."""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFont


def load_bold_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        r"C:\Windows\Fonts\impact.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
        r"C:\Windows\Fonts\segoeuib.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def make_thumbnail(
    bg_path: Path | None,
    text: str,
    out_path: Path,
    width: int = 1280,
    height: int = 720,
    accent: str = "#FFD938",
) -> Path:
    if bg_path and bg_path.exists():
        img = Image.open(bg_path).convert("RGB")
        # Cover-crop to target aspect ratio
        src_ratio = img.width / img.height
        tgt_ratio = width / height
        if src_ratio > tgt_ratio:
            new_w = int(img.height * tgt_ratio)
            left = (img.width - new_w) // 2
            img = img.crop((left, 0, left + new_w, img.height))
        else:
            new_h = int(img.width / tgt_ratio)
            top = (img.height - new_h) // 2
            img = img.crop((0, top, img.width, top + new_h))
        img = img.resize((width, height), Image.Resampling.LANCZOS)
        img = ImageEnhance.Contrast(img).enhance(1.15)
        img = ImageEnhance.Color(img).enhance(1.18)
    else:
        img = Image.new("RGB", (width, height), "#0B1020")

    # Subtle bottom-to-top dark gradient for crisp text contrast
    overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    odraw = ImageDraw.Draw(overlay)
    for y in range(height // 3, height):
        alpha = int(((y - height // 3) / (height * 2 / 3)) * 185)
        odraw.line([(0, y), (width, y)], fill=(5, 8, 15, alpha))
    img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")

    draw = ImageDraw.Draw(img)
    font_size = int(min(width, height) * (0.14 if width >= height else 0.11))
    font = load_bold_font(font_size)
    label = text.strip().upper()

    bbox = draw.textbbox((0, 0), label, font=font, stroke_width=6)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    tx = (width - tw) // 2
    ty = int(height * 0.72) - th // 2

    draw.text((tx, ty), label, font=font, fill=accent, stroke_width=6, stroke_fill="#000000")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, quality=92)
    return out_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Create a bold YouTube thumbnail or vertical cover.")
    parser.add_argument("--bg", type=Path, default=None, help="Optional background image path")
    parser.add_argument("--text", required=True, help="Short 2-4 word hook text")
    parser.add_argument("--out", type=Path, required=True, help="Output JPG/PNG path")
    parser.add_argument("--width", type=int, default=1280)
    parser.add_argument("--height", type=int, default=720)
    parser.add_argument("--accent", default="#FFD938")
    args = parser.parse_args()

    out = make_thumbnail(args.bg, args.text, args.out, args.width, args.height, args.accent)
    print(f"Saved thumbnail -> {out} ({args.width}x{args.height})")


if __name__ == "__main__":
    main()
