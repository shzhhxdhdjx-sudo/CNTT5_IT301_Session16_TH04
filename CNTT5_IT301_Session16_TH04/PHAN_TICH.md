# PHÂN TÍCH VÀ THIẾT KẾ — VIETJET BOARDING CLI (IT301 - SESSION 16 - TH04)

## 1. Bảng Input / Output & Các Bẫy (Edge Cases)

| Chức năng / Tình huống | Input (kiểu / ví dụ) | Output chuẩn / Thông báo lỗi | Trạng thái danh sách chờ (`passengers`) |
| :--- | :--- | :--- | :--- |
| **1. Xem thứ tự** (bình thường) | Lựa chọn `"1"` | `1. VJ1004 \| Hỗ trợ đặc biệt \| ghế 18B` ... | Không đổi (xếp trên bản sao) |
| **1. Xem thứ tự** (rỗng) | Lựa chọn `"1"` khi `[]` | `Không còn khách chờ` | Vẫn rỗng |
| **2. Check-in** (hợp lệ, viết thường) | `vj1007`, `thường`, `25d` | `Đã check-in VJ1007` | Thêm `["VJ1007", "Thường", "25D"]` |
| **2. Check-in** (Bẫy 2: chuẩn hóa) | `vj1010`, `SKYBOSS`, `3f` | `Đã check-in VJ1010` | Thêm `["VJ1010", "SkyBoss", "3F"]` |
| **2. Check-in** (Bẫy 3: trùng mã vé) | `vj1001` (hoặc `VJ1001`) | `Lỗi: Hành khách đã check-in: VJ1001` | Không đổi |
| **2. Check-in** (Bẫy 3: trùng ghế) | `VJ1008`, `Thường`, `31f` | `Lỗi: Ghế 31F đã có người` | Không đổi |
| **2. Check-in** (sai mã vé) | `ABC123`, `VJ123`, `VJ12345` | `Lỗi: Mã vé phải có dạng VJ và 4 chữ số` | Không đổi |
| **2. Check-in** (sai nhóm) | `VIP`, `Thương gia` | `Lỗi: Nhóm phải là một trong: Hỗ trợ đặc biệt, SkyBoss, Thường` | Không đổi |
| **2. Check-in** (sai ghế) | `0A`, `41B`, `12G`, `F31` | `Lỗi: Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F` | Không đổi |
| **3. Mời khách** (hợp lệ) | `k_text = "2"` | `Mời lên máy bay: VJ1004, VJ1002` | Xóa 2 khách đầu theo thứ tự xếp |
| **3. Mời khách** (Bẫy 4: `k = 0` / âm) | `k_text = "0"` hoặc `"-1"` | `Lỗi: Số khách phải từ 1 đến <n>` | Không đổi |
| **3. Mời khách** (Bẫy 4: `k > n`) | `k_text = "99"` | `Lỗi: Số khách phải từ 1 đến <n>` | Không đổi |
| **3. Mời khách** (Bẫy 4: chữ / rỗng) | `k_text = "abc"` hoặc `""` | `Lỗi: Số khách phải từ 1 đến <n>` | Không đổi |
| **3. Mời khách** (mời hết) | `k_text = "<n>"` | `Mời lên máy bay: ...` | Rỗng (`[]`); lần sau in `Không còn khách chờ` |
| **4. Thoát** | Lựa chọn `"4"` | Dừng vòng lặp menu | Giữ nguyên trạng thái hiện tại |
| **Menu sai** | `"0"`, `"5"`, `"x"` | `Lỗi: Lựa chọn phải từ 1 đến 4` | Không đổi, quay lại menu |

---

## 2. Luồng chương trình & Xử lý 5 bẫy

1. **Khởi tạo:** `passengers = make_passengers()` (6 hành khách mẫu).
2. **Vòng lặp menu (`while True`):**
   * Gọi `show_menu()`, đọc `choice = input("Chọn chức năng (1-4): ").strip()`.
   * **Nhánh `"1"` (Bẫy 5):** Gọi `ordered = boarding_order(passengers)` — **không** gọi `sort()`/`sorted()`, **không** sửa `passengers`. Nếu rỗng in `Không còn khách chờ`, ngược lại in từng dòng đánh số từ `1`.
   * **Nhánh `"2"` (Bẫy 2, 3):** Đọc `ticket`, `group`, `seat`. Gọi `check_in(...)` trong khối `try/except ValueError`. Lỗi in `Lỗi: <msg>`, thành công in `Đã check-in <ticket>`.
   * **Nhánh `"3"` (Bẫy 4):** Nếu `passengers` rỗng in `Không còn khách chờ` và `continue`. Đọc `k_text`, gọi `board(...)` trong khối `try/except ValueError`. Lỗi in `Lỗi: <msg>`, thành công in `Mời lên máy bay: <mã>, <mã>`.
   * **Nhánh `"4"`:** `break`.
   * **Khác:** In `Lỗi: Lựa chọn phải từ 1 đến 4`.

---

## 3. Thiết kế khóa so sánh 3 tiêu chí

Mỗi bản ghi hành khách có dạng `[ticket, group, seat]`. Để so sánh bằng toán tử `<` / `>` chuẩn của Python với:
* **Nhóm ưu tiên tăng dần:** `0` (`Hỗ trợ đặc biệt`) < `1` (`SkyBoss`) < `2` (`Thường`).
* **Hàng ghế giảm dần (Bẫy 1):** đảo dấu `row` từ `parse_seat(seat)` thành `-row` (`-40` đến `-1`), nên hàng `31` (`-31`) đứng trước hàng `12` (`-12`).
* **Chữ ghế tăng dần (Bẫy 1):** `col` (`"A"` < `"B"` < ... < `"F"`), nên `31A` đứng trước `31F`.

Khóa đầy đủ:
```text
key(passenger) = (group_rank(group), -row, col)