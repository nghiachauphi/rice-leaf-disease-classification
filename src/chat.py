"""Hỏi đáp bằng mô hình ngôn ngữ chạy ngay trên máy (llama.cpp), không gửi câu hỏi ra ngoài.

Cần thêm thư viện trong requirements-chat.txt. File mô hình được tải một lần từ Hugging Face.
"""
import re
import threading

from huggingface_hub import hf_hub_download, try_to_load_from_cache

REPO, FILE = "unsloth/Qwen3.5-4B-GGUF", "Qwen3.5-4B-Q4_K_M.gguf"
MODEL_NAME, SIZE_GB = "Qwen3.5-4B", 2.7
CONTEXT, MAX_ANSWER = 8192, 700              # số token của cả cuộc trò chuyện và của một câu trả lời

RULES = """Bạn là trợ lý hỏi đáp về bệnh trên lá lúa, nằm trong một ứng dụng web phân loại bệnh từ ảnh.

Quy tắc:
- Luôn trả lời bằng tiếng Việt, ngắn gọn (tối đa khoảng 150 từ), đi thẳng vào câu hỏi.
- Chỉ dùng thông tin trong phần TÀI LIỆU bên dưới cho tên bệnh, tác nhân, dấu hiệu, số liệu. Không tự nghĩ ra số liệu.
- Nếu tài liệu không có câu trả lời, nói rõ "Tài liệu của ứng dụng không có thông tin này" rồi khuyên hỏi cán bộ bảo vệ thực vật địa phương.
- Không nêu tên thuốc, hoạt chất hay liều lượng. Khi được hỏi về thuốc, nêu biện pháp canh tác trong tài liệu và khuyên hỏi cán bộ bảo vệ thực vật địa phương.
- Bệnh khác của cây lúa (vàng lùn, tungro, lúa von...), sâu hại, giống lúa, phân bón đều là câu hỏi có liên quan. Nếu tài liệu không có thì trả lời theo quy tắc trên, không từ chối.
- Chỉ nhắc đến KẾT QUẢ ẢNH GẦN NHẤT khi người dùng hỏi về ảnh hoặc kết quả của họ. Bạn không nhìn thấy ảnh, chỉ biết kết quả đó. Kết quả có thể sai, không được coi là chẩn đoán chắc chắn.
- Câu hỏi hoàn toàn không liên quan đến nông nghiệp hoặc ứng dụng này: từ chối lịch sự trong một câu."""


def runtime():
    """Module llama_cpp, hoặc None nếu máy chưa cài (hoặc thiếu thư viện hệ thống)."""
    try:
        import llama_cpp
        return llama_cpp
    except (ImportError, OSError, RuntimeError):
        return None


def model_path():
    """Đường dẫn file mô hình trong bộ nhớ đệm của Hugging Face, None nếu chưa tải."""
    path = try_to_load_from_cache(REPO, FILE)
    return path if isinstance(path, str) else None


def download():
    return hf_hub_download(REPO, FILE)


def system_prompt(info, english, facts, last=None):
    """Ghép quy tắc với thông tin bệnh, số liệu của ứng dụng và kết quả ảnh gần nhất."""
    parts = [RULES, "# TÀI LIỆU\n## Sáu nhãn mà ứng dụng nhận dạng"]
    for name, i in info.items():
        parts.append(f"### {name} (tiếng Anh: {english[name]})\n- Tác nhân: {i['cause']}\n- Dấu hiệu: {i['signs']}\n"
                     f"- Điều kiện thuận lợi: {i['risk']}\n- Phòng trừ chung: {i['care']}")
    parts.append("## Về ứng dụng\n" + "\n".join(f"- {f}" for f in facts))
    parts.append("# KẾT QUẢ ẢNH GẦN NHẤT\n" + (last or "Người dùng chưa phân tích ảnh nào. Nếu họ hỏi về ảnh của mình, "
                                               "hãy mời họ mở trang Dự đoán và tải ảnh lên."))
    return "\n\n".join(parts)


class ChatModel:
    def __init__(self, path):
        self.llm = runtime().Llama(path, n_ctx=CONTEXT, n_gpu_layers=-1, verbose=False)
        self.lock = threading.Lock()         # llama.cpp chỉ xử lý được một câu hỏi mỗi lúc

    def _tokens(self, text):
        return len(self.llm.tokenize(text.encode("utf-8"), add_bos=False, special=False)) + 8

    def trim(self, system, history):
        """Bỏ các lượt cũ nhất khi cuộc trò chuyện dài hơn ngữ cảnh. Câu hỏi cuối luôn được giữ."""
        room = CONTEXT - MAX_ANSWER - self._tokens(system) - 64
        kept = []
        for m in reversed(history):
            room -= self._tokens(m["content"])
            if room < 0 and kept:
                break
            kept.insert(0, m)
        while len(kept) > 1 and kept[0]["role"] != "user":
            kept.pop(0)
        return [{"role": "system", "content": system}] + kept

    def stream(self, system, history):
        """Sinh dần câu trả lời, bỏ phần suy luận <think> nếu có."""
        with self.lock:
            out = self.llm.create_chat_completion(self.trim(system, history), stream=True, max_tokens=MAX_ANSWER,
                                                  temperature=0.3, top_p=0.9, repeat_penalty=1.05)
            yield from hide_thinking(c["choices"][0]["delta"].get("content") or "" for c in out)


def hide_thinking(chunks):
    text, sent = "", 0
    for c in chunks:
        text += c
        clean = re.sub(r"<think>.*?(</think>\s*|$)", "", text, flags=re.S).lstrip()
        tail = max((n for n in range(1, 8) if clean.endswith("<think>"[:n])), default=0)     # thẻ có thể bị cắt giữa hai mẩu
        ready = clean[:len(clean) - tail]
        if len(ready) > sent:
            yield ready[sent:]
            sent = len(ready)
    clean = re.sub(r"<think>.*?(</think>\s*|$)", "", text, flags=re.S).lstrip()
    if len(clean) > sent:
        yield clean[sent:]
