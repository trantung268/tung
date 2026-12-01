import json, os, tempfile
from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QImage, QPixmap, QFontDatabase, QFont
from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QSplitter, QPushButton, QLabel, QLineEdit, QTextEdit, QTableWidget, QTableWidgetItem, QFileDialog, QMessageBox, QInputDialog, QHeaderView, QAbstractItemView, QCheckBox)
from app.core.image_processor import load_mask
from app.core.glyph_extractor import extract, GlyphCrop
from app.core.font_builder import build_ttf, build_otf
from app.core import project_manager

class ExtractWorker(QThread):
    done = Signal(object)
    failed = Signal(str)
    def __init__(self, image, template):
        super().__init__(); self.image=image; self.template=template
    def run(self):
        try:
            with open(self.template, encoding='utf-8') as f: config=json.load(f)
            self.done.emit(extract(load_mask(self.image,config.get('threshold')),config['rows'],config.get('row_bounds')))
        except Exception as exc: self.failed.emit(str(exc))

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__(); self.crops=[]; self.project_path=None; self.worker=None; self.preview_path=None; self.font_id=None
        self.setWindowTitle('AI Font Studio — bản thử nghiệm'); self.resize(1200,780)
        root=QWidget(); self.setCentralWidget(root); layout=QVBoxLayout(root)
        title=QLabel('AI FONT STUDIO  /  WORKSPACE THỬ NGHIỆM'); title.setStyleSheet('font-size: 18px; font-weight: bold; padding: 8px;'); layout.addWidget(title)
        bar=QHBoxLayout(); layout.addLayout(bar)
        for label,callback in [('Thêm ảnh + template',self.import_sheet),('Mở project',self.open_project),('Lưu project',self.save_project),('Xóa glyph',self.delete_selected),('Xem font',self.preview_font),('Xuất TTF / OTF',self.export_font)]:
            button=QPushButton(label); button.clicked.connect(callback); bar.addWidget(button)
        familyline=QHBoxLayout(); familyline.addWidget(QLabel('Tên font:')); self.family=QLineEdit('AI Font Studio Draft'); familyline.addWidget(self.family); self.compose=QCheckBox('Ghép dấu NFC thử nghiệm'); familyline.addWidget(self.compose); layout.addLayout(familyline)
        split=QSplitter(); layout.addWidget(split,1)
        self.table=QTableWidget(0,4); self.table.setHorizontalHeaderLabels(['Ký tự (sửa trực tiếp)','Unicode','BBox (x0,y0,x1,y1)','Ảnh']); self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch); self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows); self.table.itemChanged.connect(self.mapping_changed); self.table.itemSelectionChanged.connect(self.show_glyph); split.addWidget(self.table)
        panel=QWidget(); pl=QVBoxLayout(panel); split.addWidget(panel); self.image=QLabel('Chọn glyph để xem'); self.image.setAlignment(Qt.AlignmentFlag.AlignCenter); self.image.setMinimumHeight(240); pl.addWidget(self.image)
        pl.addWidget(QLabel('Xem trước bằng font đã tạo (cảnh báo ký tự thiếu bên dưới):')); self.preview=QTextEdit('ABCDEFGHIJKLMNOPQRSTUVWXYZ\nabcdefghijklmnopqrstuvwxyz\n0123456789\nXin chào Việt Nam!'); pl.addWidget(self.preview)
        self.log=QLabel('Tách ảnh dựa vào template. Hãy kiểm tra từng mapping trước khi xuất.'); self.log.setWordWrap(True); layout.addWidget(self.log)
        self.setStyleSheet('QWidget {background:#1a1c22;color:#e8e9ef;font-size:13px;} QPushButton {background:#343949;padding:8px;border:1px solid #515a70;border-radius:4px;} QPushButton:hover {background:#485273;} QLineEdit,QTextEdit,QTableWidget {background:#111318;border:1px solid #393d4b;} QHeaderView::section {background:#303442;padding:6px;}')
    def warn(self,message): QMessageBox.warning(self,'AI Font Studio',message)
    def import_sheet(self):
        if self.worker and self.worker.isRunning(): return
        image,_=QFileDialog.getOpenFileName(self,'Chọn ảnh','','Ảnh (*.png *.jpg *.jpeg *.webp)')
        if not image: return
        template,_=QFileDialog.getOpenFileName(self,'Chọn template JSON','','JSON (*.json)')
        if not template: return
        self.log.setText('Đang tách ảnh…'); self.worker=ExtractWorker(image,template); self.worker.done.connect(self.import_done); self.worker.failed.connect(self.import_failed); self.worker.start()
    def import_done(self,crops):
        existing={c.char for c in self.crops}; duplicates=existing.intersection(c.char for c in crops)
        if duplicates: self.warn('Mapping trùng với glyph đã có: '+''.join(sorted(duplicates))+'. Không thêm ảnh này.'); return
        self.crops.extend(crops); self.refresh(); self.log.setText(f'Đã thêm {len(crops)} glyph. Cần kiểm tra mapping bằng mắt.')
    def import_failed(self,message): self.log.setText('Không thể tách ảnh.'); self.warn(message)
    def refresh(self):
        self.table.blockSignals(True); self.table.setRowCount(len(self.crops))
        for i,c in enumerate(self.crops):
            for j,value in enumerate((c.char,f'U+{ord(c.char):04X}',str(c.bbox),f'{c.bitmap.shape[1]} × {c.bitmap.shape[0]} px')):
                item=QTableWidgetItem(value)
                if j: item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self.table.setItem(i,j,item)
        self.table.blockSignals(False)
    def mapping_changed(self,item):
        if item.column()!=0: return
        value=item.text(); row=item.row()
        if len(value)!=1 or value==' ' or any(c.char==value for i,c in enumerate(self.crops) if i!=row):
            self.warn('Nhập một ký tự duy nhất, không trùng và không phải khoảng trắng.'); self.refresh(); return
        self.crops[row].char=value; self.refresh(); self.log.setText('Đã sửa mapping. Hãy xem lại font sau khi thay đổi.')
    def show_glyph(self):
        row=self.table.currentRow()
        if not 0<=row<len(self.crops): return
        data=self.crops[row].bitmap
        h,w=data.shape; img=QImage(data.data,w,h,data.strides[0],QImage.Format.Format_Grayscale8).copy()
        self.image.setPixmap(QPixmap.fromImage(img).scaled(340,240,Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.SmoothTransformation))
    def delete_selected(self):
        row=self.table.currentRow()
        if 0<=row<len(self.crops): del self.crops[row]; self.refresh(); self.image.clear()
    def save_project(self):
        path,_=QFileDialog.getSaveFileName(self,'Lưu project',self.project_path or '', 'Font project (*.fontproj)')
        if not path:return
        if not path.lower().endswith('.fontproj'):path+='.fontproj'
        try: project_manager.save(path,self.crops,self.family.text()); self.project_path=path; self.log.setText('Đã lưu project (bitmap glyph và mapping).')
        except Exception as e:self.warn(str(e))
    def open_project(self):
        path,_=QFileDialog.getOpenFileName(self,'Mở project','','Font project (*.fontproj)')
        if not path:return
        try: self.crops,family=project_manager.load(path); self.family.setText(family); self.project_path=path; self.refresh(); self.log.setText('Đã mở project.')
        except Exception as e:self.warn(str(e))
    def preview_font(self):
        try:
            if not self.crops: raise ValueError('Chưa có glyph.')
            if self.font_id is not None: QFontDatabase.removeApplicationFont(self.font_id)
            if self.preview_path and os.path.exists(self.preview_path): os.unlink(self.preview_path)
            fd,self.preview_path=tempfile.mkstemp(suffix='.ttf'); os.close(fd)
            # A distinct family prevents stale font cache from being used.
            family='Preview'+os.path.basename(self.preview_path).split('.')[0]
            build_ttf(self.crops,self.preview_path,family,self.compose.isChecked())
            self.font_id=QFontDatabase.addApplicationFont(self.preview_path)
            families=QFontDatabase.applicationFontFamilies(self.font_id)
            if not families: raise ValueError('Không thể nạp font preview.')
            self.preview.setFont(QFont(families[0],24))
            from fontTools.ttLib import TTFont
            with TTFont(self.preview_path) as font: available=set(font.getBestCmap())
            missing=sorted({c for c in self.preview.toPlainText() if not c.isspace() and ord(c) not in available})
            self.log.setText('Glyph thiếu (có thể hiển thị bằng font thay thế): '+''.join(missing) if missing else 'Không phát hiện ký tự thiếu trong nội dung preview.')
        except Exception as e:self.warn(str(e))
    def export_font(self):
        if not self.crops: self.warn('Chưa có glyph.'); return
        text='Đây là font chưa hoàn chỉnh; mapping, dấu và metrics cần kiểm tra. Bạn muốn xuất bản giới hạn?'
        if QMessageBox.question(self,'Xác nhận xuất',text)!=QMessageBox.StandardButton.Yes:return
        path,selected=QFileDialog.getSaveFileName(self,'Xuất font','','TrueType (*.ttf);;OpenType CFF (*.otf)')
        if not path:return
        if not path.lower().endswith(('.ttf','.otf')):path+=('.otf' if 'OpenType' in selected else '.ttf')
        try: (build_otf if path.lower().endswith('.otf') else build_ttf)(self.crops,path,self.family.text(),self.compose.isChecked()); self.log.setText('Đã xuất: '+path)
        except Exception as e:self.warn(str(e))
    def closeEvent(self,event):
        if self.worker and self.worker.isRunning(): self.warn('Đang xử lý ảnh; vui lòng đợi.'); event.ignore(); return
        if self.font_id is not None: QFontDatabase.removeApplicationFont(self.font_id)
        if self.preview_path:
            try:os.unlink(self.preview_path)
            except OSError:pass
        event.accept()
