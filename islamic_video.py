
import subprocess
import urllib.request
from pathlib import Path
from datetime import date

from PIL import Image, ImageDraw, ImageFont, features

BASE = Path(__file__).parent
OUTPUT = BASE / "videos"
OUTPUT.mkdir(exist_ok=True)

VIDEO = OUTPUT / "test.mp4"
FRAME = OUTPUT / "islamic_video_frame.jpg"

WIDTH = 1080
HEIGHT = 1920
DURATION = 40
FPS = 30

# Sahih al-Bukhari, Hadith 1
TITLE = "حدیث نبوی ﷺ"
HADITH_LINES = [
    "اعمال کا دارومدار",
    "نیتوں پر ہے۔"
]
REFERENCE = "صحیح البخاری: حدیث 1"

FONT_FILE = BASE / "NotoNastaliqUrdu.ttf"

FONT_URL = (
    "https://raw.githubusercontent.com/google/fonts/main/"
    "ofl/notonastaliqurdu/NotoNastaliqUrdu%5Bwght%5D.ttf"
)


def check_urdu_support():
    if not features.check_feature("raqm"):
        raise RuntimeError(
            "Pillow mein RAQM support available nahi. "
            "Urdu text sahi render nahi ho sakta."
        )


def get_font():
    if not FONT_FILE.exists():
        print("Downloading Noto Nastaliq Urdu font...")

        request = urllib.request.Request(
            FONT_URL,
            headers={"User-Agent": "Mozilla/5.0"}
        )

        with urllib.request.urlopen(request, timeout=60) as response:
            FONT_FILE.write_bytes(response.read())

    return str(FONT_FILE)


def load_background():
    images = []

    for pattern in (
        "islamic_background_*.jpg",
        "islamic_background_*.jpeg",
        "islamic_background_*.png",
    ):
        images.extend(BASE.glob(pattern))

    images = sorted(set(images))

    if not images:
        raise FileNotFoundError(
            "Root folder mein islamic_background image nahi mili."
        )

    # Har din background list mein se alag image select hogi.
    day_number = date.today().timetuple().tm_yday
    selected = images[(day_number - 1) % len(images)]

    print("Selected background:", selected.name)
    print("Total backgrounds:", len(images))

    return selected


def draw_urdu(draw, position, text, font, fill):
    draw.text(
        position,
        text,
        font=font,
        fill=fill,
        anchor="mm",
        direction="rtl",
        language="ur",
        stroke_width=1,
        stroke_fill=(0, 0, 0, 255)
    )


def make_video_image():
    check_urdu_support()

    background_path = load_background()
    font_path = get_font()

    image = Image.open(background_path).convert("RGB")
    image = image.resize(
        (WIDTH, HEIGHT),
        Image.Resampling.LANCZOS
    )

    draw = ImageDraw.Draw(image, "RGBA")

    # Transparent dark panel
    draw.rounded_rectangle(
        (55, 480, 1025, 1210),
        radius=45,
        fill=(0, 20, 15, 220),
        outline=(220, 180, 90, 255),
        width=5
    )

    title_font = ImageFont.truetype(font_path, 65)
    hadith_font = ImageFont.truetype(font_path, 90)
    reference_font = ImageFont.truetype(font_path, 45)

    # Heading
    draw_urdu(
        draw,
        (540, 620),
        TITLE,
        title_font,
        (255, 215, 130, 255)
    )

    # Hadith lines
    draw_urdu(
        draw,
        (540, 820),
        HADITH_LINES[0],
        hadith_font,
        (255, 255, 255, 255)
    )

    draw_urdu(
        draw,
        (540, 970),
        HADITH_LINES[1],
        hadith_font,
        (255, 255, 255, 255)
    )

    # Reference
    draw_urdu(
        draw,
        (540, 1110),
        REFERENCE,
        reference_font,
        (255, 215, 130, 255)
    )

    image.save(FRAME, quality=95)
    print("Urdu image created:", FRAME)


def create_video():
    make_video_image()

    command = [
        "ffmpeg",
        "-y",
        "-loop", "1",
        "-framerate", str(FPS),
        "-i", str(FRAME),
        "-t", str(DURATION),
        "-vf",
        "scale=1080:1920:force_original_aspect_ratio=increase,"
        "crop=1080:1920,format=yuv420p",
        "-r", str(FPS),
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-crf", "23",
        "-an",
        str(VIDEO)
    ]

    subprocess.run(command, check=True)

    print("Video created successfully:", VIDEO)
    print("Audio: Disabled")


if __name__ == "__main__":
    create_video()
