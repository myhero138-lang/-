#!/usr/bin/env python3
"""어반피스 주차 앱 아이콘 생성: 다크그린 배경 + 크림 세리프 'P'."""
from PIL import Image, ImageDraw, ImageFont

GREEN_TOP = (38, 81, 63)      # #26513f
GREEN_BOTTOM = (23, 54, 43)   # #17362b
CREAM = (247, 250, 242)
FONT = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"

S = 1024  # 작업 해상도(다운스케일용)


def background(size):
    img = Image.new("RGB", (size, size), GREEN_TOP)
    px = img.load()
    for y in range(size):
        for x in range(0, size, 4):
            t = (x / size * 0.35 + y / size * 0.65)
            r = int(GREEN_TOP[0] + (GREEN_BOTTOM[0] - GREEN_TOP[0]) * t)
            g = int(GREEN_TOP[1] + (GREEN_BOTTOM[1] - GREEN_TOP[1]) * t)
            b = int(GREEN_TOP[2] + (GREEN_BOTTOM[2] - GREEN_TOP[2]) * t)
            for dx in range(4):
                if x + dx < size:
                    px[x + dx, y] = (r, g, b)
    return img


def draw_p(img, size, ratio=0.52):
    """세리프 P를 광학적으로 가운데 정렬해 그린다."""
    target_h = size * ratio
    # 폰트 크기를 키워가며 'P' 실제 글리프 높이를 맞춘다
    fs = int(target_h)
    for _ in range(30):
        font = ImageFont.truetype(FONT, fs)
        l, t, r, b = font.getbbox("P")
        h = b - t
        if abs(h - target_h) < 2:
            break
        fs = int(fs * target_h / max(h, 1))
    font = ImageFont.truetype(FONT, fs)
    l, t, r, b = font.getbbox("P")
    w, h = r - l, b - t
    x = (size - w) / 2 - l
    y = (size - h) / 2 - t
    layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.text((x, y), "P", font=font, fill=CREAM + (255,))
    return Image.alpha_composite(img.convert("RGBA"), layer)


def main():
    base = background(S)
    base = draw_p(base, S, ratio=0.50)
    for px in (512, 192, 180):
        out = base.resize((px, px), Image.LANCZOS)
        out.convert("RGB").save(f"icon-{px}.png", optimize=True)
        print(f"icon-{px}.png")


if __name__ == "__main__":
    main()
