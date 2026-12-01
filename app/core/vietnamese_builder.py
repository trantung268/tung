"""Generate provisional NFC composites from supplied Vietnamese bases and marks.

Positioning is a bounding-box heuristic and must be checked visually.
"""
import unicodedata
from fontTools.pens.ttGlyphPen import TTGlyphPen

TONE_MARKS = ('\u0301','\u0300','\u0309','\u0303','\u0323')
STRUCTURE_MARKS = ('\u0302','\u0306','\u031b')
BASES = 'AĂÂEÊIOÔƠUƯY' + 'aăâeêioôơuưy'

def add_composites(glyphs, metrics, cmap):
    made=[]
    for base in BASES:
        base_name=cmap.get(ord(base))
        if not base_name: continue
        for mark in TONE_MARKS:
            target=unicodedata.normalize('NFC',base+mark)
            if len(target)!=1 or ord(target) in cmap: continue
            mark_name=cmap.get(ord(mark))
            if not mark_name: continue
            # A dotted lowercase i requires a dotless base; don't create a wrong glyph.
            draw_base = 'dotlessi' if base=='i' else base_name
            if draw_base not in glyphs: continue
            b=glyphs[draw_base]; m=glyphs[mark_name]
            if not hasattr(b,'xMin') or not hasattr(m,'xMin'): continue
            dx=round((b.xMin+b.xMax-m.xMin-m.xMax)/2)
            dy=round((b.yMin-60-m.yMax) if mark=='\u0323' else (b.yMax+60-m.yMin))
            name=f'uni{ord(target):04X}'
            pen=TTGlyphPen(glyphs); pen.addComponent(draw_base,(1,0,0,1,0,0)); pen.addComponent(mark_name,(1,0,0,1,dx,dy))
            glyphs[name]=pen.glyph(); metrics[name]=metrics[base_name]; cmap[ord(target)]=name; made.append(target)
    return made
