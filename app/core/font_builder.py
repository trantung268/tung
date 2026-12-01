"""Build a genuine glyf-based TrueType font from extracted raster masks."""
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from .vectorizer import trace

DESCENDERS = set('gjpqy')
def build_ttf(crops, output, family='AI Font Studio Draft', compose_vietnamese=False):
    if not crops: raise ValueError('Không có glyph để xuất.')
    chars = [c.char for c in crops]
    if any(len(c) != 1 for c in chars) or len(set(chars)) != len(chars):
        raise ValueError('Mỗi mapping phải là một ký tự Unicode duy nhất, không trùng.')
    # Shared scales by category retain the relative proportions within each source sheet.
    caps = [c.bitmap.shape[0] for c in crops if c.char in 'HIE']
    lower = [c.bitmap.shape[0] for c in crops if c.char in 'xno']
    import statistics
    cap_ref = statistics.median(caps or [c.bitmap.shape[0] for c in crops])
    lower_ref = statistics.median(lower or [cap_ref])
    glyphs, metrics, cmap = {}, {}, {}
    empty = TTGlyphPen(None).glyph()
    glyphs['.notdef'] = empty; metrics['.notdef'] = (500, 0)
    glyphs['space'] = empty; metrics['space'] = (300, 0); cmap[32] = 'space'
    for c in crops:
        if c.char == ' ': continue
        name = f'uni{ord(c.char):04X}' if ord(c.char) <= 0xffff else f'u{ord(c.char):X}'
        scale = (500 / lower_ref) if c.char.islower() else (700 / cap_ref)
        baseline = -200 if c.char in DESCENDERS else 0
        glyphs[name] = trace(c.bitmap, scale, 50, baseline)
        metrics[name] = (max(100, round(c.bitmap.shape[1]*scale)+100), 50)
        cmap[ord(c.char)] = name
    if compose_vietnamese:
        # Strip the detached dot only when its separation can be established.
        from .glyph_extractor import runs
        import numpy as np
        source_i = next((c for c in crops if c.char == 'i'), None)
        if source_i is not None:
            segments = runs(np.any(source_i.bitmap > 0, axis=1))
            if len(segments) == 2:
                body = source_i.bitmap[segments[1][0]:segments[1][1], :]
                glyphs['dotlessi'] = trace(body, 500 / lower_ref, 50, 0)
                metrics['dotlessi'] = metrics[cmap[ord('i')]]
                cmap[0x131] = 'dotlessi'
        # Combining marks have zero advance; NFC composites place each explicitly.
        for cp in (0x300,0x301,0x302,0x303,0x306,0x309,0x31b,0x323):
            name = cmap.get(cp)
            if name: metrics[name] = (0, metrics[name][1])
        for glyph in glyphs.values(): glyph.recalcBounds(glyphs)
        from .vietnamese_builder import add_composites
        add_composites(glyphs, metrics, cmap)
    order = list(glyphs)
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(order); fb.setupCharacterMap(cmap); fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics(metrics); fb.setupHorizontalHeader(ascent=1000, descent=-300)
    fb.setupNameTable({'familyName': family, 'styleName': 'Regular', 'uniqueFontIdentifier': family+' Regular 0.1', 'fullName': family+' Regular', 'psName': ''.join(c for c in family if c.isascii() and c.isalnum())+'-Regular', 'version': 'Version 0.1'})
    fb.setupOS2(sTypoAscender=1000, sTypoDescender=-300, usWinAscent=1000, usWinDescent=300, sxHeight=500, sCapHeight=700)
    fb.setupPost(); fb.setupMaxp(); fb.save(output if hasattr(output, "write") else str(output))

def build_otf(crops, output, family='AI Font Studio Draft', compose_vietnamese=False):
    """Build CFF OpenType charstrings, not a renamed TrueType file."""
    import io
    from fontTools.ttLib import TTFont
    from fontTools.pens.t2CharStringPen import T2CharStringPen
    from fontTools.pens.reverseContourPen import ReverseContourPen
    stream = io.BytesIO()
    build_ttf(crops, stream, family, compose_vietnamese)
    stream.seek(0)
    source = TTFont(stream)
    order = source.getGlyphOrder()
    charset = source.getBestCmap()
    hmtx = source['hmtx'].metrics
    source_set = source.getGlyphSet()
    charstrings = {}
    for name in order:
        pen = T2CharStringPen(hmtx[name][0], source_set)
        source_set[name].draw(ReverseContourPen(pen))
        charstrings[name] = pen.getCharString(private=None, globalSubrs=None)
    psname = ''.join(c for c in family if c.isascii() and c.isalnum())+'-Regular'
    fb = FontBuilder(1000, isTTF=False)
    fb.setupGlyphOrder(order); fb.setupCharacterMap(charset)
    fb.setupHorizontalMetrics(hmtx); fb.setupHorizontalHeader(ascent=1000, descent=-300)
    fb.setupNameTable({'familyName':family,'styleName':'Regular','uniqueFontIdentifier':family+' Regular 0.1','fullName':family+' Regular','psName':psname,'version':'Version 0.1'})
    fb.setupOS2(sTypoAscender=1000,sTypoDescender=-300,usWinAscent=1000,usWinDescent=300,sxHeight=500,sCapHeight=700)
    fb.setupPost(); fb.setupCFF(psname, {'FullName':family+' Regular','FamilyName':family,'Weight':'Regular'}, charstrings, {})
    fb.setupMaxp(); fb.save(str(output)); source.close()
