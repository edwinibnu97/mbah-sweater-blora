#!/usr/bin/env python3
"""Mbah Sweater Blora — gloriously tacky personal agent for Fly.io Hack-mas 2026.

Runs on a Fly Sprite. Uses a Sprites connector (GitHub via OAuth, or any
connected provider) through the Sprites gateway: the credential never
enters the Sprite. No Authorization header is sent by this code; the
gateway identifies the calling Sprite and injects the credential.

Connector discovery (Sprites 2):
  GET http://sprite.internal/v1/gateway/list
Fallback (Sprites 1):
  GET https://api.sprites.dev/v1/gateway/list

If no connector is connected yet, the agent still answers with its
offline tacky brain and says so plainly — it never fakes a connector call.
Stdlib only: tiny footprint, wakes on request, sleeps when idle.
"""
import json
import os
import random
import urllib.request
import urllib.error
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs

GATEWAY_LIST_URLS = [
    "http://sprite.internal/v1/gateway/list",      # Sprites 2
    "https://api.sprites.dev/v1/gateway/list",     # Sprites 1
]
PORT = int(os.environ.get("PORT", "8080"))

MOTIFS = ["🌾 padi Blora", "🐄 sapi perah", "🎄 pohon natal miring", "🦌 rusa mata juling",
          "⭐ bintang lima watt", "🧦 kaos kaki bolong", "🍚 nasi tumpeng", "🚜 traktor sawah",
          "🎅 Santa pakai sarung", "❄️ salju di Blora (mustahil, makanya tacky)"]
COLORS = ["#ff00aa", "#00ff41", "#ffe600", "#7b00ff", "#ff6a00", "#00e5ff", "#ff1744"]
ROASTS = [
    "Sweater-mu begitu tacky, rusa di dada itu minta pindah ke sweater lain.",
    "Ini bukan fashion, ini pengumuman keliling pakai toa.",
    "Blora panas 34 derajat dan kamu pakai ini. Komitmen. Salah, tapi komitmen.",
    "Nenekku di Sonorejo bilang: 'Le, iku klambi opo spanduk?'",
    "Juri Ugliest Sweater menangis. Bukan terharu. Menangis.",
]
WISDOM = [
    "Petani Blora tidak takut musim kemarau; dia takut sweater-nya dicuci menyusut.",
    "Padi makin berisi makin merunduk. Sweater makin tacky makin tegak berdiri sendiri.",
    "Sabar iku subur. Tapi sweater ini tidak sabar menunggu dicopot.",
]


def http_get_json(url, timeout=6):
    req = urllib.request.Request(url, headers={"Accept": "application/json",
                                                "User-Agent": "mbah-sweater-blora/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8", "replace"))


def discover_connectors():
    """Return (connections, source_url) or ([], None). Never raises."""
    for url in GATEWAY_LIST_URLS:
        try:
            data = http_get_json(url, timeout=4)
            conns = data.get("connections") or []
            if conns:
                return conns, url
        except Exception:
            continue
    return [], None


def call_github_via_connector(conns):
    """Use a connected GitHub connector's gateway_base_url. No auth header:
    the Sprites gateway injects the credential."""
    for c in conns:
        provider = str(c.get("provider", "")).lower()
        base = c.get("gateway_base_url") or c.get("gateway_url") or ""
        if "github" in provider and base:
            user = http_get_json(base.rstrip("/") + "/user")
            repos = http_get_json(base.rstrip("/") + "/user/repos?per_page=5&sort=updated")
            return {
                "provider": provider,
                "login": user.get("login"),
                "repos": [r.get("full_name") for r in repos if isinstance(r, dict)],
            }
    return None


def sweater_pattern(seed_text):
    rnd = random.Random(seed_text or "blora")
    rows = []
    for _ in range(7):
        rows.append(" ".join(rnd.choice(MOTIFS).split()[0] for _ in range(9)))
    return "\n".join(rows)


