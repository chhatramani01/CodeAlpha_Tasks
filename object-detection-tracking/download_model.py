"""
Download the pretrained YOLOv8n ONNX model.

I did not commit the model file to GitHub because it is a 13 MB
binary and GitHub repos get messy with binaries. This script fetches
it from the official Ultralytics GitHub release and checks the
SHA-256 hash so I know the download is not corrupted or changed.

Run once:
    python download_model.py
"""

import hashlib
import urllib.request
from pathlib import Path

MODEL_URL = (
    "https://github.com/ultralytics/assets/releases/download/"
    "v8.4.0/yolov8n.onnx"
)
EXPECTED_SHA256 = (
    "b2bc52f40e8e1c532427d5bde3575a5d5b571b739fab2c6df443733ed1589cbd"
)
MODEL_PATH = Path(__file__).parent / "models" / "yolov8n.onnx"


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)

    if MODEL_PATH.exists() and sha256_of(MODEL_PATH) == EXPECTED_SHA256:
        print(f"Model already downloaded and verified: {MODEL_PATH}")
        return

    print(f"Downloading YOLOv8n ONNX model (~13 MB) from:\n  {MODEL_URL}")
    urllib.request.urlretrieve(MODEL_URL, MODEL_PATH)

    actual = sha256_of(MODEL_PATH)
    if actual != EXPECTED_SHA256:
        print("WARNING: SHA-256 does not match the expected hash.")
        print(f"  expected: {EXPECTED_SHA256}")
        print(f"  got:      {actual}")
        print("The file may be corrupted - delete it and run this again.")
        return

    size_mb = MODEL_PATH.stat().st_size / (1024 * 1024)
    print(f"Done. Saved to {MODEL_PATH} ({size_mb:.1f} MB), hash verified.")


if __name__ == "__main__":
    main()
