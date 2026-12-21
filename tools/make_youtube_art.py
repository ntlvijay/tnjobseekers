# -*- coding: utf-8 -*-
"""One-off YouTube channel art. Not used at runtime."""
from collections import deque
from pathlib import Path

import clr
from PIL import Image as PILImage

clr.AddReference("System.Drawing")

from System import Int64
from System.Drawing import (
    Bitmap,
    Graphics,
    Color,
    Font,
    FontStyle,
    GraphicsUnit,
    SolidBrush,
    PointF,
    Rectangle,
    StringFormat,
    StringAlignment,
    StringFormatFlags,
    Image,
)
from System.Drawing.Drawing2D import (
    SmoothingMode,
    GraphicsPath,
    LinearGradientBrush,
    PixelOffsetMode,
    InterpolationMode,
    CombineMode,
)
from System.Drawing.Imaging import (
    ImageFormat,
    Encoder,
    EncoderParameter,
    EncoderParameters,
    ImageCodecInfo,
)
from System.Drawing.Text import TextRenderingHint, PrivateFontCollection
from fontTools.ttLib import TTFont

ROOT = Path(r"d:\innovate")
OUT = ROOT / "brand"
OUT.mkdir(exist_ok=True)
TMP_FONT = OUT / "_jakarta.ttf"
CLEAN_LOGO = OUT / "_logo-clear.png"

LOGO_FILL = Color.FromArgb(255, 60, 59, 204)
INDIGO = Color.FromArgb(255, 79, 70, 229)
VIOLET = Color.FromArgb(255, 124, 58, 237)
INK = Color.FromArgb(255, 15, 23, 42)
MUTED = Color.FromArgb(255, 100, 116, 139)
BG = Color.FromArgb(255, 250, 251, 252)
LINE = Color.FromArgb(255, 226, 232, 240)

SAFE_W, SAFE_H = 1546, 423
BANNER_W, BANNER_H = 2560, 1440
SAFE_X = (BANNER_W - SAFE_W) // 2
SAFE_Y = (BANNER_H - SAFE_H) // 2


