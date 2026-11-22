# Cập nhật nút Hiện/Ẩn nhãn Trước/Sau — YOLO Review Studio

**Bản đã được build và đồng bộ từ repository bạn gửi.**

## Đã có gì?

Ở mục **Kiểm tra chéo liên nhóm**, hai bộ nhãn hiển thị song song hoặc chồng lên nhau:

- **Trước (Baseline, xanh)**: bật/tắt bounding box, bật/tắt tên class và mã BL.
- **Sau (Nhãn đã sửa của nhóm nguồn, cam)**: bật/tắt bounding box, bật/tắt tên class và mã S.

Mỗi tùy chọn hoạt động độc lập và chỉ tác động đến canvas (không sửa ảnh, nhãn TXT hay file CSV).

## Đã sửa từ ZIP gửi lên

1. `src/scripts/v419IntergroupReview.js` đã có V3 sẵn; không vá lại logic hoặc ghi đè.
2. Chạy `tools/build.py` để **đồng bộ** phiên bản V3 từ `src/` sang `assets/` và `dist/assets/`, đồng thời đồng bộ trang giao diện.
3. Đổi phiên bản đường dẫn JS ở `src/template.html` thành `?v=423-ig-visibility-v3` để tránh trình duyệt dùng bản cũ đã cache.
4. Script V2 cũ có nhánh nhận biết V3, không cố vá lại chữ ký hàm `drawnBox` đã đổi.

## Cách dùng trên Mac

Sau khi giải nén bản ZIP đã sửa, vào thư mục `yolo-review-studio/` rồi chạy:

```bash
python3 tools/build.py
python3 -m http.server 8000
```

Mở `http://localhost:8000` và nhấn `Cmd + Shift + R`. Trong mục Kiểm tra chéo liên nhóm, các checkbox được chèn ngay trước hai canvas.

Nếu bạn đã có bản cục bộ dùng Git, nên **chỉ chép các file sửa** từ gói patch cập nhật vào repository hiện có để không ghi đè `.git`, dữ liệu chưa commit hoặc các thay đổi khác. Mở Terminal tại thư mục `yolo-review-studio` hiện có và chạy:

```bash
git status --short
unzip -o ~/Downloads/ban_va_IG_v3_chi_file_thay_doi.zip -d .
python3 tools/build.py
node --check src/scripts/v419IntergroupReview.js
```

**Trước khi `unzip -o`**, kiểm tra `git status` và sao lưu nếu đã tự chỉnh những tệp cùng tên. Sau đó kiểm tra tại `http://localhost:8000/` và mới commit/push.

## Kiểm tra

```bash
node --check src/scripts/v419IntergroupReview.js
python3 src/scripts/apply_intergroup_before_after_controls_v2.py . --check
```

Bản V2 sẽ thông báo rằng đã có V3, không báo lỗi `JS drawnBox` nữa. Không cần chạy V1.

## Đã xác minh

- Python build hoạt động, 3 bản JS (src/assets/dist) giống hệt nhau.
- `node --check` thành công.
- Bộ kiểm thử phân công hiện có đạt 17/17.
- Kiểm thử Chromium với DOM thật trong gói: 4 ô checkbox thay đổi canvas độc lập; chế độ hai ảnh và chồng ảnh hoạt động; thử nạp một ảnh và hai nhãn giả lập thành công.

Không đẩy ảnh hoặc nhãn giao thông lên GitHub nếu không được phép. Thư mục `.git` của máy bạn không được đóng gói trong bản ZIP xuất ra.
