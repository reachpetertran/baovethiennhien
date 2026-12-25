# baovethiennhien.com – Bảo vệ thiên nhiên

Website tự học miễn phí của **Peter Tran**. Bảo vệ thiên nhiên bắt đầu từ nhà mình: sức khỏe, nguồn nước, không khí, chi phí gia đình; và bài 20 phút học cùng con ngoài trời.

- Hai phần: **Nhà mình và thiên nhiên** (người lớn, 4 nhóm, bài `nl-NN`) và **Học cùng con** (7 mạch, xem `data/mach.yaml`).
- Song ngữ: tiếng Việt ở `/`, tiếng Anh ở `/en/` (bản Việt là bản gốc). Bài Anh ở `content/en/<id>.md`.
- Nội dung: CC BY-NC-SA 4.0 (Peter chọn 17/12/2026). Logo và tên: giữ mọi quyền.
- Không cookie, không theo dõi, không quảng cáo, không tài khoản.
- Khuôn kỹ thuật lấy từ `reachpetertran/hocsauhocrong`, giao diện hệ "Nền", bản phối xanh dương + trắng.

## Build

```
pip install markdown pyyaml cairosvg fonttools
python3 _build/build.py            # bản công khai -> public/ (phải commit cả public/)
python3 _build/build.py --preview  # có cả nháp -> _preview/ (không commit)
# _build/luoi_thuc_an.py: trang mô hình /luoi-thuc-an/ (VI, EN), JS ở assets/luoi-thuc-an.js, build.py tự gọi
# _build/rung_3d.py: trò chơi 3D /rung-ngap-man/ (VI). Mã nguồn ở hocsauonha tro-choi/rung-ngap-man, đóng bằng: node dong.mjs <đường dẫn repo này>
python3 _build/art/logo_art.py     # 3 biến thể logo B1–B3; --chot B2 để xuất bộ logo
```

Cloudflare Pages: build command để trống, output `public`. Push `main` là tự đăng.

Build dừng khi bài định đăng thiếu trường, còn nhãn [Cần kiểm chứng], thiếu bản Anh, hoặc bài người lớn / nhạy cảm chưa có `duyet_ngay`. Nháp nhạy cảm để ở `content/nhap/` (không lên repo).
