import json
from .image_processor import load_mask
from .glyph_extractor import extract
from .font_builder import build_ttf

def run(image, template, output, family='AI Font Studio Draft'):
    with open(template, encoding='utf-8') as f: config = json.load(f)
    rows = config['rows']
    if not isinstance(rows, list) or not all(isinstance(row, (str, list)) for row in rows): raise ValueError('Template rows không hợp lệ.')
    mask = load_mask(image, config.get('threshold'))
    crops = extract(mask, rows, config.get('row_bounds'))
    build_ttf(crops, output, family)
    return crops
