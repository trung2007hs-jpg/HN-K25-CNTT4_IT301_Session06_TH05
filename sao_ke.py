"""Nghiệp vụ sao kê tài khoản trên ứng dụng MB Bank.

Lịch sử giao dịch là list, cũ trước mới sau; mỗi giao dịch là [mã, nội dung, số tiền] (số tiền âm là tiền ra).
Sao kê hiển thị mới nhất trước.
"""
import sys
import timeit

SAMPLE = [
    ["MB001", "Lương tháng 10", 15000000], ["MB002", "Tiền điện", -650000], ["MB003", "Chuyển khoản cho mẹ", -2000000],
    ["MB004", "Hoàn tiền Shopee", 120000], ["MB005", "Tiền nhà", -4500000],
]


def make_txs():
    """Có sẵn. Trả về bản sao lịch sử mẫu."""
    return [t[:] for t in SAMPLE]


def make_big_txs(n):
    """Có sẵn. Lịch sử giả lập n giao dịch."""
    return [[f"MB{k + 1:06d}", "Giao dịch", (k % 7 - 3) * 10000] for k in range(n)]


def money(amount):
    """Có sẵn. -650000 -> "-650.000đ", 120000 -> "+120.000đ"."""
    return ("+" if amount > 0 else "-") + f"{abs(amount):,}".replace(",", ".") + "đ"


def statement_slow(txs):
    """Có sẵn. Bản cũ: list mọi giao dịch, mới nhất trước, dựng bằng insert(0, ...)."""
    result = []
    for tx in txs:
        result.insert(0, tx)
    return result


def add_tx(txs, content, amount_text):
    """Ghi giao dịch vào cuối, mã "MB" + số thứ tự 3 chữ số (ít nhất). Lỗi (lịch sử giữ nguyên):
    "Nội dung không được để trống", "Số tiền phải là số nguyên khác 0 (âm là tiền ra)"."""
    clean_content = content.strip()
    if not clean_content:
        raise ValueError("Nội dung không được để trống")
    # Chỉ chấp nhận chữ số thập phân, có thể có một dấu ở đầu; xác thực trước khi sửa lịch sử.
    amount_text = amount_text.strip()
    digits = amount_text[1:] if amount_text[:1] in ("+", "-") else amount_text
    if not digits or any(character not in "0123456789" for character in digits):
        raise ValueError("Số tiền phải là số nguyên khác 0 (âm là tiền ra)")
    amount = int(amount_text)
    if amount == 0:
        raise ValueError("Số tiền phải là số nguyên khác 0 (âm là tiền ra)")
    # Độ dài lịch sử xác định mã tiếp theo; mã có tối thiểu ba chữ số.
    transaction = [f"MB{len(txs) + 1:03d}", clean_content, amount]
    txs.append(transaction)
    return transaction


def latest_first(txs, k):
    """List k giao dịch gần nhất, mới nhất trước (k lớn hơn số giao dịch thì trả tất cả). Đọc theo chỉ số từ cuối, dùng append;
    không dùng insert, reverse, [::-1], reversed. Không làm đổi txs."""
    if isinstance(k, bool) or not isinstance(k, int) or k < 0:
        raise ValueError("Số giao dịch phải là số nguyên không âm")
    # Đi ngược từ phần tử mới nhất, chỉ đọc tối đa k giao dịch và tạo list kết quả mới.
    latest = []
    start_index = max(len(txs) - k, 0)
    for index in range(len(txs) - 1, start_index - 1, -1):
        latest.append(txs[index])
    return latest


def capacity_steps(n):
    """Thêm lần lượt n phần tử (số 0) vào một list rỗng; trả về list bộ (số phần tử, sys.getsizeof) tại lúc bắt đầu
    và mỗi khi getsizeof thay đổi (tức là list vừa chuyển sang vùng nhớ lớn hơn)."""
    if isinstance(n, bool) or not isinstance(n, int) or not 1 <= n <= 100:
        raise ValueError("Số phần tử phải là số nguyên từ 1 đến 100")
    # Ghi nhận kích thước list rỗng và chỉ thêm mốc khi append làm getsizeof đổi.
    values = []
    steps = [(0, sys.getsizeof(values))]
    previous_size = sys.getsizeof(values)
    for item_count in range(1, n + 1):
        values.append(0)
        current_size = sys.getsizeof(values)
        if current_size != previous_size:
            steps.append((item_count, current_size))
            previous_size = current_size
    return steps


def benchmark(sizes, number=3):
    """Với từng n trong sizes, trên make_big_txs(n): đo bằng timeit một lần statement_slow và một lần latest_first(txs, n) (ms).
    Trả về list bộ (n, ms bản cũ, ms bản mới)."""
    if number < 1:
        raise ValueError("Số lần đo phải lớn hơn 0")
    # Tạo dữ liệu ngoài vùng đo để thời gian phản ánh riêng thao tác dựng sao kê.
    rows = []
    for size in sizes:
        txs = make_big_txs(size)
        slow_seconds = timeit.timeit(lambda: statement_slow(txs), number=number)
        fast_seconds = timeit.timeit(lambda: latest_first(txs, size), number=number)
        rows.append((size, slow_seconds * 1000 / number, fast_seconds * 1000 / number))
    return rows