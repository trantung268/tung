"""Conservative projection segmentation. Never guesses labels on count mismatch."""
from dataclasses import dataclass
import numpy as np

@dataclass
class GlyphCrop:
    char: str
    bbox: tuple[int, int, int, int]
    bitmap: np.ndarray

class MappingError(ValueError): pass

def runs(values):
    v = np.pad(np.asarray(values, dtype=np.int8), (1, 1))
    d = np.diff(v)
    return list(zip(np.flatnonzero(d == 1).tolist(), np.flatnonzero(d == -1).tolist()))

def extract(mask, rows, row_bounds=None):
    """Rows are sequences of labels. Optional bounds are [top,bottom) per row.

    Projection cannot disambiguate touching characters or accidental extra marks;
    in such cases it stops instead of silently shifting the mapping.
    """
    if mask.ndim != 2: raise ValueError('Ảnh nhị phân phải có hai chiều.')
    if row_bounds is None:
        row_bounds = runs(np.any(mask > 0, axis=1))
        # Detached dots and accents can create several horizontal runs in one row.
        # Use the largest whitespace gaps as row separators; column counts are
        # still checked below, and all generated mappings need visual review.
        if len(row_bounds) > len(rows) and rows:
            gaps = [(row_bounds[i + 1][0] - row_bounds[i][1], i) for i in range(len(row_bounds) - 1)]
            boundaries = set(i for _, i in sorted(gaps, reverse=True)[:len(rows)-1])
            combined = []
            start = row_bounds[0][0]
            for i, (_, end) in enumerate(row_bounds):
                if i in boundaries or i == len(row_bounds) - 1:
                    combined.append((start, end))
                    if i + 1 < len(row_bounds): start = row_bounds[i + 1][0]
            row_bounds = combined
    if len(row_bounds) != len(rows):
        raise MappingError(f'Có {len(row_bounds)} vùng hàng, template yêu cầu {len(rows)}. Hãy chỉ định ranh giới hàng.')
    h, w = mask.shape
    result = []
    previous = 0
    for index, (labels, bounds) in enumerate(zip(rows, row_bounds)):
        y0, y1 = bounds
        if not (0 <= y0 < y1 <= h and y0 >= previous): raise ValueError('Ranh giới hàng không hợp lệ hoặc chồng nhau.')
        previous = y1
        band = mask[y0:y1]
        columns = runs(np.any(band > 0, axis=0))
        if len(columns) != len(labels):
            raise MappingError(f'Hàng {index+1}: tìm thấy {len(columns)} vùng, cần {len(labels)}; không tự gán mapping.')
        for char, (x0, x1) in zip(labels, columns):
            yruns = np.flatnonzero(np.any(band[:, x0:x1] > 0, axis=1))
            top, bottom = y0 + int(yruns[0]), y0 + int(yruns[-1]) + 1
            result.append(GlyphCrop(char, (x0, top, x1, bottom), mask[top:bottom, x0:x1].copy()))
    return result
