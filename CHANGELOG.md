# Changelog

## 0.3.0 — chọn bốn ảnh dễ hơn
- Thay bước chọn JSON bằng bốn nút chọn ảnh và mẫu ký tự có sẵn; xử lý các ảnh đã chọn trong một lượt.
- Báo lỗi theo ảnh và giữ lại những ảnh tách thành công; yêu cầu xác nhận trước khi thay danh sách glyph đã chỉnh sửa.
- Kiểm thử bốn ảnh tổng hợp, chọn ảnh không hỏi JSON và trường hợp một ảnh bị lỗi. Chưa kiểm thử trực tiếp bốn ảnh của người dùng.

## 0.2.0 — bản thử nghiệm
- Thêm giao diện PySide6 tiếng Việt, nhập nhiều ảnh tuần tự, sửa mapping, xem bitmap, preview Qt và xuất TTF/OTF CFF.
- Thêm lưu/mở project JSON chứa bitmap crop và mapping; ghép composite NFC thử nghiệm theo bounding box.
- Thêm test project, OTF/FreeType, UI offscreen và một số composite. Các giới hạn và phần chưa hoàn thành ghi trong README.
- Chưa kiểm thử Windows, PyInstaller, HarfBuzz hoặc ứng dụng thiết kế.

## 0.1.0
- Pipeline thử nghiệm ảnh → contour → TTF, template JSON, fixture tổng hợp và kiểm thử cơ bản.
