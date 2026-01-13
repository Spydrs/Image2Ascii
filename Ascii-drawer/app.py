from flask import Flask, render_template, request, jsonify
from PIL import Image, ImageOps, ImageEnhance
import numpy as np
import io

app = Flask(__name__)

ASCII_CHARS = np.array(list(
    "@#W$9876543210?!abc;:+=-,._ "
))

# Store last uploaded image in memory
CURRENT_IMAGE = None


def resize_image(image, width):
    width = int(width)
    w, h = image.size
    aspect_ratio = h / w
    height = int(aspect_ratio * width * 0.5)
    return image.resize((width, height))


def preprocess_image(image, brightness, contrast, sharpness):
    image = ImageOps.grayscale(image)
    image = ImageEnhance.Brightness(image).enhance(brightness)
    image = ImageEnhance.Contrast(image).enhance(contrast)
    image = ImageEnhance.Sharpness(image).enhance(sharpness)
    return image


def image_to_ascii(image, width, brightness, contrast, sharpness, invert):
    image = resize_image(image, width)
    image = preprocess_image(image, brightness, contrast, sharpness)

    pixels = np.asarray(image).astype(np.float32)
    pixels = (pixels - pixels.min()) / (pixels.max() - pixels.min() + 1e-6)
    pixels = (pixels * (len(ASCII_CHARS) - 1)).astype(int)

    if invert:
        pixels = (len(ASCII_CHARS) - 1) - pixels

    return "\n".join(
        "".join(ASCII_CHARS[p] for p in row)
        for row in pixels
    )


@app.route("/", methods=["GET", "POST"])
def index():
    global CURRENT_IMAGE

    if request.method == "POST":
        file = request.files.get("image")
        if file:
            CURRENT_IMAGE = Image.open(io.BytesIO(file.read()))

    return render_template("index.html")


@app.route("/render", methods=["POST"])
def render_ascii():
    if CURRENT_IMAGE is None:
        return jsonify({"ascii": ""})

    data = request.json

    ascii_art = image_to_ascii(
        CURRENT_IMAGE,
        width=int(data["width"]),
        brightness=float(data["brightness"]),
        contrast=float(data["contrast"]),
        sharpness=float(data["sharpness"]),
        invert=bool(data["invert"])
    )

    return jsonify({"ascii": ascii_art})


if __name__ == "__main__":
    app.run(debug=True)
