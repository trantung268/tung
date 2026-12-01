"""Create a synthetic sheet; shapes are test data, not a real alphabet."""
from PIL import Image, ImageDraw
import json
from pathlib import Path
root = Path(__file__).resolve().parents[1]
image = Image.new('RGB', (640, 320), 'white')
draw = ImageDraw.Draw(image)
rows = ['ABCDEF', 'GHIJKL', 'MNOPQR', 'STUVWX', 'YZ']
for y, row in enumerate(rows):
    for x, c in enumerate(row):
        left, top = 20+x*100, 10+y*60
        draw.rectangle((left, top, left+44, top+43), fill='black')
        if c in 'ABDOPQR': draw.rectangle((left+12, top+10, left+31, top+31), fill='white')
image.save(root/'sample_images/synthetic_uppercase.png')
(root/'sample_images/synthetic_uppercase.json').write_text(json.dumps({'rows': rows}), encoding='utf8')
