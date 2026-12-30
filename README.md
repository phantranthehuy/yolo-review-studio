# YOLO Review Studio

Ứng dụng web tĩnh để rà soát và chỉnh sửa nhãn bounding box YOLO. Có thể đối chiếu nhãn trước và sau khi sửa, kiểm tra lỗi định dạng và tọa độ, chia ảnh theo thành viên và gộp kết quả kiểm tra.

## Chạy trên máy

Cần Python 3. Từ thư mục gốc của repo, chạy:

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

Mở [YOLO Review Studio](http://127.0.0.1:8000/) trong trình duyệt. Dùng mục 01 để nạp ảnh và nhãn. Khi chia việc, nạp manifest của cả nhóm ở mục 07. Xuất kết quả trước khi đóng trang.

## Cấu trúc

| Đường dẫn | Nội dung |
| --- | --- |
| [src/](src/) | Mẫu HTML, JavaScript và CSS dùng để dựng ứng dụng |
| [config/themes.json](config/themes.json) | Cấu hình giao diện |
| [public/](public/) | Ảnh và biểu tượng dùng khi dựng |
| [tools/build.py](tools/build.py) | Tạo các trang ở thư mục gốc và bản phát hành trong `dist/` |
| [tests/](tests/) | Kiểm thử chia việc và nạp manifest |
| [docs/archive/](docs/archive/) | Hướng dẫn và ghi chú các phiên bản trước |

Chỉnh sửa trong `src/`, `public/` hoặc `config/`, sau đó chạy `python3 tools/build.py`. Commit cả mã nguồn và các tệp do lệnh dựng cập nhật để bản chạy tĩnh đồng bộ với mã nguồn.

## Kiểm thử

Chạy các lệnh sau từ thư mục gốc. Kiểm thử trình duyệt cần Python Playwright, Beautiful Soup và Chromium.

```sh
node --test tests/assignmentEngine.test.cjs
python3 -m pip install playwright beautifulsoup4
python3 -m playwright install chromium
python3 tests/manifestRouter.browser.py
```

## Tài liệu

- [Lịch sử cập nhật](docs/archive/release-history.md)
- [Hướng dẫn chia việc](docs/archive/HUONG_DAN_CHIA_VIEC_07.txt)
- [Hướng dẫn kiểm chéo](docs/archive/HUONG_DAN_KIEM_CHEO_v5.0.txt)
