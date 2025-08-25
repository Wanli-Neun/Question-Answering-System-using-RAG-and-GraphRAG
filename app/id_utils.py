def letter_to_index(value: str) -> int:
    """
    Chuyển chữ cái 'a', 'b', ..., 'đ', ... thành số 1, 2, ...
    """
    value = value.strip().lower()
    if value == "0":
        return 0

    # Danh sách thứ tự các điểm hỗ trợ cả 'đ'
    letter_order = ['a', 'b', 'c', 'd', 'đ', 'e', 'g', 'h', 'i', 'k', 'l', 'm', 'n', 'o', 'p', 'q', 'r', 's', 't', 'u']
    if value in letter_order:
        return letter_order.index(value) + 1

    raise ValueError(f"Giá trị point không hợp lệ: {value}")

def index_to_letter(index: int) -> str:
    """
    Chuyển số 1, 2, 3, ... thành chữ cái tương ứng 'a', 'b', 'c', ..., 'đ', ...
    """
    if index == 0:
        return "0"
    letter_order = ['a', 'b', 'c', 'd', 'đ', 'e', 'g', 'h', 'i', 'k', 'l', 'm', 'n', 'o', 'p', 'q', 'r', 's', 't', 'u']
    if 1 <= index <= len(letter_order):
        return letter_order[index - 1]
    raise ValueError(f"Chỉ hỗ trợ index từ 1 đến {len(letter_order)}: {index}")

def parse_id(law_id: str):
    """
    Tách ID dạng: LUAT_NAM_CHUONG_MUC_DIEU_KHOAN_DIEM (có thể là chữ)
    """
    parts = law_id.strip().split("_")
    return {
        "law": parts[0],
        "year": parts[1],
        "chapter": int(parts[2]),
        "section": int(parts[3]),
        "article": int(parts[4]),
        "clause": int(parts[5]),
        "point": letter_to_index(parts[6])
    }

def normalize_law_id_point(law_id: str) -> str:
    """
    Truyền vào ID, nếu phần point là chữ thì chuyển thành số (a -> 1, b -> 2, ...)
    """
    parts = law_id.strip().split("_")
    if len(parts) == 7:
        parts[6] = str(letter_to_index(parts[6]))
        return "_".join(parts)
    return law_id

def denormalize_law_id_point(law_id: str) -> str:
    """
    Truyền vào ID, nếu phần point là số thì chuyển thành chữ (1 -> a, 2 -> b, ...)
    """
    parts = law_id.strip().split("_")
    if len(parts) == 7 and parts[6].isdigit():
        parts[6] = index_to_letter(int(parts[6]))
        return "_".join(parts)
    return law_id

def parse_law_id(law_id: str) -> str:
    """
    Chuyển ID điều luật thành dạng người đọc hiểu được: Điểm... Khoản... Điều...
    """
    # Tách ID theo dấu "_"
    parts = law_id.split('_')
    
    # Kiểm tra xem ID có đúng 7 phần không
    if len(parts) != 7:
        return "Độ dài ID không hợp lệ"
    
    # Gán các phần vào các biến
    law, year, chapter, section, article, clause, point = parts
    
    # Kiểm tra và chuyển đổi các phần số thành kiểu int
    try:
        chapter = int(chapter)
        section = int(section)
        article = int(article)
        clause = int(clause)
    except ValueError:
        return "ID không hợp lệ"  # Nếu có phần không thể chuyển đổi thành số
    
    # Xử lý phần "Điều" (Article)
    result = f"Điều {article}"

    # Xử lý phần "Khoản" (Clause)
    if clause > 0:  # Nếu có khoản
        result = f"Khoản {clause} {result}"
    
    # Xử lý phần "Điểm" (Point)
    if point == '0':  # Không có điểm
        result = f"{result}"  # Chỉ in Điều và Khoản nếu không có điểm
    elif point.isalpha():  # Điểm là chữ cái (ví dụ: a, b, c...)
        result = f"Điểm {point} {result}"
    else:
        return "ID không hợp lệ"  # Nếu điểm không phải là 0 hoặc chữ cái

    return result

def normalize_law_ids(values: list):
    """
    Check tham số truyền vào nếu là id dạng chuỗi như BLLD.... thì đổi thành dạng chữ
    """
    normalized_values = []
    for value in values:
        if isinstance(value, str) and value.startswith("BLLD"):
            # Nếu là ID luật, sử dụng hàm parse_law_id
            normalized_values.append(parse_law_id(denormalize_law_id_point(value)))
        else:
            normalized_values.append(value)
    return normalized_values