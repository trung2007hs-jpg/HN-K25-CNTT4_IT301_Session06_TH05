# Phân tích và thiết kế: sao kê MB Bank

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| Xem sao kê (`latest_first`) | `k`: số nguyên không âm | In tối đa `k` giao dịch mới nhất trước theo dạng `mã \| nội dung \| số tiền`; `k` lớn thì in toàn bộ | `k` sai: `Lỗi: Số giao dịch phải là số nguyên không âm`; lịch sử rỗng thì không in giao dịch |
| Ghi giao dịch (`add_tx`) | Nội dung chuỗi; số tiền chuỗi nguyên có dấu tùy chọn | Thêm giao dịch ở cuối, mã tự sinh, in số tiền có dấu và phân cách hàng nghìn | Nội dung trống: `Lỗi: Nội dung không được để trống`; tiền bằng 0 hoặc không phải số nguyên: `Lỗi: Số tiền phải là số nguyên khác 0 (âm là tiền ra)`; dữ liệu lỗi không đổi lịch sử |
| Quan sát dung lượng (`capacity_steps`) | `n`: số nguyên từ 1 đến 100 | In mốc `(số phần tử, getsizeof)` lúc đầu và mỗi khi dung lượng list đổi | `n` sai: `Lỗi: Số phần tử phải là số nguyên từ 1 đến 100` |
| Đo hiệu năng (`benchmark`) | Các kích thước `n`; số lần đo dương | In thời gian trung bình (ms) của bản `insert(0)` và bản đọc từ cuối | Số lần đo không hợp lệ báo lỗi |
| Thoát | Chọn `5` | In `Cảm ơn quý khách đã sử dụng MB Bank!` rồi kết thúc | Menu không phải số: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`; lựa chọn số ngoài 1–5: `Lựa chọn không hợp lệ.` |

## 2. Luồng chương trình

Tạo lịch sử mẫu, lặp menu đến khi chọn thoát. Mỗi lựa chọn đọc dữ liệu, gọi hàm nghiệp vụ tương ứng và in kết quả; lỗi dữ liệu được báo rõ rồi quay lại menu.

```text
# Đọc sao kê: đi từ giao dịch cuối, thêm tối đa k giao dịch vào kết quả.
# Ghi giao dịch: xác thực nội dung và tiền trước khi thêm vào lịch sử.
# Dung lượng/benchmark: đo bằng dữ liệu mới, không ảnh hưởng lịch sử tài khoản.
```

## 3. insert(0) và đọc từ cuối

`statement_slow` chèn từng giao dịch vào đầu, phải dịch tổng cộng `0 + 1 + ... + (n-1) = n(n-1)/2` tham chiếu; thời gian `O(n²)`. `latest_first` duyệt chỉ số từ cuối về đầu rồi `append`; thời gian `O(n)` khi lấy hết, hoặc `O(min(k,n))` khi lấy `k`; list kết quả dùng `O(min(k,n))` bộ nhớ. Cả hai lần đo dùng cùng dữ liệu đã tạo trước, lấy trung vị 5 lần chạy sau khi làm nóng; số liệu có thể dao động theo tải máy.

| n | insert(0) (ms) | Đọc từ cuối (ms) |
|---:|---:|---:|
| 20.000 | 80,534 | 0,791 |
| 40.000 | 323,034 | 1,955 |
| 80.000 | 1.392,910 | 5,206 |

Khi `n` gấp đôi, bản cũ tăng khoảng 4,0–4,3 lần, gần với `O(n²)`; bản đọc từ cuối tăng khoảng 2,5–2,7 lần, gần với `O(n)`.

## 4. Mốc dung lượng list (n = 40)

| Số phần tử | getsizeof (byte) | Tăng thêm |
|---:|---:|---:|
| 0 | 56 | — |
| 1 | 88 | 32 |
| 5 | 120 | 32 |
| 9 | 184 | 64 |
| 17 | 248 | 64 |
| 25 | 312 | 64 |
| 33 | 376 | 64 |

Đây là số đo trên máy nêu trên; các mốc có thể khác theo Python và máy. `append` tính trung bình vẫn nhanh vì list cấp sẵn dung lượng dư cho nhiều lần thêm. Chỉ khi vùng nhớ đầy mới cần cấp vùng lớn hơn và chép tham chiếu sang; thao tác tốn kém này xảy ra thỉnh thoảng, nên chi phí trung bình của mỗi `append` là `O(1)`.
