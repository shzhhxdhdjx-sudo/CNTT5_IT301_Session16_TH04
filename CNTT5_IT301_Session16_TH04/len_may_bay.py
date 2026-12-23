"""Thứ tự lên máy bay của Vietjet Air: theo nhóm ưu tiên, rồi hàng ghế từ cuối máy bay lên."""

import re

GROUPS = ["Hỗ trợ đặc biệt", "SkyBoss", "Thường"]

_GROUP_RANK_MAP = {
    "hỗ trợ đặc biệt": 0,
    "skyboss": 1,
    "thường": 2,
}


def make_passengers():
    """Có sẵn. Dữ liệu mẫu: list hành khách [mã vé, nhóm, ghế] theo thứ tự check-in."""
    return [["VJ1001", "Thường", "12C"], ["VJ1002", "SkyBoss", "2A"], ["VJ1003", "Thường", "31F"],
            ["VJ1004", "Hỗ trợ đặc biệt", "18B"], ["VJ1005", "Thường", "31A"], ["VJ1006", "SkyBoss", "1C"]]


def parse_seat(text):
    """Ghế dạng <hàng 1-40><chữ A-F>, ví dụ 31F; trả (hàng, chữ); sai thì ValueError."""
    if not isinstance(text, str):
        raise ValueError("Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F")
    cleaned = text.strip().upper()
    match = re.fullmatch(r"([1-9]|[1-3]\d|40)([A-F])", cleaned)
    if not match:
        raise ValueError("Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F")
    return int(match.group(1)), match.group(2)


def group_rank(name):
    """Hạng của nhóm (0, 1, 2), không phân biệt hoa thường; sai thì ValueError."""
    if not isinstance(name, str):
        raise ValueError("Nhóm phải là một trong: Hỗ trợ đặc biệt, SkyBoss, Thường")
    cleaned = " ".join(name.strip().lower().split())
    if cleaned not in _GROUP_RANK_MAP:
        raise ValueError("Nhóm phải là một trong: Hỗ trợ đặc biệt, SkyBoss, Thường")
    return _GROUP_RANK_MAP[cleaned]


def _normalize_ticket(ticket):
    """Chuẩn hóa mã vé dạng VJ + 4 chữ số; sai thì ValueError."""
    if not isinstance(ticket, str):
        raise ValueError("Mã vé phải có dạng VJ và 4 chữ số")
    cleaned = ticket.strip().upper()
    if not re.fullmatch(r"VJ\d{4}", cleaned):
        raise ValueError("Mã vé phải có dạng VJ và 4 chữ số")
    return cleaned


def _boarding_key(passenger):
    """Khóa xếp: nhóm tăng dần, hàng giảm dần, chữ ghế tăng dần."""
    _, group, seat = passenger
    row, col = parse_seat(seat)
    return (group_rank(group), -row, col)


def check_in(passengers, ticket, group, seat):
    """Thêm hành khách; trả mã vé đã viết hoa."""
    norm_ticket = _normalize_ticket(ticket)
    rank = group_rank(group)
    norm_group = GROUPS[rank]
    row, col = parse_seat(seat)
    norm_seat = f"{row}{col}"

    for existing in passengers:
        if existing[0].strip().upper() == norm_ticket:
            raise ValueError(f"Hành khách đã check-in: {norm_ticket}")
        if existing[2].strip().upper() == norm_seat:
            raise ValueError(f"Ghế {norm_seat} đã có người")

    passengers.append([norm_ticket, norm_group, norm_seat])
    return norm_ticket


def boarding_order(passengers):
    """List MỚI theo thứ tự lên máy bay; Insertion sort, không sửa passengers."""
    ordered = [item[:] for item in passengers]
    for i in range(1, len(ordered)):
        current = ordered[i]
        current_key = _boarding_key(current)
        j = i - 1
        while j >= 0 and _boarding_key(ordered[j]) > current_key:
            ordered[j + 1] = ordered[j]
            j -= 1
        ordered[j + 1] = current
    return ordered


def board(passengers, k_text):
    """Mời k khách đầu theo thứ tự lên máy bay (k từ 1 đến số khách đang chờ); xóa họ khỏi danh sách; trả list mã vé."""
    n = len(passengers)
    if isinstance(k_text, bool):
        raise ValueError(f"Số khách phải từ 1 đến {n}")
    try:
        k = int(str(k_text).strip())
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Số khách phải từ 1 đến {n}") from exc

    if k < 1 or k > n:
        raise ValueError(f"Số khách phải từ 1 đến {n}")

    ordered = boarding_order(passengers)
    invited = ordered[:k]
    invited_tickets = {item[0] for item in invited}

    remaining = [item for item in passengers if item[0] not in invited_tickets]
    passengers[:] = remaining
    return [item[0] for item in invited]