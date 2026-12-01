import os
os.environ['QT_QPA_PLATFORM']='offscreen'
from fontTools.ttLib import TTFont
from app.core.pipeline import run
from app.core.font_builder import build_otf
from app.core import project_manager
from app.ui.main_window import MainWindow
from PySide6.QtWidgets import QApplication
from PIL import ImageFont

def test_project_and_cff(tmp_path):
    crops=run('sample_images/synthetic_uppercase.png','sample_images/synthetic_uppercase.json',tmp_path/'test.ttf')
    project_manager.save(tmp_path/'đồ án.fontproj',crops,'Kiểm thử')
    restored,family=project_manager.load(tmp_path/'đồ án.fontproj')
    assert family=='Kiểm thử' and [c.char for c in restored]==[c.char for c in crops]
    assert (restored[0].bitmap==crops[0].bitmap).all()
    out=tmp_path/'test.otf'; build_otf(restored,out)
    font=TTFont(out)
    assert 'CFF ' in font and 'glyf' not in font and font.getBestCmap()[ord('O')]
    font.close(); assert ImageFont.truetype(str(out),36).getmask('O').getbbox()

def test_window_preview(tmp_path):
    app=QApplication.instance() or QApplication([])
    window=MainWindow()
    crops=run('sample_images/synthetic_uppercase.png','sample_images/synthetic_uppercase.json',tmp_path/'test.ttf')
    window.import_done(crops)
    assert window.table.rowCount()==26
    window.preview_font()
    assert window.font_id is not None and 'Glyph thiếu' in window.log.text()
    window.close()

def test_vietnamese_composite_and_zero_width(tmp_path):
    import numpy as np
    from app.core.glyph_extractor import GlyphCrop
    from app.core.font_builder import build_ttf
    glyphs=[]
    for c in 'AĂÂEÊIOÔƠUƯYaăâeêioôơuưy':
        mask=np.zeros((40,30),dtype='uint8'); mask[5:38,4:26]=255
        if c=='i': mask[:]=0; mask[0:4,10:14]=255; mask[10:38,10:14]=255
        glyphs.append(GlyphCrop(c,(0,0,30,40),mask))
    for c in '\u0301\u0300\u0309\u0303\u0323':
        mask=np.zeros((10,12),dtype='uint8'); mask[2:8,2:10]=255
        glyphs.append(GlyphCrop(c,(0,0,12,10),mask))
    out=tmp_path/'viet.ttf'; build_ttf(glyphs,out,compose_vietnamese=True)
    f=TTFont(out); cmap=f.getBestCmap()
    assert all(ord(c) in cmap for c in 'ẤẦẨẪẬẮẰẲẴẶỚỜỞỠỢỨỪỬỮỰíìỉĩị')
    assert f['glyf'][cmap[ord('Ấ')]].isComposite()
    assert f['hmtx'][cmap[0x301]][0]==0
    f.close()
