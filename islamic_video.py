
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
VOICE = "ur-PK-UzmaNeural"

# Voice text: pronunciation-friendly Urdu
SCRIPT = """
آج ہم ایک بہت اہم حدیث سیکھیں گے۔

ہمارے پیارے نبی، محمد صلی اللہ علیہ وسلم، نے فرمایا:

اعمال کا دارومدار نیتوں پر ہے۔

اور ہر انسان کو وہی ملے گا جس کی اس نے نیت کی۔

اس لیے ہمیں ہر نیک کام صرف اللہ تعالیٰ کی رضا کے لیے کرنا چاہیے۔

چاہے نماز ہو، صدقہ ہو یا کسی کی مدد کرنا۔

اللہ تعالیٰ ہماری نیتوں کو پاک فرمائے۔ آمین۔

یہ حدیث صحیح بخاری میں بیان ہوئی ہے۔
"""

# Exact Urdu text displayed on screen
TEXT_LINES = [
    "آج کی خوبصورت حدیث",
    "",
    "رسول اللہ ﷺ نے فرمایا:",
    "",
    "اعمال کا دارومدار",
    "نیتوں پر ہے۔",
    "",
    "ہر انسان کو وہی ملے گا",
    "جس کی اس نے نیت کی۔",
    "",
    "ہر نیک کام اللہ تعالیٰ",
    "کی رضا کے لیے کریں۔",
    "",
    "اللہ ہماری نیتیں پاک فرمائے",
    "آمین",
]


def find_font():
    candidates = [
        "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf",
        "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]

    for path in candidates:
        if Path(path).exists():
            return path

    raise FileNotFoundError("Urdu font not found")


def shape_text(text):
    if not text:
        return ""
    reshaped = arabic_reshaper.reshape(text)
    return get_display(reshaped)


def make_background():
    image = Image.new("RGB", (WIDTH, HEIGHT), (5, 35, 29))
    draw = ImageDraw.Draw(image)

    # Green background gradient
    for y in range(HEIGHT):
        shade = int(20 + (y / HEIGHT) * 25)
        draw.line(
            (0, y, WIDTH, y),
            fill=(4, shade, shade - 5)
        )

    # Mosque decoration
    draw.ellipse(
        (250, 1250, 830, 1830),
        fill=(9, 48, 39)
    )
    draw.rectangle(
        (250, 1500, 830, 1920),
        fill=(9, 48, 39)
    )

    draw.rectangle(
        (130, 1050, 200, 1600),
        fill=(12, 60, 48)
    )
    draw.polygon(
        [(130, 1050), (165, 940), (200, 1050)],
        fill=(210, 170, 95)
    )

    draw.rectangle(
        (880, 1050, 950, 1600),
        fill=(12, 60, 48)
    )
    draw.polygon(
        [(880, 1050), (915, 940), (950, 1050)],
        fill=(210, 170, 95)
    )

    image.save(BACKGROUND)


def make_urdu_text():
    image = Image.open(BACKGROUND).convert("RGB")
    draw = ImageDraw.Draw(image)

    font_path = find_font()
    title_font = ImageFont.truetype(font_path, 66)
    body_font = ImageFont.truetype(font_path, 53)
    footer_font = ImageFont.truetype(font_path, 39)

    gold = (238, 204, 135)
    white = (255, 255, 255)

    draw.text(
        (WIDTH // 2, 190),
        shape_text("اسلامی حدیث"),
        font=title_font,
        fill=gold,
        anchor="mm"
    )

    y = 390

    for line in TEXT_LINES:
        if line:
            font = footer_font if line == "آمین" else body_font
            color = gold if line in [
                "آج کی خوبصورت حدیث",
                "آمین"
            ] else white

            draw.text(
                (WIDTH // 2, y),
                shape_text(line),
                font=font,
                fill=color,
                anchor="mm"
            )

        y += 100

    draw.text(
        (WIDTH // 2, 1660),
        shape_text("حوالہ: صحیح بخاری، حدیث نمبر 1"),
        font=footer_font,
        fill=gold,
        anchor="mm"
    )

    image.save(BACKGROUND)


async def make_voice():
    speech = edge_tts.Communicate(
        SCRIPT,
        VOICE,
        rate="-12%",
        volume="+0%"
    )
    await speech.save(str(AUDIO))


def make_video():
    command = [
        "ffmpeg",
        "-y",
        "-loop", "1",
        "-i", str(BACKGROUND),
        "-i", str(AUDIO),
        "-vf", "scale=720:1280,format=yuv420p",
        "-t", "40",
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

    print("Writing correct Urdu text...")
    make_urdu_text()

    print("Generating Urdu voice...")
    await make_voice()

    print("Making Islamic video...")
    make_video()

    print("SUCCESS:", VIDEO)


if __name__ == "__main__":
    asyncio.run(main())
