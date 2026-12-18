# Phân tích và thiết kế: giỏ hàng Hasaki

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| Xem giỏ | `cart`: dict, khóa SKU và giá trị số lượng | Các sản phẩm theo thứ tự thêm lần đầu, dạng `SKU xSỐ`, ngăn cách bằng dấu phẩy; giỏ rỗng in `(trống)` | Không có bẫy dữ liệu |
| `parse_line(text)` | `text`: str, dạng `SKU xSỐ` | Trả tuple `(SKU viết hoa, số lượng int)` | Dòng thiếu `x`, SKU không dài 4–10 ký tự chữ/số, số lượng không phải số nguyên hoặc ngoài 1–50: `Dòng sản phẩm sai dạng: <dòng>` |
| `add_item(cart, text)` | `cart`: dict; `text`: str | Trả `(SKU, số lượng mới)`; SKU mới được thêm cuối, SKU cũ giữ nguyên vị trí | Dòng sai: `Dòng sản phẩm sai dạng: <dòng>`; tổng vượt 50: `Mỗi sản phẩm tối đa 50 cái: <SKU>`; giỏ không đổi khi lỗi |
| `remove_item(cart, sku_text)` | `cart`: dict; `sku_text`: str | Trả số lượng đã bỏ và xóa SKU khỏi giỏ | SKU không có: `Giỏ không có <SKU>` |
| `merge_lines(cart, pasted)` | `cart`: dict; `pasted`: str gồm các dòng cách nhau dấu `;` | Trả số dòng đã gộp; cộng dồn SKU trùng và giữ thứ tự thêm lần đầu | Bất kỳ dòng sai: `Dòng sản phẩm sai dạng: <dòng>`; tổng vượt 50: `Mỗi sản phẩm tối đa 50 cái: <SKU>`; toàn bộ giỏ giữ nguyên nếu có lỗi ở bất kỳ dòng nào |
| `memory_report(sizes)` | `sizes`: iterable các số nguyên dương | Trả list các tuple `(n, byte list, byte set, byte dict)` đo bằng `sys.getsizeof` | Không có bẫy nghiệp vụ; số đo phụ thuộc phiên bản Python và máy chạy |

## 2. Luồng chương trình

- Khởi tạo `cart` bằng dict mẫu: `SRM0101: 2`, `TONER22: 1`.
- Hiển thị menu và nhận lựa chọn từ 1 đến 6.
- Xem giỏ: duyệt `cart.items()` theo thứ tự khóa được thêm lần đầu và in SKU cùng số lượng.
- Thêm sản phẩm: đọc một dòng, chuẩn hóa và kiểm tra bằng `parse_line`; cộng số lượng hiện có; chỉ cập nhật dict nếu tổng không vượt 50.
- Bỏ sản phẩm: chuẩn hóa SKU, kiểm tra khóa có trong dict rồi xóa; nếu không có thì báo lỗi.
- Dán nhiều dòng: tách chuỗi theo `;`; phân tích tất cả dòng và cộng dồn tạm vào dict `pending`; kiểm tra cả số lượng đang có trong giỏ và tổng mới. Chỉ sau khi mọi dòng hợp lệ mới cập nhật `cart`, nhờ đó lỗi giữa chừng không làm thay đổi giỏ.
- Đo bộ nhớ: với từng n trong `(1000, 10000, 100000)`, tạo các container list, set, dict chứa cùng n SKU; gọi `sys.getsizeof` rồi in kết quả.
- Lựa chọn 6 kết thúc chương trình; lựa chọn khác in thông báo menu không hợp lệ và quay lại menu.

## 3. Số đo bộ nhớ trên máy của bạn

Đo trên Python 3.13.5. Các container cùng tham chiếu đến n chuỗi SKU; `sys.getsizeof` chỉ đo vùng chứa trực tiếp, không cộng kích thước các chuỗi được tham chiếu.

| n | list (byte) | set (byte) | dict (byte) |
|---:|---:|---:|---:|
| 1.000 | 8.056 | 32.984 | 26.032 |
| 10.000 | 80.056 | 524.504 | 207.616 |
| 100.000 | 800.056 | 4.194.520 | 3.844.864 |

## 4. Dict so với list các cặp

- Với dict, kiểm tra SKU đã có và đọc/cập nhật số lượng có độ phức tạp trung bình `O(1)`. Khi thêm SKU mới, dict giữ thứ tự thêm khóa; khi cập nhật SKU cũ, khóa vẫn ở vị trí ban đầu.
- Với list các cặp `[SKU, số lượng]`, phải duyệt lần lượt để tìm SKU. Mỗi lần thêm/cập nhật tốn `O(u)` với u là số SKU khác nhau hiện có; nếu liên tục thêm nhiều SKU mới, tổng thời gian có thể đạt `O(u²)`.
- Vì vậy dict phù hợp với giỏ sỉ có nhiều dòng: tra cứu và cộng dồn trung bình `O(1)` cho mỗi lần thêm, thay vì tìm tuyến tính trong list.

## 5. Đánh đổi bộ nhớ và tốc độ

| n | set / list | dict / list |
|---:|---:|---:|
| 1.000 | 4,09 lần | 3,23 lần |
| 10.000 | 6,55 lần | 2,59 lần |
| 100.000 | 5,24 lần | 4,81 lần |

Set và dict dùng nhiều bộ nhớ hơn list vì cần vùng bảng băm và chỗ trống để hỗ trợ tra cứu nhanh. Với n = 100.000, set tốn khoảng 5,24 lần và dict khoảng 4,81 lần bộ nhớ container của list. Tuy nhiên giỏ hàng cần lưu số lượng theo SKU nên set không thay thế được dict. Đổi thêm bộ nhớ để có thao tác tra cứu/cập nhật trung bình `O(1)` là đáng giá trong bài toán này, nhất là khi có 100.000 lần thêm vào 20.000 SKU. Dict vừa lưu được số lượng, vừa giữ thứ tự thêm lần đầu nên là lựa chọn phù hợp.
