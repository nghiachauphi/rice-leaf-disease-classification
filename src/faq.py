"""Câu hỏi có sẵn trong docs/HOI_DAP.md: đọc file và tìm theo từ khóa, không cần mô hình ngôn ngữ."""
import math
import re
import unicodedata
from collections import Counter
from pathlib import Path

FILE = Path(__file__).resolve().parent.parent / "docs" / "HOI_DAP.md"
# Từ xuất hiện trong hầu hết câu hỏi, không giúp phân biệt câu nào với câu nào
STOP = set("la gi co khong the nao lam sao cach vi cua va cho toi thi nhu bi benh lua bao nhieu duoc khi de o".split())


def load(path=FILE):
    """Danh sách dict(topic, q, a). Phần không có dòng ### (lời dẫn, nguồn tham khảo) được bỏ qua."""
    items, topic, item, code = [], None, None, False
    for line in path.read_text(encoding="utf-8").splitlines():
        code ^= line.startswith("```")               # dấu # trong khối lệnh không phải tiêu đề
        if not code and line.startswith("## "):
            topic, item = line[3:].strip(), None
        elif not code and line.startswith("### "):
            item = dict(topic=topic, q=line[4:].strip(), a="")
            items.append(item)
        elif item:
            item["a"] += line + "\n"
    for i in items:
        i["a"] = i["a"].strip()
    return items


def words(text):
    """Các từ viết thường, bỏ dấu, để gõ "dao on" vẫn tìm được "đạo ôn"."""
    text = unicodedata.normalize("NFD", text.lower().replace("đ", "d"))
    return re.findall(r"[a-z0-9]+", "".join(c for c in text if not unicodedata.combining(c)))


def terms(text):
    """Từ đơn và cặp từ liền nhau: "đạo ôn" là một cặp nên không lẫn với câu chỉ có chữ "ôn"."""
    w = words(text)
    return {t for t in w if t not in STOP} | {f"{a} {b}" for a, b in zip(w, w[1:]) if not (a in STOP and b in STOP)}


def search(items, query):
    """Các câu khớp với từ khóa, khớp nhiều nhất đứng trước. Từ hiếm có trọng số lớn hơn, khớp ở câu hỏi tính gấp 4."""
    want = terms(query)
    docs = [(terms(i["q"]), terms(i["a"])) for i in items]
    count = Counter(t for q, a in docs for t in q | a)
    weight = {t: math.log(1 + len(items) / count[t]) for t in want if count[t]}
    scores = [sum(w * (4 * (t in q) + (t in a)) for t, w in weight.items()) for q, a in docs]
    best = max(scores, default=0)
    order = sorted(range(len(items)), key=lambda n: -scores[n])
    return [items[n] for n in order if scores[n] > 0 and scores[n] >= 0.25 * best]
