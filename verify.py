#!/usr/bin/env python3
"""배포본 로컬 검증: 렌더링/스크린샷/복사/서비스워커."""
import http.server, socketserver, threading, functools, json, os, sys
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.abspath(__file__))
PORT = 8765
os.makedirs(os.path.join(ROOT, "shots"), exist_ok=True)


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve():
    handler = functools.partial(Quiet, directory=ROOT)
    with socketserver.TCPServer(("127.0.0.1", PORT), handler) as httpd:
        httpd.serve_forever()


threading.Thread(target=serve, daemon=True).start()

errors, logs = [], []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/workspace/.cache/ms-playwright/chromium-1259/chrome-linux64/chrome", args=["--no-sandbox"])
    ctx = b.new_context(viewport={"width": 390, "height": 844},
                        device_scale_factor=2,
                        locale="ko-KR",
                        permissions=["clipboard-read", "clipboard-write"],
                        service_workers="allow")
    page = ctx.new_page()
    page.on("console", lambda m: logs.append((m.type, m.text)))
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(f"http://127.0.0.1:{PORT}/index.html", wait_until="networkidle")
    print("title:", page.title())
    print("secure context:", page.evaluate("window.isSecureContext"))
    print("manifest link:", page.evaluate("document.querySelector('link[rel=manifest]').href"))
    print("og meta:", page.evaluate("""() => Object.fromEntries(['og:url','og:image'].map(p => [p, document.querySelector(`meta[property=\"${p}\"]`)?.content]))"""))
    print("twitter:image:", page.evaluate("document.querySelector('meta[name=\"twitter:image\"]')?.content"))
    page.screenshot(path="shots/1-empty.png", full_page=True)

    # 층 B3 + 기둥 A-3
    page.click('button[data-floor="B3"]')
    page.wait_for_timeout(150)
    page.click('button[data-pillar="A-3"]')
    page.wait_for_timeout(150)
    page.fill("#noteInput", "엘리베이터 근처")
    page.click("#noteSave")
    page.wait_for_timeout(150)
    print("hero:", page.inner_text("#heroParked").replace("\n", " | "))
    print("localStorage:", page.evaluate("JSON.stringify(Object.fromEntries(Object.entries(localStorage)))"))
    page.screenshot(path="shots/2-parked.png", full_page=True)

    # 위치 공유 → 시트 → 복사
    page.click("#shareBtn")
    page.wait_for_timeout(300)
    sheet_open = page.is_visible("#sheetText")
    if not sheet_open:  # navigator.share가 있으면 시스템 공유가 떠서 시트가 안 열릴 수 있음
        page.evaluate("document.getElementById('shareSheet').hidden=false")
    page.wait_for_timeout(100)
    page.screenshot(path="shots/3-sheet.png", full_page=True)
    page.click("#sheetCopy")
    page.wait_for_timeout(300)
    try:
        clip = page.evaluate("navigator.clipboard.readText()")
    except Exception as e:
        clip = f"READ_FAIL {e}"
    print("clipboard:", json.dumps(clip, ensure_ascii=False))
    print("copy button:", page.inner_text("#sheetCopy"))
    page.screenshot(path="shots/4-copied.png", full_page=True)
    page.click("#sheetClose")
    page.wait_for_timeout(200)

    # 서비스워커 등록(구문·설치) 확인
    sw = page.evaluate("""async () => {
        try {
            const r = await navigator.serviceWorker.register('sw.js', {scope: './'});
            await new Promise(res => setTimeout(res, 1200));
            return {ok: true, scope: r.scope, state: r.active ? 'active' : (r.installing ? 'installing' : r.waiting ? 'waiting' : 'none')};
        } catch (e) { return {ok: false, err: String(e)}; }
    }""")
    print("service worker:", sw)
    caches = page.evaluate("caches.keys()")
    print("caches:", caches)
    cached = page.evaluate("""async () => {
        const c = await caches.open('up-parking-v4');
        return (await c.keys()).map(r => new URL(r.url).pathname);
    }""")
    print("cached files:", cached)

    # 홈 화면 설치 조건(manifest 파싱)
    man = page.evaluate("""async () => {
        const r = await fetch('manifest.webmanifest');
        return await r.json();
    }""")
    print("manifest:", json.dumps(man, ensure_ascii=False))

    # 새로고침 후 값 유지
    page.reload(wait_until="networkidle")
    print("after reload:", page.inner_text("#heroFloor"), page.inner_text("#heroPillar"))

    page.set_viewport_size({"width": 360, "height": 780})
    page.wait_for_timeout(200)
    page.screenshot(path="shots/5-360.png", full_page=True)

    b.close()

print("page errors:", errors)
print("console warnings/errors:", [l for l in logs if l[0] in ("error", "warning")])
