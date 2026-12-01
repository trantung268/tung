import json
import numpy as np
import pytest
from PIL import Image, ImageDraw
from fontTools.ttLib import TTFont
from app.core.image_processor import load_mask
from app.core.glyph_extractor import extract, MappingError
from app.core.pipeline import run
from app.core.vectorizer import trace

def test_end_to_end_26_and_font_tables(tmp_path):
    out = tmp_path / 'thử nghiệm.ttf'
    crops = run('sample_images/synthetic_uppercase.png', 'sample_images/synthetic_uppercase.json', out)
    assert len(crops) == 26
    font = TTFont(out)
    assert {'glyf','cmap','hmtx','name','OS/2'} <= set(font.keys())
    assert all(ord(c) in font.getBestCmap() for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ')
    assert font['glyf'][font.getBestCmap()[ord('O')]].numberOfContours == 2
    assert font['glyf'][font.getBestCmap()[ord('C')]].numberOfContours == 1
    font.close()
    # Pillow/FreeType can load and render the font as an actual font.
    from PIL import ImageFont
    loaded = ImageFont.truetype(str(out), 36)
    assert loaded.getmask('O').getbbox() is not None

def test_mismatch_stops_without_shifting():
    mask = np.zeros((20,50),dtype=np.uint8)
    mask[2:15,2:7]=255; mask[2:15,20:25]=255
    with pytest.raises(MappingError, match='không tự gán'):
        extract(mask, ['ABC'])

def test_disconnected_dot_grouped_by_column():
    mask = np.zeros((25,30),dtype=np.uint8)
    mask[1:3,5:8]=255; mask[8:20,5:8]=255
    mask[2:20,15:20]=255
    crops = extract(mask, ['iI'], [(0,25)])
    assert len(crops) == 2 and crops[0].bbox == (5,1,8,20)
    assert trace(crops[0].bitmap, 10).numberOfContours == 2

def test_dark_background_and_transparency(tmp_path):
    im = Image.new('RGB',(30,30),'black'); ImageDraw.Draw(im).rectangle((10,10,19,19),fill='white')
    path = tmp_path/'ảnh.png'; im.save(path)
    mask = load_mask(path)
    assert mask[15,15] == 255 and mask[0,0] == 0
    im = Image.new('RGBA',(30,30),(0,0,0,0)); ImageDraw.Draw(im).rectangle((10,10,19,19), fill=(0,0,0,255)); im.save(path)
    mask = load_mask(path)
    assert mask[15,15] == 255 and mask[0,0] == 0

def test_row_bounds_validation():
    with pytest.raises(ValueError): extract(np.zeros((20,20),dtype=np.uint8), ['A'], [(0,21)])