def punch_white(src: Path, dest: Path) -> None:
    """Clear only the white canvas around the squircle, not the bubble strokes."""
    im = PILImage.open(src).convert("RGBA")
    w, h = im.size
    px = im.load()

    def is_canvas(x, y):
        r, g, b, a = px[x, y]
        return a > 0 and r > 245 and g > 245 and b > 245

    seen = [[False] * w for _ in range(h)]
    q = deque([(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)])
    while q:
        x, y = q.popleft()
        if x < 0 or y < 0 or x >= w or y >= h or seen[y][x]:
            continue
        seen[y][x] = True
        if not is_canvas(x, y):
            continue
        px[x, y] = (255, 255, 255, 0)
        q.extend(((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))
    im.save(dest)


def convert_jakarta():
    font = TTFont(str(ROOT / "static" / "fonts" / "plus-jakarta-sans-latin.woff2"))
    font.flavor = None
    font.save(str(TMP_FONT))


def gfx(bmp):
    g = Graphics.FromImage(bmp)
    g.SmoothingMode = SmoothingMode.AntiAlias
    g.PixelOffsetMode = PixelOffsetMode.HighQuality
    g.InterpolationMode = InterpolationMode.HighQualityBicubic
    g.TextRenderingHint = TextRenderingHint.AntiAliasGridFit
    return g


def typo():
    sf = StringFormat(StringFormat.GenericTypographic)
    sf.Alignment = StringAlignment.Near
    sf.LineAlignment = StringAlignment.Near
    sf.FormatFlags = StringFormatFlags.NoClip | StringFormatFlags.FitBlackBox
    return sf


def jpeg_codec():
    for c in ImageCodecInfo.GetImageEncoders():
        if str(c.MimeType) == "image/jpeg":
            return c
    raise RuntimeError("no jpeg codec")


def save_jpeg(bmp, path, quality=93):
    ep = EncoderParameters(1)
    ep.Param[0] = EncoderParameter(Encoder.Quality, Int64(quality))
    bmp.Save(str(path), jpeg_codec(), ep)
    print("jpg", path, bmp.Width, bmp.Height)


def make_profile():
    size = 800
    bmp = Bitmap(size, size)
    g = gfx(bmp)
    g.Clear(LOGO_FILL)
    logo = Image.FromFile(str(CLEAN_LOGO))
    g.DrawImage(logo, 0, 0, size, size)
    logo.Dispose()
    g.Dispose()
    path = OUT / "youtube-profile.png"
    bmp.Save(str(path), ImageFormat.Png)
    print("png", path, size)

    preview = Bitmap(size, size)
    pg = gfx(preview)
    pg.Clear(BG)
    clip = GraphicsPath()
    clip.AddEllipse(4, 4, size - 8, size - 8)
    pg.SetClip(clip, CombineMode.Replace)
    pg.DrawImage(bmp, 0, 0, size, size)
    pg.ResetClip()
    clip.Dispose()
    pg.Dispose()
    preview.Save(str(OUT / "youtube-profile-circle-preview.png"), ImageFormat.Png)
    preview.Dispose()
    bmp.Dispose()


def make_banner():
    convert_jakarta()
    pc = PrivateFontCollection()
    pc.AddFontFile(str(TMP_FONT))
    jakarta = pc.Families[0]

    bmp = Bitmap(BANNER_W, BANNER_H)
    g = gfx(bmp)
    g.Clear(BG)

    mark = 360
    mark_x = SAFE_X + 8
    mark_y = SAFE_Y + (SAFE_H - mark) // 2
    logo = Image.FromFile(str(CLEAN_LOGO))
    g.DrawImage(logo, mark_x, mark_y, mark, mark)
    logo.Dispose()

    text_x = mark_x + mark + 48
    text_y = SAFE_Y + 52
    sf = typo()
    tamil = Font("Nirmala UI", 96, FontStyle.Bold, GraphicsUnit.Pixel)
    latin_pechu = Font(jakarta, 90, FontStyle.Bold, GraphicsUnit.Pixel)
    latin_url = Font(jakarta, 34, FontStyle.Bold, GraphicsUnit.Pixel)
    latin_tag = Font(jakarta, 28, FontStyle.Regular, GraphicsUnit.Pixel)
    tamil_tag = Font("Nirmala UI", 30, FontStyle.Regular, GraphicsUnit.Pixel)
    ink = SolidBrush(INK)
    accent = SolidBrush(INDIGO)
    muted = SolidBrush(MUTED)

    ta = "வேலை"
    pe = "Pechu"
    ta_size = g.MeasureString(ta, tamil, PointF(0, 0), sf)
    g.DrawString(ta, tamil, ink, PointF(text_x, text_y), sf)
    g.DrawString(pe, latin_pechu, accent, PointF(text_x + ta_size.Width + 6, text_y + 12), sf)
    g.DrawString("velaipechu.com", latin_url, muted, PointF(text_x, text_y + 122), sf)
    g.FillRectangle(SolidBrush(LINE), text_x, text_y + 180, 680, 2)
    g.DrawString("Job talk for Tamil Nadu", latin_tag, muted, PointF(text_x, text_y + 204), sf)
    g.DrawString("நம்ம தமிழ் மக்கள்", tamil_tag, ink, PointF(text_x + 400, text_y + 200), sf)

    for obj in (tamil, latin_pechu, latin_url, latin_tag, tamil_tag, ink, accent, muted, sf):
        obj.Dispose()
    g.Dispose()
    save_jpeg(bmp, OUT / "youtube-banner.jpg")
    bmp.Dispose()


if __name__ == "__main__":
    punch_white(ROOT / "static" / "logo.png", CLEAN_LOGO)
    make_profile()
    make_banner()
    if TMP_FONT.exists():
        TMP_FONT.unlink()
    if CLEAN_LOGO.exists():
        CLEAN_LOGO.unlink()
    print("done")
