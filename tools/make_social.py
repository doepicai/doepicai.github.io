"""Render img/social.jpg (1200x630 link preview) from the live page.

Takes index.html, so the background scene, texts and project list stay in sync
with the site, restyles the hero as a card and screenshots it in headless Edge
or Chrome. Needs Pillow. Run: python tools/make_social.py
"""
import functools, http.server, shutil, subprocess, tempfile, threading
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / "_social.html"
OUT = ROOT / "img" / "social.jpg"

CSS = """<style>
html,body{width:1200px;height:630px;overflow:hidden}
nav,section,footer,.seasons,.social{display:none!important}
*{animation:none!important;transition:none!important}
.hero{height:630px;min-height:630px;padding:0}
.hero .wrap{max-width:1200px;padding:0 48px;perspective:none}
.hcard.glass{grid-template-columns:minmax(0,1.2fr) minmax(0,1fr);column-gap:36px;padding:48px;border-radius:30px;transform:none}
.hcard *{transform:none!important}
.htop{gap:18px;margin-bottom:28px}
.htile{width:84px;height:84px}
.eyebrow{font-size:17px}
h1{font-size:58px}
.sub{font-size:24px;margin-top:20px;max-width:none}
.stats{margin-top:32px;gap:10px}
.stats span{font-size:18px;padding:5px 15px}
.hr{padding-left:30px}
.dock{gap:14px}
.dock-item{padding:12px 18px 12px 12px;border-radius:18px;gap:16px}
.dock-item img{width:124px;height:68px;object-position:center;border-radius:11px}
.dock-item b{font-size:24px}
.dock-item small{font-size:15px;margin-top:4px;white-space:normal}
.dock-item .ar{display:none}
</style></head>"""


def browser():
    for p in (r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
              r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
              r"C:\Program Files\Google\Chrome\Application\chrome.exe"):
        if Path(p).exists():
            return p
    found = shutil.which("chromium") or shutil.which("google-chrome")
    if not found:
        raise SystemExit("No Edge or Chrome found")
    return found


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    html = html.replace("</head>", CSS, 1)
    # always Russian, matching the og: tags
    html = html.replace('let L=(localStorage.getItem("lang")||(navigator.language||"ru")).startsWith("ru")?"ru":"en";', 'let L="ru";')
    PAGE.write_text(html, encoding="utf-8")
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(ROOT)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            shot = Path(tmp) / "shot.png"
            subprocess.run([browser(), "--headless=new", "--hide-scrollbars", "--force-device-scale-factor=1",
                            "--window-size=1200,630", "--virtual-time-budget=10000", f"--user-data-dir={tmp}/profile",
                            f"--screenshot={shot}", f"http://127.0.0.1:{server.server_port}/_social.html"],
                           check=True, timeout=60, capture_output=True)
            with Image.open(shot) as im:
                im.convert("RGB").crop((0, 0, 1200, 630)).save(OUT, quality=90, optimize=True, progressive=True)
    finally:
        server.shutdown()
        PAGE.unlink(missing_ok=True)
    print(f"{OUT} {OUT.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
