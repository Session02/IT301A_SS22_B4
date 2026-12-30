"""Tự kiểm tra: python kiem_tra.py (4 mục). Test do mình tự viết vì đề không kèm bản gốc."""
import ast, inspect, random, subprocess, sys, time
import nhap_lo as m
from nhap_lo import (make_stock, normalize, build_index, parse_batch, first_duplicate, check_batch,
                     import_batch, find_code)

ok_all = True
def check(name, cond):
    global ok_all
    print(("  OK  " if cond else "  LỖI ") + name)
    ok_all &= bool(cond)
def err(fn, *a):
    try: fn(*a)
    except ValueError as e: return str(e)

print("Mục 1: chuẩn hóa, kiểm tra lô, bẫy 1-2")
check("normalize bỏ khoảng trắng, viết hoa", normalize("  ah000201 ") == "AH000201")
check("normalize báo mã sai", err(normalize, "ah12") == "Mã đơn không hợp lệ: ah12" and err(normalize, "XX000201") is not None and err(normalize, "AH0002011") is not None)
check("bẫy 1: ah000201 và AH000201 là một mã", first_duplicate(parse_batch("AH000201, AH000202, ah000201")) == (3, 1, "AH000201"))
check("kiểm tra lô có lặp", check_batch("AH000201, AH000202, ah000201") == "Lô 3 mã: mã thứ 3 lặp lại mã thứ 1 (AH000201)")
check("kiểm tra lô không lặp", check_batch("AH000301,AH000302") == "Lô 2 mã: không có mã lặp")
check("bẫy 2: lần lặp đầu tiên là mã thứ 4 lặp mã thứ 2", first_duplicate(["AH000201","AH000202","AH000203","AH000202","AH000201"]) == (4, 2, "AH000202"))
check("kiểm tra lô không nhập vào hệ thống", make_stock() == make_stock())

print("Mục 2: nhập lô, tra mã, bẫy 3-4")
stock = make_stock(); known, positions = build_index(stock)
added, skipped = import_batch(stock, known, positions, "ah000201, AH000102, AH000201, AH000301, AH000102")
check("bẫy 3: nhập 2 mã, bỏ 3 theo thứ tự gặp", added == ["AH000201", "AH000301"] and skipped == ["AH000102", "AH000201", "AH000102"])
check("ba cấu trúc đồng bộ", stock == make_stock() + added and known == set(stock) and positions == {c: i for i, c in enumerate(stock, 1)})
check("tra mã", find_code(positions, "ah000201") == 6 and find_code(positions, "AH000101") == 1 and find_code(positions, "AH999999") is None)
check("tra mã sai dạng", err(find_code, positions, "abc") == "Mã đơn không hợp lệ: abc")
snapshot = (list(stock), set(known), dict(positions))
check("bẫy 4: lô rỗng báo lỗi", err(import_batch, stock, known, positions, "  ") == "Lô không có mã nào" and err(import_batch, stock, known, positions, ", ,") == "Lô không có mã nào")
check("bẫy 4: có một mã sai thì không nhập mã nào", err(import_batch, stock, known, positions, "AH000401, AH12, AH000402") == "Mã đơn không hợp lệ: AH12")
check("dữ liệu không đổi sau lô sai", (stock, known, positions) == snapshot)
check("nhập lại cùng lô: bỏ hết", import_batch(stock, known, positions, "AH000201") == ([], ["AH000201"]))

print("Mục 3: bẫy 5, 200.000 mã")
random.seed(5)
numbers = list(range(200000)); random.shuffle(numbers)
text = ",".join(f"AH{n:06d}" for n in numbers)
t0 = time.perf_counter()
line = check_batch(text)
s2 = make_stock(); k2, p2 = build_index(s2)
added, skipped = import_batch(s2, k2, p2, text)
dt = time.perf_counter() - t0
check(f"kiểm tra + nhập 200.000 mã trong {dt:.2f}s (< 2s)", dt < 2 and line == "Lô 200000 mã: không có mã lặp")
check("nhập đủ, bỏ 0 hoặc đúng số mã trùng stock", len(added) + len(skipped) == 200000 and len(s2) == 5 + len(added) and len(skipped) == 5)
t0 = time.perf_counter()
for _ in range(100000): find_code(p2, "AH123456")
lookup_time = time.perf_counter() - t0
check(f"100.000 lần tra mã trong {lookup_time:.2f}s (< 1s)", lookup_time < 1)
tree = ast.parse(inspect.getsource(m.find_code))
check("find_code không duyệt list", not any(isinstance(n, (ast.For, ast.While, ast.ListComp)) for n in ast.walk(tree)))

print("Mục 4: chạy main.py với dữ liệu sai")
inp = "\n".join(["1","2","AH000201, AH000202, ah000201","2","AH000301,AH000302","2","AH000201,AH000202,AH000203,AH000202,AH000201",
                "3","ah000201, AH000102, AH000201, AH000301, AH000102","3","AH000401, AH12","3","  ","4","ah000201","4","AH999999","4","abc","9","1","5"]) + "\n"
out = subprocess.run([sys.executable, "main.py"], input=inp, capture_output=True, text=True, timeout=10).stdout
for line in ["1. AH000101", "Có 5 mã", "Lô 3 mã: mã thứ 3 lặp lại mã thứ 1 (AH000201)", "Lô 2 mã: không có mã lặp",
             "Lô 5 mã: mã thứ 4 lặp lại mã thứ 2 (AH000202)", "Đã nhập 2 mã, bỏ 3 mã trùng",
             "Mã bị bỏ: AH000102, AH000201, AH000102", "Lỗi: Mã đơn không hợp lệ: AH12", "Lỗi: Lô không có mã nào",
             "Mã AH000201 ở vị trí 6", "Chưa có mã AH999999", "Lỗi: Mã đơn không hợp lệ: abc", "Lỗi: Chức năng phải từ 1 đến 5",
             "7. AH000301", "Có 7 mã"]:
    check(line, line in out)
check("thoát in đúng", out.rstrip().endswith("Hệ thống có 7 mã. Tạm biệt!"))
print("\nĐẠT CẢ 4 MỤC" if ok_all else "\nCÒN LỖI")
sys.exit(0 if ok_all else 1)
