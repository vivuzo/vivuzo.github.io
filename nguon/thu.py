"""Mở mọi trang ở khổ điện thoại và máy tính, nền sáng và tối: không lỗi JavaScript, không tràn ngang, không thiếu tệp, không còn tên cũ."""
import functools, http.server, pathlib, re, sys, threading
from playwright.sync_api import sync_playwright
G = pathlib.Path(__file__).resolve().parent.parent
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=str(G))); threading.Thread(target=s.serve_forever, daemon=True).start()
U = f"http://127.0.0.1:{s.server_port}/"; loi = []; TR = sorted(x.parent.relative_to(G).as_posix().replace(".", "", x.parent == G) + ("/" if x.parent != G else "") for x in G.glob("**/index.html"))
for t in TR:
    if re.search(r"dangngocson|sondn3105|Ngọc Sơn", (G / t / "index.html").read_text(encoding="utf-8"), re.I): loi.append(f"{t or '/'}: còn tên cũ")
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    for w in (360, 1280, 1920):
        for nen in ("light", "dark"):
            c = b.new_context(viewport={"width": w, "height": 800}, color_scheme=nen, locale="vi-VN", timezone_id="Asia/Ho_Chi_Minh"); c.route(lambda u: not u.startswith(U), lambda r: r.abort())
            for t in TR:
                g = c.new_page(); k = f"{t or '/'} {w}px {nen}"; g.on("pageerror", lambda e: loi.append(f"{k}: {e}")); g.on("response", lambda r: r.status >= 400 and loi.append(f"{k}: thiếu {r.url}"))
                g.goto(U + t); g.wait_for_timeout(300); x = g.evaluate("document.documentElement.scrollWidth-innerWidth"); x > 0 and loi.append(f"{k}: tràn ngang {x}px"); g.close()
    # tự chọn ngôn ngữ theo múi giờ, ngôn ngữ máy
    for ngon, mui, vao, mong in [("vi-VN", "Asia/Ho_Chi_Minh", "", ""), ("en-US", "Asia/Ho_Chi_Minh", "", ""), ("vi-VN", "Asia/Bangkok", "", ""), ("id-ID", "Asia/Jakarta", "", "id/"),
            ("en-US", "Asia/Jakarta", "play/", "id/play/"), ("th-TH", "Asia/Bangkok", "", "en/"), ("ja-JP", "Asia/Tokyo", "stamp/", "en/stamp/"), ("ja-JP", "Asia/Tokyo", "id/", "id/")]:
        c = b.new_context(locale=ngon, timezone_id=mui); g = c.new_page(); g.goto(U + vao); g.wait_for_timeout(500)
        if g.url != U + mong: loi.append(f"{ngon} {mui} /{vao}: ra {g.url[len(U):]!r}, cần {mong!r}")
        c.close()
    c = b.new_context(locale="en-US", timezone_id="Europe/London"); g = c.new_page(); g.goto(U); g.wait_for_url(U + "en/")
    g.click("nav.nn a[lang=vi]"); g.wait_for_timeout(500); g.goto(U); g.wait_for_timeout(500)
    if g.url.rstrip("/") != U.rstrip("/"): loi.append(f"đã chọn VI mà vẫn bị chuyển sang {g.url}")
    c.close()
    # chặn localStorage: bấm VI vẫn phải ở lại bản VI
    c = b.new_context(locale="en-US", timezone_id="Europe/London"); c.add_init_script("Object.defineProperty(window,'localStorage',{get(){throw new Error('chan')}})")
    g = c.new_page(); g.goto(U); g.wait_for_url(U + "en/"); g.click("nav.nn a[lang=vi]"); g.wait_for_timeout(700)
    if g.url != U: loi.append(f"chặn localStorage, bấm VI lại ra {g.url}")
    c.close()
print(f"{len(TR)} trang, {len(loi)} lỗi"); print("\n".join(loi)); sys.exit(bool(loi))
