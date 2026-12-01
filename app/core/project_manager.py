"""Portable JSON project, with bounded base64 PNG glyphs and no executable data."""
import base64, io, json, os, tempfile
import numpy as np
from PIL import Image
from .glyph_extractor import GlyphCrop

MAX_PROJECT_BYTES = 60_000_000

def save(path, crops, family):
    records = []
    for c in crops:
        buf = io.BytesIO(); Image.fromarray(c.bitmap).save(buf, format='PNG')
        records.append({'char':c.char, 'bbox':list(c.bbox), 'png':base64.b64encode(buf.getvalue()).decode('ascii')})
    data = {'schema':1, 'family':family, 'glyphs':records}
    parent = os.path.dirname(os.path.abspath(path))
    fd, temp = tempfile.mkstemp(prefix='.fontproj-', dir=parent)
    try:
        with os.fdopen(fd,'w',encoding='utf-8') as f: json.dump(data,f,ensure_ascii=False)
        os.replace(temp,path)
    finally:
        if os.path.exists(temp): os.unlink(temp)

def load(path):
    if os.path.getsize(path)>MAX_PROJECT_BYTES: raise ValueError('Project quá lớn.')
    with open(path, encoding='utf-8') as f: data=json.load(f)
    if data.get('schema') != 1 or not isinstance(data.get('glyphs'), list) or len(data['glyphs'])>5000: raise ValueError('Định dạng project không được hỗ trợ.')
    crops=[]
    for row in data['glyphs']:
        char=row['char']; bbox=row['bbox']
        if not isinstance(char,str) or len(char)!=1 or len(bbox)!=4 or not all(isinstance(x,int) for x in bbox): raise ValueError('Dữ liệu glyph không hợp lệ.')
        raw=base64.b64decode(row['png'],validate=True)
        with Image.open(io.BytesIO(raw)) as im:
            if im.width*im.height > 4_000_000: raise ValueError('Glyph quá lớn.')
            bitmap=np.array(im.convert('L'))
        crops.append(GlyphCrop(char,tuple(bbox),bitmap))
    return crops, str(data.get('family','AI Font Studio Draft'))
