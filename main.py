import argparse
import sys
from app.core.pipeline import run

def main():
    parser = argparse.ArgumentParser(description='AI Font Studio Phase 1: chuyển ảnh bảng ký tự thành font TTF thử nghiệm.')
    parser.add_argument('image', help='Ảnh PNG/JPG/WEBP')
    parser.add_argument('template', help='Template JSON')
    parser.add_argument('output', help='Đường dẫn TTF')
    parser.add_argument('--family', default='AI Font Studio Draft')
    args = parser.parse_args()
    try:
        glyphs = run(args.image, args.template, args.output, args.family)
        print(f'Đã tạo {args.output}: {len(glyphs)} glyph. Hãy kiểm tra mapping và hình dạng trước khi sử dụng.')
    except Exception as e:
        print(f'Không thể tạo font: {e}', file=sys.stderr); return 1
    return 0
if __name__ == '__main__': sys.exit(main())
