"""Ahamove Batch Import: hàm nghiệp vụ (không input(), không print())."""
import re


def make_stock():
    """Có sẵn: 5 mã đã có trong hệ thống, theo thứ tự nhập."""
    return ["AH000101", "AH000102", "AH000105", "AH000109", "AH000112"]


def normalize(text):
    """Có sẵn: bỏ khoảng trắng, viết hoa; sai dạng AH + 6 chữ số thì ném ValueError."""
    code = "".join(str(text).split()).upper()
    if not re.fullmatch(r"AH\d{6}", code):
        raise ValueError(f"Mã đơn không hợp lệ: {str(text).strip()}")
    return code


def build_index(stock):
    """Từ list stock dựng tập known và từ điển positions (mã -> vị trí từ 1)."""
    positions = {code: index for index, code in enumerate(stock, start=1)}
    return set(stock), positions


def parse_batch(text):
    """Tách lô theo dấu phẩy, chuẩn hóa từng mã. Lô rỗng hoặc có mã sai thì ném ValueError."""
    parts = str(text).split(",")
    if not any(part.strip() for part in parts):
        raise ValueError("Lô không có mã nào")
    return [normalize(part) for part in parts]      # mã sai (kể cả đoạn rỗng) dừng ngay


def first_duplicate(codes):
    """Lần lặp gặp ĐẦU TIÊN: (vị trí lặp j, vị trí mã trước i, mã), vị trí từ 1; không lặp thì None.
    Duyệt một lượt, tra từ điển trước rồi mới ghi."""
    seen = {}                                        # mã -> vị trí lần gặp đầu tiên
    for position, code in enumerate(codes, start=1):
        if code in seen:
            return position, seen[code], code
        seen[code] = position
    return None


def check_batch(text):
    """Dòng kết quả kiểm tra lô (không nhập vào hệ thống). Lô sai thì ném ValueError."""
    codes = parse_batch(text)
    found = first_duplicate(codes)
    if found is None:
        return f"Lô {len(codes)} mã: không có mã lặp"
    later, earlier, code = found
    return f"Lô {len(codes)} mã: mã thứ {later} lặp lại mã thứ {earlier} ({code})"


def import_batch(stock, known, positions, text):
    """Nhập lô: (list mã đã nhập, list mã bị bỏ theo thứ tự gặp). Lô sai thì không nhập gì.
    Cập nhật song song stock, known, positions."""
    codes = parse_batch(text)                        # kiểm tra cả lô trước khi đổi dữ liệu
    added = []
    skipped = []
    for code in codes:
        if code in known:                            # đã có từ trước hoặc lặp trong chính lô
            skipped.append(code)
        else:
            stock.append(code)
            known.add(code)
            positions[code] = len(stock)
            added.append(code)
    return added, skipped


def find_code(positions, text):
    """Vị trí (từ 1) của mã hoặc None; mã sai dạng thì ném ValueError. Tra từ điển, không duyệt list."""
    return positions.get(normalize(text))
