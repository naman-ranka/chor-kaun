# Draws the app icons and the link preview from the faces in index.html. Runs in the "Build assets" action.
import pathlib
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
s = (ROOT / "index.html").read_text()
js = s[s.index("const SKIN="):s.index("// ---------- helpers")]

DRAW = r"""([js, body]) => {
  const face = new Function(js + ';return face')();
  document.body.innerHTML = body.replace(/@(\d+)(m?)/g, (_, i, m) => face(+i, m));
}"""

def icon(w, k):
    d = int(w * k); o = (w - d) // 2
    return f"<style>body{{background:#c90f55;overflow:hidden}}svg{{width:{d}px;height:{d}px;position:absolute;left:{o}px;top:{o}px}}</style>@3m"

PREVIEW = """<style>body{background:#c90f55;color:#fff;text-align:center;overflow:hidden}h1{font-size:150px;margin-top:34px}
p{font-size:40px;margin-top:4px}div{display:flex;justify-content:center;margin-top:26px}svg{width:290px;height:290px;margin:0 -12px}</style>
<h1>Chor kaun?</h1><p>One word. One impostor. Pass the phone.</p><div>@1@4@3m@2</div>"""

JOBS = [
    ("icon-192.png", 192, 192, icon(192, .86)),
    ("icon-512.png", 512, 512, icon(512, .86)),
    ("icon-maskable-512.png", 512, 512, icon(512, .74)),
    ("apple-touch-icon.png", 180, 180, icon(180, .86)),
    ("og.png", 1200, 630, PREVIEW),
]

with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    for name, w, h, body in JOBS:
        g = b.new_page(viewport={"width": w, "height": h})
        g.goto((ROOT / "index.html").as_uri())
        g.evaluate(DRAW, [js, body])
        g.wait_for_timeout(500)
        g.screenshot(path=str(ROOT / name))
        g.close()
        Image.open(ROOT / name).convert("RGB").quantize(64, dither=0).save(ROOT / name, optimize=True)
    b.close()
