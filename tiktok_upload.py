
import os
import sys
import requests
from pathlib import Path

TOKEN_URL = os.environ["TIKTOK_TOKEN_URL"]
WORKER_SECRET = os.environ["TIKTOK_WORKER_SECRET"]

VIDEO_PATH = Path("videos/test.mp4")

def main():
    if not VIDEO_PATH.exists():
        sys.exit("ERROR: videos/test.mp4 not found.")

    video = VIDEO_PATH.read_bytes()
    size = len(video)

    if size == 0:
        sys.exit("ERROR: Video file is empty.")

    if size > 64 * 1024 * 1024:
        sys.exit("ERROR: Test video must be 64 MB or smaller.")

    print("Getting TikTok access token...")

    token_response = requests.get(
        TOKEN_URL,
        headers={
            "Authorization": f"Bearer {WORKER_SECRET}"
        },
        timeout=30
    )

    token_response.raise_for_status()
    access_token = token_response.json()["access_token"]

    print("TikTok token received.")

    print("Starting TikTok video upload...")

    init_response = requests.post(
        "https://open.tiktokapis.com/v2/post/publish/inbox/video/init/",
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        },
        json={
            "source_info": {
                "source": "FILE_UPLOAD",
                "video_size": size,
                "chunk_size": size,
                "total_chunk_count": 1
            }
        },
        timeout=60
    )

    init_response.raise_for_status()
    result = init_response.json()

    if result.get("error", {}).get("code") != "ok":
        sys.exit("TikTok initialization failed: " + str(result))

    upload_url = result["data"]["upload_url"]
    publish_id = result["data"]["publish_id"]

    print("Uploading video file...")

    upload_response = requests.put(
        upload_url,
        headers={
            "Content-Type": "video/mp4",
            "Content-Length": str(size),
            "Content-Range": f"bytes 0-{size - 1}/{size}"
        },
        data=video,
        timeout=300
    )

    if upload_response.status_code != 201:
        sys.exit(
            "Video upload failed: " +
            str(upload_response.status_code) +
            " " + upload_response.text
        )

    print("VIDEO UPLOADED SUCCESSFULLY!")
    print("Publish ID:", publish_id)
    print("Check your TikTok Inbox for the uploaded draft.")

if __name__ == "__main__":
    main()
