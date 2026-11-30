import socket
import subprocess
import sys
from pathlib import Path

from flask import Flask, jsonify, send_file
from PIL import Image

app = Flask(__name__)
IMAGE = Path("/tmp/lab05.png")
PREVIEW = Path("/tmp/lab05-preview.png")


def dimensions(path):
    with Image.open(path) as image:
        return list(image.size)


@app.get("/")
def index():
    return """
    <!doctype html>
    <html lang="ru">
    <meta charset="utf-8">
    <title>Лабораторная №5</title>
    <style>
      body {font-family: sans-serif; max-width: 1000px; margin: 30px auto;}
      img {max-width: 100%; height: auto; border: 1px solid #ddd;}
    </style>
    <h1>Hello AppSec World</h1>
    <h2>Изображение Pygame</h2>
    <img src="/image" alt="Исходное изображение">
    <h2>Миниатюра Pillow</h2>
    <img src="/preview" alt="Уменьшенное изображение">
    </html>
    """


@app.get("/health")
def health():
    ready = IMAGE.is_file() and PREVIEW.is_file()
    return jsonify(ready=ready), 200 if ready else 503


@app.get("/info")
def info():
    return jsonify(
        hostname=socket.gethostname(),
        image_size=dimensions(IMAGE),
        preview_size=dimensions(PREVIEW),
    )


@app.get("/image")
def original_image():
    return send_file(IMAGE, mimetype="image/png")


@app.get("/preview")
def preview_image():
    return send_file(PREVIEW, mimetype="image/png")


if __name__ == "__main__":
    script = Path(__file__).with_name("pygamesteel_fixed.py")
    subprocess.run(
        [sys.executable, str(script), "--output", str(IMAGE)],
        check=True,
        timeout=30,
    )
    app.run(host="0.0.0.0", port=8000)
