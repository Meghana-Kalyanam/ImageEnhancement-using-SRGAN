from flask import Flask, render_template, request, send_file
from basicsr.archs.rrdbnet_arch import RRDBNet
from realesrgan import RealESRGANer
import torch
import io
from PIL import Image
import numpy as np
import logging

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)

# Device configuration
device = 'cuda' if torch.cuda.is_available() else 'cpu'
use_half = device == 'cuda'

# Load Real-ESRGAN model
model_path = r"E:\Ajay\mini project\MiniProject2\RealESRGAN_x4plus.pth"
model = RRDBNet(num_in_ch=3, num_out_ch=3, num_feat=64,
                num_block=23, num_grow_ch=32, scale=4)

upsampler = RealESRGANer(
    scale=4,
    model_path=model_path,
    model=model,
    tile=128,         # Helps reduce memory usage (optional)
    tile_pad=10,
    pre_pad=0,
    half=use_half
)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/enhance', methods=['POST'])
def enhance_image():
    file = request.files.get('image')
    if not file or file.filename == '':
        return 'No image uploaded or selected.', 400

    try:
        with Image.open(file.stream).convert("RGB") as img:
            img_np = np.array(img)

            output, _ = upsampler.enhance(img_np)
            enhanced_img = Image.fromarray(output)

            img_io = io.BytesIO()
            enhanced_img.save(img_io, format='PNG')
            img_io.seek(0)

            return send_file(img_io, mimetype='image/png')

    except Exception as e:
        logging.error(f"Image enhancement failed: {e}")
        return 'Image enhancement failed.', 500

if __name__== '__main__':
    logging.info(f"Starting app on device: {device} (half precision: {use_half})")
    app.run(debug=True)
