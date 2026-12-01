"""Trace all contours including holes into closed TrueType outlines."""
import cv2
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.reverseContourPen import ReverseContourPen

def trace(bitmap, scale, x_offset=50, baseline=0, simplify=0.3):
    contours, hierarchy = cv2.findContours(bitmap.copy(), cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
    pen = TTGlyphPen(None)
    if hierarchy is None: return pen.glyph()
    h = bitmap.shape[0]
    for i, contour in enumerate(contours):
        if len(contour) < 3: continue
        if simplify > 0: contour = cv2.approxPolyDP(contour, simplify, True)
        pts = contour[:, 0, :]
        if len(pts) < 3: continue
        depth, parent = 0, hierarchy[0][i][3]
        while parent != -1:
            depth += 1; parent = hierarchy[0][parent][3]
        coords = [(round(x_offset + int(x)*scale), round(baseline + (h-int(y))*scale)) for x,y in pts]
        # TrueType outer contours clockwise and holes counterclockwise in y-up coordinates.
        area = sum(coords[j][0]*coords[(j+1)%len(coords)][1]-coords[(j+1)%len(coords)][0]*coords[j][1] for j in range(len(coords)))
        if (depth % 2 == 0 and area > 0) or (depth % 2 == 1 and area < 0): coords.reverse()
        pen.moveTo(coords[0])
        for p in coords[1:]: pen.lineTo(p)
        pen.closePath()
    return pen.glyph()
