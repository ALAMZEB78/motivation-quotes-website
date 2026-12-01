
import os
import sys
import requests
from pathlib import Path

TOKEN_URL = os.environ["TIKTOK_TOKEN_URL"]
WORKER_SECRET = os.environ["TIKTOK_WORKER_SECRET"]

VIDEO_PATH = Path("videos/test.mp4")

API = "https://open.tiktokapis.com/v2"


def check_response(response):
    if not response.ok:
        print("HTTP STATUS:", response.status_code)
        print("TIKTOK ERROR DETAILS:", response.text)
        response.raise_for_status()

    data = response.json()

    error = data.get("error", {})
    if error.get("code") != "ok":
        raise RuntimeError(f"TikTok API Error: {data}")

    return data

def main():
    if not VIDEO_PATH.exists():
        sys.exit(f"Video not found: {VIDEO_PATH}")

    video = VIDEO_PATH.read_bytes()
    size = len(video)

    if size > 64 * 1024 * 1024:
        sys.exit("Test video must be 64 MB or smaller.")

    print("Getting TikTok access token...")

    token_response = requests.get(
        TOKEN_URL,
        headers={"Authorization": f"Bearer {WORKER_SECRET}"},
        timeout=30
    )
    token_response.raise_for_status()

    access_token = token_response.json()["access_token"]

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }

    print("Checking TikTok creator information...")

    creator_response = requests.post(
        f"{API}/post/publish/creator_info/query/",
        headers=headers,
        json={},
        timeout=30
    )

    creator = check_response(creator_response)["data"]

    privacy_options = creator.get("privacy_level_options", [])

    if "SELF_ONLY" not in privacy_options:
        sys.exit(
            "SELF_ONLY is not available for this account. "
            f"Available options: {privacy_options}"
        )

    print("Creator:", creator.get("creator_username", "TikTok user"))
    print("Privacy options:", privacy_options)

    print("Starting Direct Post...")

    caption = (
        "Never give up. Keep working hard and believe in yourself. "
        "#Motivation #NeverGiveUp #SuccessMindset"
    )

    init_response = requests.post(
        f"{API}/post/publish/video/init/",
        headers=headers,
        json={
            "post_info": {
                "title": caption,
                "privacy_level": "SELF_ONLY"
            },
            "source_info": {
                "source": "FILE_UPLOAD",
                "video_size": size,
                "chunk_size": size,
                "total_chunk_count": 1
            }
        },
        timeout=60
    )

    result = check_response(init_response)["data"]

    upload_url = result["upload_url"]
    publish_id = result["publish_id"]

    print("Uploading video...")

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

    upload_response.raise_for_status()

    print("Video sent to TikTok.")
    print("Publish ID:", publish_id)

    print("Checking publishing status...")

    status_response = requests.post(
        f"{API}/post/publish/status/fetch/",
        headers=headers,
        json={"publish_id": publish_id},
        timeout=30
    )

    status_response.raise_for_status()
    print("TikTok status response:")
    print(status_response.text)


if __name__ == "__main__":
    main()
