"""Hai thành phần giao diện viết bằng JavaScript: dán ảnh từ clipboard và khoanh vùng lá trên ảnh."""
import base64
import binascii

import cv2
import streamlit as st

MAX_BYTES = 20 * 1024 * 1024

_CSS = """
button{font:inherit;padding:.45rem .9rem;border:1px solid var(--st-border-color,#ccc);border-radius:.5rem;
 background:var(--st-background-color,#fff);color:var(--st-text-color,#222);cursor:pointer}
button:hover,button:focus-visible{border-color:var(--st-primary-color,#2e7d32);color:var(--st-primary-color,#2e7d32)}
.box{border:1px dashed var(--st-border-color,#bbb);border-radius:.5rem;padding:.7rem .9rem;display:flex;gap:.8rem;
 align-items:center;flex-wrap:wrap;color:var(--st-text-color,#222);font-family:var(--st-font,sans-serif);font-size:.9rem}
canvas{max-width:100%;display:block;border-radius:.5rem;cursor:crosshair;touch-action:none}
.bar{margin-top:.5rem}
"""

_PASTE_JS = """
export default function({parentElement, setTriggerValue}) {
  const msg = parentElement.querySelector('.msg'), btn = parentElement.querySelector('button');
  const send = async (blob) => {
    msg.textContent = 'Đang xử lý ảnh...';
    try {
      const img = await createImageBitmap(blob);
      const k = Math.min(1, 2400 / Math.max(img.width, img.height));
      const c = document.createElement('canvas');
      c.width = Math.max(1, Math.round(img.width * k)); c.height = Math.max(1, Math.round(img.height * k));
      const g = c.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, c.width, c.height);
      g.drawImage(img, 0, 0, c.width, c.height);
      setTriggerValue('image', c.toDataURL('image/jpeg', 0.95));
      msg.textContent = 'Đã dán ảnh. Dán ảnh khác để thay thế.';
    } catch (e) { msg.textContent = 'Không đọc được ảnh vừa dán.'; }
  };
  const onPaste = (e) => {
    const f = [...(e.clipboardData?.items || [])].find(i => i.type.startsWith('image/'));
    if (f) { e.preventDefault(); send(f.getAsFile()); }
  };
  document.addEventListener('paste', onPaste);
  btn.onclick = async () => {
    try {
      for (const it of await navigator.clipboard.read()) {
        const t = it.types.find(t => t.startsWith('image/'));
        if (t) return send(await it.getType(t));
      }
      msg.textContent = 'Clipboard chưa có ảnh. Hãy sao chép một ảnh trước.';
    } catch (e) { msg.textContent = 'Trình duyệt chặn nút này. Hãy nhấn Ctrl+V.'; }
  };
  return () => document.removeEventListener('paste', onPaste);
}
"""

_LASSO_JS = """
export default function({parentElement, setStateValue, data}) {
  const c = parentElement.querySelector('canvas'), g = c.getContext('2d'), img = new Image();
  let pts = data.points || [], on = false;
  const draw = () => {
    g.drawImage(img, 0, 0, c.width, c.height);
    if (pts.length < 2) return;
    g.beginPath(); pts.forEach(([x, y], i) => g[i ? 'lineTo' : 'moveTo'](x * c.width, y * c.height));
    if (!on) { g.closePath(); g.fillStyle = 'rgba(40,110,255,.18)'; g.fill(); }
    g.lineWidth = Math.max(2, c.width / 250); g.strokeStyle = '#286eff'; g.stroke();
  };
  img.onload = () => { c.width = img.width; c.height = img.height; draw(); };
  img.src = data.image;
  const at = (e) => { const r = c.getBoundingClientRect();
    return [Math.min(1, Math.max(0, (e.clientX - r.left) / r.width)), Math.min(1, Math.max(0, (e.clientY - r.top) / r.height))]; };
  c.onpointerdown = (e) => { on = true; pts = [at(e)]; c.setPointerCapture(e.pointerId); };
  c.onpointermove = (e) => { if (on) { pts.push(at(e)); draw(); } };
  c.onpointerup = c.onpointercancel = () => { if (!on) return; on = false; if (pts.length < 8) pts = []; draw(); setStateValue('points', pts); };
  parentElement.querySelector('button').onclick = () => { pts = []; draw(); setStateValue('points', []); };
}
"""

_paste = st.components.v2.component(
    "paste_image", css=_CSS, js=_PASTE_JS,
    html='<div class="box"><button type="button">Dán ảnh</button><span class="msg" role="status">'
         'Sao chép ảnh ở bất kỳ đâu rồi nhấn Ctrl+V tại trang này.</span></div>')
_lasso = st.components.v2.component(
    "leaf_lasso", css=_CSS, js=_LASSO_JS,
    html='<canvas aria-label="Khoanh vùng lá"></canvas><div class="bar"><button type="button">Xóa vùng khoanh</button></div>')


def decode(url):
    """Data URL -> byte ảnh; None nếu không hợp lệ hoặc quá lớn."""
    if not isinstance(url, str) or not url.startswith("data:image/") or len(url) > MAX_BYTES * 4 // 3 + 100:
        return None
    try:
        return base64.b64decode(url.split(",", 1)[1], validate=True)
    except (binascii.Error, IndexError):
        return None


def paste_image(key):
    """Trả về byte ảnh trong đúng lần chạy vừa dán, ngược lại None."""
    return decode(_paste(key=key, on_image_change=lambda: None).image)


def lasso(rgb, key):
    """Hiện ảnh để người dùng khoanh. Trả về danh sách điểm [x, y] trong khoảng 0..1."""
    ok, buf = cv2.imencode(".jpg", cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR))
    old = (st.session_state.get(key) or {}).get("points") or []
    pts = _lasso(key=key, on_points_change=lambda: None, data=dict(
        image="data:image/jpeg;base64," + base64.b64encode(buf).decode(), points=old)).points or []
    return [(float(p[0]), float(p[1])) for p in pts if len(p) == 2]
