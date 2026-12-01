
import asyncio
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
import edge_tts
import arabic_reshaper
from bidi.algorithm import get_display

BASE = Path(__file__).parent
OUTPUT = BASE / "videos"
OUTPUT.mkdir(exist_ok=True)

VIDEO = OUTPUT / "test.mp4"
BACKGROUND = OUTPUT / "islamic_background.png"
AUDIO = OUTPUT / "islamic_voice.mp3"

WIDTH = 1080
HEIGHT = 1920
DURATION = 40

VOICE = "ur-PK-UzmaNeural"

SCRIPT = """
کیا آپ جانتے ہیں کہ اللہ تعالیٰ کے ہاں نیت کی کتنی اہمیت ہے؟

رسول اللہ صلی اللہ علیہ وسلم نے فرمایا:

اعمال کا دارومدار نیتوں پر ہے، اور ہر شخص کو وہی ملے گا جس کی اس نے نیت کی۔

اس لیے کوئی بھی نیک کام کرنے سے پہلے اپنی نیت درست کریں۔

چاہے صدقہ ہو، نماز ہو یا کسی کی مدد، ہر کام صرف اللہ تعالیٰ کی رضا کے لیے کریں۔

اللہ تعالیٰ ہماری نیتوں کو پاک فرمائے۔ آمین۔

حوالہ: صحیح بخاری، حدیث نمبر 1۔
"""


def make_background():
    image = Image.new("RGB", (WIDTH, HEIGHT))
    draw = ImageDraw.Draw(image)

    # Dark green gradient
    for y in range(HEIGHT):
        shade = int(12 + (y / HEIGHT) * 25)
        draw.line((0, y, WIDTH, y), fill=(5, shade + 30, shade))

    # Decorative mosque domes
    draw.ellipse((250, 1120, 830, 1700), fill=(9, 47, 39))
    draw.rectangle((250, 1400, 830, 1920), fill=(9, 47, 39))

    draw.ellipse((80, 1330, 330, 1580), fill=(8, 42, 35))
    draw.rectangle((80, 1450, 330, 1920), fill=(8, 42, 35))

    draw.ellipse((750, 1330, 1000, 1580), fill=(8, 42, 35))
    draw.rectangle((750, 1450, 1000, 1920), fill=(8, 42, 35))

    # Minarets
    draw.rectangle((120, 900, 190, 1550), fill=(12, 57, 46))
    draw.polygon([(120, 900), (155, 790), (190, 900)], fill=(194, 157, 86))

    draw.rectangle((890, 900, 960, 1550), fill=(12, 57, 46))
    draw.polygon([(890, 900), (925, 790), (960, 900)], fill=(194, 157, 86))

    image.save(BACKGROUND)


def get_font(size):
    paths = [
        "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf",
        "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf",
    ]

    for path in paths:
        if Path(path).exists():
            return ImageFont.truetype(path, size)

    raise FileNotFoundError(
        "Urdu font not found. Install fonts-noto-core."
    )


def make_text_image():
    image = Image.open(BACKGROUND).convert("RGB")
    draw = ImageDraw.Draw(image)

    title_font = get_font(65)
    text_font = get_font(48)
    footer_font = get_font(37)

    gold = (232, 198, 125)
    white = (255, 255, 255)

    def rtl(text):
        return get_display(arabic_reshaper.reshape(text))

    draw.text(
        (WIDTH // 2, 180),
        rtl("اسلامی حدیث"),
        font=title_font,
        fill=gold,
        anchor="mm"
    )

    lines = [
        "اعمال کا دارومدار نیتوں پر ہے",
        "",
        "رسول اللہ صلی اللہ علیہ وسلم نے فرمایا:",
        "",
        "ہر شخص کو وہی ملے گا جس کی اس نے نیت کی۔",
        "",
        "اپنی نیت درست رکھیں اور ہر نیک کام",
        "صرف اللہ تعالیٰ کی رضا کے لیے کریں۔",
        "",
        "اللہ تعالیٰ ہماری نیتوں کو پاک فرمائے۔",
        "آمین",
    ]

    y = 430

    for line in lines:
        if line:
            draw.text(
                (WIDTH // 2, y),
                rtl(line),
                font=text_font,
                fill=white,
                anchor="mm",
                align="center"
            )
        y += 105

    draw.text(
        (WIDTH // 2, 1650),
        rtl("حوالہ: صحیح بخاری، حدیث 1"),
        font=footer_font,
        fill=gold,
        anchor="mm"
    )

    image.save(BACKGROUND)


async def make_voice():
    communicate = edge_tts.Communicate(
        SCRIPT,
        VOICE,
        rate="-5%",
        volume="+0%"
    )
    await communicate.save(str(AUDIO))


def make_video():
    command = [
        "ffmpeg",
        "-y",
        "-loop", "1",
        "-i", str(BACKGROUND),
        "-i", str(AUDIO),
        "-t", str(DURATION),
        "-vf", "scale=720:1280,format=yuv420p",
        "-c:v", "libx264",
        "-preset", "ultrafast",
        "-r", "25",
        "-c:a", "aac",
        "-b:a", "128k",
        "-af", "apad",
        "-shortest",
        "-movflags", "+faststart",
        str(VIDEO)
    ]

    subprocess.run(command, check=True)


async def main():
    print("Creating Islamic background...")
    make_background()

    print("Adding Urdu text...")
    make_text_image()

    print("Creating Urdu voice...")
    await make_voice()

    print("Creating 40-second video...")
    make_video()

    print("SUCCESS! Islamic video created:")
    print(VIDEO)


if __name__ == "__main__":
    asyncio.run(main())
