"""Giỏ hàng Hasaki: gộp sản phẩm trùng, giữ thứ tự thêm, đo bộ nhớ list, set, dict."""
import re
import sys


def parse_line(text):
    """(SKU in hoa, số lượng) từ chuỗi "SKU xSỐ"; SKU 4 đến 10 chữ cái hoặc chữ số, số lượng 1 đến 50."""
    line = text.strip()
    match = re.fullmatch(r"([A-Za-z0-9]{4,10})\s+x\s*(\d+)", line, re.IGNORECASE)
    if match is None:
        raise ValueError(f"Dòng sản phẩm sai dạng: {line}")

    sku = match.group(1).upper()
    quantity = int(match.group(2))
    if not 1 <= quantity <= 50:
        raise ValueError(f"Dòng sản phẩm sai dạng: {line}")
    return sku, quantity


def add_item(cart, text):
    """Thêm vào giỏ (dict SKU -> số lượng, giữ thứ tự thêm lần đầu); trả (SKU, số lượng mới)."""
    sku, quantity = parse_line(text)
    new_quantity = cart.get(sku, 0) + quantity
    if new_quantity > 50:
        raise ValueError(f"Mỗi sản phẩm tối đa 50 cái: {sku}")
    cart[sku] = new_quantity
    return sku, new_quantity


def remove_item(cart, sku_text):
    """Bỏ sản phẩm khỏi giỏ; trả số lượng đã bỏ."""
    sku = sku_text.strip().upper()
    if sku not in cart:
        raise ValueError(f"Giỏ không có {sku}")
    return cart.pop(sku)


def merge_lines(cart, pasted):
    """Gộp nhiều dòng cách nhau dấu chấm phẩy vào giỏ; kiểm tra hết trước khi thêm (lỗi thì giỏ không đổi). Trả số dòng."""
    lines = pasted.split(";")
    pending = {}
    for line in lines:
        sku, quantity = parse_line(line)
        total = pending.get(sku, 0) + quantity
        if cart.get(sku, 0) + total > 50:
            raise ValueError(f"Mỗi sản phẩm tối đa 50 cái: {sku}")
        pending[sku] = total

    for sku, quantity in pending.items():
        cart[sku] = cart.get(sku, 0) + quantity

    return len(lines)


def memory_report(sizes):
    """Mỗi n: (n, byte list, byte set, byte dict) của riêng vùng chứa với n SKU khác nhau (sys.getsizeof)."""
    rows = []
    for n in sizes:
        skus = [f"HS{i:06d}" for i in range(n)]
        list_container = list(skus)
        set_container = set(skus)
        dict_container = dict.fromkeys(skus, 1)
        rows.append((n, sys.getsizeof(list_container), sys.getsizeof(set_container), sys.getsizeof(dict_container)))
    return rows
