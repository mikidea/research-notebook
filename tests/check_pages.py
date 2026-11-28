"""ทดสอบหน้า mind map (mm/ และ sum/) ด้วย Playwright

ใช้: python check_pages.py [ไฟล์.html ...]   (ไม่ใส่ = ทดสอบ mm/index.html และ sum/index.html)
ผล: พิมพ์ ผ่าน/ไม่ผ่าน ทีละข้อ + บันทึกภาพหน้าจอใน tests/shots/
"""
import os
import sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SHOTS = os.path.join(HERE, "shots")
PAGES = sys.argv[1:] or ["mm/index.html", "sum/index.html"]
SCREENS = [("เดสก์ท็อป", "desktop", {"width": 1280, "height": 800}),
           ("มือถือ", "mobile", {"width": 390, "height": 844})]

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

results = []


def check(label, ok, detail=""):
    results.append((label, ok))
    print(("  ✅ ผ่าน    " if ok else "  ❌ ไม่ผ่าน ") + label + (f"  ({detail})" if detail else ""))


def run_page(browser, rel):
    path = os.path.join(ROOT, *rel.split("/"))
    url = "file:///" + path.replace("\\", "/")
    name = rel.split("/")[0]
    print(f"\n=== หน้า {rel} ===")
    for th, key, vp in SCREENS:
        pg = browser.new_page(viewport=vp, color_scheme="dark")
        errs = []
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(url)
        pg.wait_for_load_state("networkidle")
        tag = f"[{th}] "
        total = pg.locator("details").count()

        n = pg.locator("details[open]").count()
        check(tag + "1. ค่าเริ่มต้นย่อไว้", n == 0, f"กางอยู่ {n}/{total}")
        pg.screenshot(path=os.path.join(SHOTS, f"{name}_{key}_1ย่อ.png"), full_page=True)

        pg.click("#open-all")
        n = pg.locator("details[open]").count()
        check(tag + "2. ปุ่มขยายทั้งหมด", n == total, f"กาง {n}/{total}")
        pg.screenshot(path=os.path.join(SHOTS, f"{name}_{key}_2ขยาย.png"), full_page=True)

        pg.click("#close-all")
        n = pg.locator("details[open]").count()
        check(tag + "3. ปุ่มย่อทั้งหมด", n == 0, f"ยังกางอยู่ {n}")

        pg.click("#focus-toggle")
        on = pg.get_attribute("#focus-toggle", "aria-pressed") == "true"
        hidden = pg.locator(".fo-hide").count()
        pg.click("#focus-toggle")
        off = pg.get_attribute("#focus-toggle", "aria-pressed") == "false"
        left = pg.locator(".fo-hide").count()
        check(tag + "4. ปุ่มเฉพาะที่สนใจ (กดแล้วซ่อน กดซ้ำคืนเดิม)", on and off and left == 0,
              f"ซ่อน {hidden} รายการ, หลังกดซ้ำเหลือซ่อน {left}")

        sw = pg.evaluate("document.documentElement.scrollWidth")
        check(tag + "5. ไม่เลื่อนข้าง", sw <= vp["width"] + 1, f"กว้างจริง {sw} / จอ {vp['width']}")

        bg = pg.evaluate("getComputedStyle(document.body).backgroundColor")
        r, g, b = [int(x) for x in bg.replace("rgba(", "").replace("rgb(", "").replace(")", "").split(",")[:3]]
        check(tag + "6. ธีมมืด", (r + g + b) / 3 < 80, bg)

        check(tag + "7. ไม่มี error ในหน้า", not errs, "; ".join(errs[:2]))
        pg.close()


os.makedirs(SHOTS, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    for rel in PAGES:
        run_page(b, rel)
    b.close()

passed = sum(1 for _, ok in results if ok)
print(f"\n==== สรุป: ผ่าน {passed}/{len(results)} ====")
if passed == len(results):
    print("ทุกข้อผ่าน ✅")
else:
    print("ข้อที่ไม่ผ่าน:")
    for label, ok in results:
        if not ok:
            print("  -", label)
print(f"ภาพหน้าจออยู่ที่: {SHOTS}")
sys.exit(0 if passed == len(results) else 1)
