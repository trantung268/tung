import os
os.environ['QT_QPA_PLATFORM'] = 'offscreen'
from PIL import Image, ImageDraw
from PySide6.QtWidgets import QApplication, QFileDialog
from app.core.sheet_presets import PRESETS
from app.ui.main_window import MainWindow, ExtractWorker


def make_sheet(path, rows):
    image=Image.new('L',(360, len(rows)*50+10),255)
    draw=ImageDraw.Draw(image)
    for row_index,row in enumerate(rows):
        for i in range(len(row)):
            x=10+i*30; y=10+row_index*50
            draw.rectangle((x,y,x+15,y+25),fill=0)
    image.save(path)


def test_four_presets_processed_without_external_json(tmp_path):
    app=QApplication.instance() or QApplication([])
    sheets={}
    for key,(_,rows) in PRESETS.items():
        path=tmp_path/(key+'.png'); make_sheet(path,rows); sheets[key]=str(path)
    worker=ExtractWorker(sheets); received=[]
    worker.done.connect(lambda glyphs, failures: received.append((glyphs,failures)))
    worker.run()
    glyphs,failures=received[0]
    assert not failures
    assert [c.char for c in glyphs] == [c for _,rows in PRESETS.values() for row in rows for c in row]


def test_select_image_never_requests_json(tmp_path,monkeypatch):
    app=QApplication.instance() or QApplication([])
    window=MainWindow(); path=tmp_path/'ảnh hoa.png'
    make_sheet(path,PRESETS['uppercase'][1]); calls=[]
    def choose(*args):
        calls.append(args); return str(path), 'Ảnh'
    monkeypatch.setattr(QFileDialog,'getOpenFileName',choose)
    window.choose_sheet('uppercase')
    assert len(calls)==1 and window.sheet_paths['uppercase']==str(path)
    assert window.sheet_labels['uppercase'].text()=='ảnh hoa.png'
    window.close()


def test_failed_sheet_is_reported_without_invalid_mapping(tmp_path):
    app=QApplication.instance() or QApplication([])
    valid=tmp_path/'valid.png'; make_sheet(valid,PRESETS['uppercase'][1])
    bad=tmp_path/'bad.png'; make_sheet(bad,['ABC'])
    worker=ExtractWorker({'uppercase':str(valid),'lowercase':str(bad)}); received=[]
    worker.done.connect(lambda glyphs,failures: received.append((glyphs,failures)))
    worker.run(); glyphs,failures=received[0]
    assert len(glyphs)==26 and len(failures)==1 and 'thường' in failures[0]
