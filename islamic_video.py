
import subprocess
import urllib.request
from pathlib import Path
from datetime import date

from PIL import Image, ImageDraw, ImageFont
import arabic_reshaper
from bidi.algorithm import get_display

BASE = Path(__file__).parent
OUTPUT = BASE / "videos"
OUTPUT.mkdir(exist_ok=True)

VIDEO = OUTPUT / "test.mp4"

WIDTH = 1080
HEIGHT = 1920
DURATION = 40
FPS = 30

# Pehli sahih Hadith: Sahih al-Bukhari 1
TITLE = "حدیث نبوی ﷺ"
HADITH_LINES = [
    "اعمال کا دارومدار",
    "نیتوں پر ہے۔"
]
REFERENCE = "صحیح البخاری: 1"

FONT_FILE = BASE / "NotoNastaliqUrdu.ttf"
FONT_URL = (
    "https://raw.githubusercontent.com/google/fonts/main/"
    "ofl/notonastaliqurdu/NotoNastaliqUrdu%5Bwght%5D.ttf"
)


def get_font():
    if FONT_FILE.exists():
        return str(FONT_FILE)

    system_fonts = [
        "/usr/share/fonts/truetype/noto/NotoNastaliqUrdu-Regular.ttf",
        "/usr/share/fonts/truetype/noto/NotoNastaliqUrdu.ttf",
    ]

    for path in system_fonts:
        if Path(path).exists():
            return path

    print("Downloading Urdu Nastaliq font...")
    urllib.request.urlretrieve(FONT_URL, FONT_FILE)
    return str(FONT_FILE)


def urdu(text):
    reshaped = arabic_reshaper.reshape(text)
    return get_display(reshaped)


def choose_background():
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

    day_number = date.today().timetuple().tm_yday
    selected = images[(day_number - 1) % len(images)]

    print("Selected background:", selected.name)
    return selected


def make_video_image():
    background_path = choose_background()

    image = Image.open(background_path).convert("RGB")
    image = image.resize(
        (WIDTH, HEIGHT),
        Image.Resampling.LANCZOS
    )

    draw = ImageDraw.Draw(image, "RGBA")

    # Dark transparent panel
    panel = (65, 490, 1015, 1190)
    draw.rounded_rectangle(
        panel,
        radius=45,
        fill=(0, 25, 18, 205),
        outline=(218, 177, 83, 255),
        width=5
    )

    font_path = get_font()

    title_font = ImageFont.truetype(font_path, 62)
    hadith_font = ImageFont.truetype(font_path, 88)
    ref_font = ImageFont.truetype(font_path, 43)

    # Header
    title = urdu(TITLE)
    draw.text(
        (540, 600),
        title,
        font=title_font,
        fill=(255, 215, 130),
        anchor="mm",
        stroke_width=1,
        stroke_fill=(0, 0, 0)
    )

    # Hadith
    positions = [790, 930]

    for line, y in zip(HADITH_LINES, positions):
        draw.text(
            (540, y),
            urdu(line),
            font=hadith_font,
            fill=(255, 255, 255),
            anchor="mm",
            stroke_width=2,
            stroke_fill=(0, 0, 0)
        )

    # Reference
    draw.text(
        (540, 1090),
        urdu(REFERENCE),
        font=ref_font,
        fill=(255, 215, 130),
        anchor="mm"
    )

    temp_image = OUTPUT / "islamic_video_frame.jpg"
    image.save(temp_image, quality=95)

    return temp_image


def create_video():
    frame = make_video_image()

    command = [
        "ffmpeg",
        "-y",
        "-loop", "1",
        "-framerate", str(FPS),
        "-i", str(frame),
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


if __name__ == "__main__":
    create_video()