def agent_reply(message):
    conns, source = discover_connectors()
    connector_info = None
    connector_error = None
    if conns:
        try:
            connector_info = call_github_via_connector(conns)
        except Exception as e:  # gateway denied / provider error: report, don't fake
            connector_error = f"{type(e).__name__}: {e}"
    score = random.Random(message or "x").randint(87, 100)
    lines = [
        "🧶 MBAH SWEATER BLORA MENJAWAB 🧶",
        f"Skor tacky sweater-mu: {score}/100. {random.choice(ROASTS)}",
        "",
        "Pola sweater resmi hari ini:",
        sweater_pattern(message),
        "",
        f"Pitutur: {random.choice(WISDOM)}",
    ]
    if connector_info:
        lines += ["",
                  f"🔌 Via Sprites connector ({connector_info['provider']}): "
                  f"halo @{connector_info['login']}! Repo terbarumu sudah Mbah rajut jadi motif: "
                  + ", ".join(connector_info["repos"] or ["(belum ada repo)"])]
    elif conns:
        lines += ["", f"🔌 Connector terhubung: {[c.get('provider') for c in conns]} "
                      f"(sumber: {source})." + (f" Panggilan GitHub gagal: {connector_error}" if connector_error else "")]
    else:
        lines += ["", "🔌 Belum ada Sprites connector yang terhubung ke Sprite ini — "
                      "jawaban di atas dari otak offline Mbah. Hubungkan GitHub connector "
                      "di dashboard Fly (Connectors → Add connection) lalu tanya lagi."]
    return "\n".join(lines), {
        "connectors_connected": [c.get("provider") for c in conns],
        "gateway_source": source,
        "github_via_connector": connector_info,
        "connector_error": connector_error,
    }


PAGE = """<!doctype html><html lang="id"><head><meta charset="utf-8">
<title>🧶 Mbah Sweater Blora 🧶</title>
<style>
body{{background:repeating-linear-gradient(45deg,{c0} 0 40px,{c1} 40px 80px,{c2} 80px 120px);
font-family:"Comic Sans MS",cursive;text-align:center;padding:24px}}
.card{{background:#fff8dc;border:8px dashed {c3};border-radius:40px;max-width:720px;
margin:auto;padding:24px;box-shadow:12px 12px 0 {c4}}}
h1{{color:{c0};text-shadow:3px 3px {c2};font-size:42px}}
pre{{white-space:pre-wrap;text-align:left;background:#111;color:#0f0;padding:16px;border-radius:16px}}
input{{width:70%;padding:12px;font-size:18px;border:4px dotted {c5};border-radius:20px}}
button{{padding:12px 22px;font-size:18px;background:{c6};border-radius:20px;cursor:pointer}}
.marquee{{font-size:24px;animation:blink 1s infinite}}@keyframes blink{{50%{{opacity:.2}}}}
</style></head><body><div class="card">
<div class="marquee">🎄✨ SELAMAT DATANG DI SWEATER PALING NORAK SE-BLORA ✨🎄</div>
<h1>🧶 Mbah Sweater Blora 🧶</h1>
<p>Personal agent yang hidup di Fly Sprite. Tanya apa saja, Mbah jawab sambil merajut.
Motif hari ini: {motifs}</p>
<form method="get" action="/ask"><input name="q" placeholder="Mbah, sweater-ku gimana?">
<button>Tanya Mbah!</button></form>
<pre>{answer}</pre>
<p>Fly.io Hack-mas 2026 · kategori Ugliest Sweater · Blora, Jawa Tengah 🌾</p>
</div></body></html>"""


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        u = urlparse(self.path)
        q = (parse_qs(u.query).get("q") or [""])[0]
        if u.path == "/health":
            body, ctype = b'{"ok":true,"agent":"mbah-sweater-blora"}', "application/json"
        elif u.path == "/ask.json":
            text, meta = agent_reply(q)
            body = json.dumps({"reply": text, **meta}, ensure_ascii=False).encode()
            ctype = "application/json; charset=utf-8"
        else:
            text, _ = agent_reply(q)
            rnd = random.Random(q or "blora")
            cols = [rnd.choice(COLORS) for _ in range(7)]
            html = PAGE.format(c0=cols[0], c1=cols[1], c2=cols[2], c3=cols[3],
                               c4=cols[4], c5=cols[5], c6=cols[6],
                               motifs=" ".join(rnd.sample(MOTIFS, 4)),
                               answer=text.replace("<", "&lt;"))
            body, ctype = html.encode(), "text/html; charset=utf-8"
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    print(f"Mbah Sweater Blora listening on :{PORT}", flush=True)
    HTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
