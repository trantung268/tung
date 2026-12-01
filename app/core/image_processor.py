"""Load and binarize a source image without modifying it."""
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageOps


def load_mask(path: str | Path, threshold: int | None = None):
    with Image.open(path) as source:
        image = ImageOps.exif_transpose(source).convert('RGBA')
        if image.width * image.height > 80_000_000:
            raise ValueError('Ảnh quá lớn (giới hạn 80 triệu pixel).')
        rgba = np.asarray(image)
    alpha = rgba[:, :, 3].astype(np.float32) / 255
    rgb = rgba[:, :, :3].astype(np.float32)
    # Composite transparency against white before identifying the border background.
    rgb = rgb * alpha[:, :, None] + 255 * (1 - alpha[:, :, None])
    gray = cv2.cvtColor(rgb.astype(np.uint8), cv2.COLOR_RGB2GRAY)
    border = np.concatenate((gray[0], gray[-1], gray[:, 0], gray[:, -1]))
    dark_background = np.median(border) < 128
    mode = cv2.THRESH_BINARY if dark_background else cv2.THRESH_BINARY_INV
    if threshold is None:
        _, mask = cv2.threshold(gray, 0, 255, mode | cv2.THRESH_OTSU)
    else:
        if not 0 <= threshold <= 255: raise ValueError('Threshold phải từ 0 đến 255.')
        _, mask = cv2.threshold(gray, threshold, 255, mode)
    return mask
