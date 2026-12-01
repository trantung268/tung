# AI Font Studio — bản thử nghiệm 0.3

**Đây chưa phải V1.0, chưa phù hợp để tạo font hoàn chỉnh dùng trong thiết kế.** Ứng dụng thử nghiệm offline bằng tiếng Việt, có giao diện PySide6 và pipeline bitmap → vector → font. Xem giới hạn bên dưới trước khi dùng.

## Cài đặt Windows

1. Cài Python 3.11 64-bit từ python.org, bật thêm Python vào PATH.
2. Giải nén mã nguồn, mở thư mục `AI-Font-Studio`, chạy `setup.bat`. Bước cài thư viện cần Internet; sau khi cài, xử lý font chạy offline.
3. Chạy `run.bat` để mở giao diện. `build.bat` yêu cầu bộ thư viện đã cài và thử tạo EXE bằng PyInstaller. Script build chưa được kiểm thử trên Windows.

Trên Linux, tạo virtualenv, chạy `pip install -r requirements.txt`, sau đó `python desktop.py`. Kiểm thử: `python -m pytest -q`.

## Dùng bản thử nghiệm

- Nhấn từng nút **Chọn ảnh chữ HOA**, **chữ thường**, **Số và ký hiệu**, **Chữ và dấu tiếng Việt** để chọn tối đa bốn ảnh. Sau đó bấm **Tách các ảnh đã chọn**. Mẫu ký tự đã có sẵn; không cần chọn file JSON. Bạn có thể thử ảnh `sample_images/synthetic_uppercase.png` ở ô chữ HOA. Đây là hình tổng hợp để kiểm thử.
- Chọn glyph trong bảng để xem bitmap; sửa trực tiếp ô ký tự nếu gán sai. **Lưu project** lưu các bitmap đã crop và mapping trong JSON `.fontproj`; **Mở project** đọc lại. Không sử dụng pickle. Project chưa lưu ảnh gốc, template hay cài đặt ghép dấu.
- **Xem font** tạo TTF tạm thời và nạp bằng Qt. Dòng cảnh báo cho biết những ký tự trong văn bản không có trong font; Qt có thể dùng font thay thế cho các ký tự này. Bấm xem lại sau mỗi lần sửa hoặc thay nội dung văn bản.
- **Xuất TTF / OTF** xuất font thử nghiệm sau khi xác nhận. OTF chứa CFF thật, không chỉ đổi phần mở rộng. Kiểm tra đường dẫn trước khi xuất vì file cùng tên có thể bị ghi đè. Font không được cài đặt tự động.
- Tùy chọn **Ghép dấu NFC thử nghiệm** tạo một số composite từ glyph gốc và các dấu Unicode đã nhập. Phải có các chữ gốc `ĂÂÊÔƠƯ` và chữ thường tương ứng cùng các dấu kết hợp sắc, huyền, hỏi, ngã, nặng để tạo các nhóm đó. Dấu được căn dựa trên bounding box, không kiểm tra chồng nét. Với i, chỉ bỏ chấm nếu xác định được chấm tách rời. Ký tự chưa đủ thành phần sẽ không được tạo. Không phải hỗ trợ tiếng Việt đầy đủ.

## Template

Ví dụ `{"rows": ["ABCDEF", "GHIJKL"]}`. Mỗi chuỗi là một hàng và thứ tự phải đúng. Cũng có thể dùng mảng ký tự. Khi dấu tách rời tạo ra nhiều vùng hàng, thêm `"row_bounds": [[0, 100], [100, 200]]` (pixel, đầu gồm/cuối không gồm). `threshold` tùy chọn từ 0 đến 255, mặc định dùng Otsu. Template tiếng Việt chỉ là điểm bắt đầu, có ký tự vùng riêng U+E000 dành cho thanh ngang. Phải tự chỉnh ranh giới, thứ tự theo ảnh thực tế.

Tách hàng/cột dựa trên khoảng trống; nét chạm nhau hoặc chi tiết nằm lệch ngoài cột có thể làm thất bại. Số vùng khác template sẽ dừng, không tự dịch mapping. Số vùng đúng **không đảm bảo mapping đúng**. Ảnh mẫu do người dùng gửi chưa được xử lý hay kiểm thử trực tiếp trong bản này.

## Đã kiểm thử

Các test tổng hợp kiểm tra tách bốn ảnh tổng hợp, chọn ảnh không yêu cầu JSON, dừng khi sai số vùng, xử lý nền, lỗ trong glyph, font TTF/CFF mở lại và render bằng FreeType, lưu/mở project, giao diện Qt ở chế độ offscreen, và ghép một số composite NFC. Chưa kiểm thử Windows, HarfBuzz, Photoshop, Illustrator hay Word. Kiểm thử tổng hợp không đảm bảo chất lượng font thiết kế.

## Hạn chế còn lại

- Chưa có sửa crop/box bằng giao diện, merge/split, thay ảnh glyph, editor vector, so sánh overlay, undo/redo, điều chỉnh metrics hay kerning.
- Chưa có GPOS mark-to-base / mark-to-mark, hỗ trợ NFD đáng tin cậy, anchor, chỉnh dấu, kiểm tra va chạm hay bảo đảm đủ 134 ký tự tiếng Việt. Không tuyên bố tiếng Việt hoàn chỉnh.
- Vector là các đoạn thẳng, chưa fit Bézier và chưa có các điều khiển smoothing, fidelity hay corner. Metrics và vị trí dấu chỉ là ước lượng; `.notdef` trống.
- Chưa có kiểm tra tự động chất lượng ảnh, self-intersection và lỗi outline đầy đủ; chưa có SVG, progress thực tế/cancel, autosave, recent projects hay nhiều cài đặt xuất.
- Có thể chọn tối đa bốn ảnh và xử lý cùng lượt. Mẫu số và ký hiệu được sắp theo ảnh tham khảo, có thể không khớp các ảnh khác. Khi sai số vùng, ảnh đó bị bỏ qua và hiển thị lỗi; có thể các ảnh thực tế cần tách thủ công mà bản này chưa hỗ trợ. Không nhận diện OCR hoặc phục hồi ký tự thiếu. Chưa có AI.
- EXE và các script Windows chưa được kiểm thử trên Windows. Project hiện chỉ lưu bitmap crop, mapping và tên font, không phải mọi dữ liệu theo yêu cầu V1.0.

## Kế hoạch còn lại

Hoàn thiện chỉnh crop/mapping và metrics, hệ thống marks/anchors + GPOS và kiểm tra shaping, chỉnh dấu và collision, editor/preview, lưu project đầy đủ, kiểm thử với ảnh thật và đóng gói trên Windows. Chỉ gọi là V1.0 khi các tiêu chí trong brief đều được xác minh.
