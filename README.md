# 🧶 Mbah Sweater Blora

A gloriously tacky personal agent for **Fly.io Hack-mas 2026** (Ugliest Sweater Award),
built in Blora, Central Java — where it's 34°C and nobody needs a sweater. That's the point.

Mbah (grandma) lives on a **Fly Sprite**, judges your sweater's tackiness (87–100/100,
she's generous), knits you a daily motif pattern (rice fields 🌾, a cross-eyed reindeer 🦌,
Santa in a sarong 🎅), and dispenses Blora farmer wisdom in Indonesian.

## Sprites connector

Mbah uses a **Sprites connector** (GitHub, OAuth) through the Sprites gateway.
The credential never enters the Sprite — `app.py` sends **no Authorization header**;
the gateway identifies the calling Sprite and injects the credential.

Discovery inside the Sprite:

```
GET http://sprite.internal/v1/gateway/list        # Sprites 2
GET https://api.sprites.dev/v1/gateway/list       # Sprites 1 fallback
```

Then it calls `connector.gateway_base_url + /user` and `/user/repos` and knits your
latest repos into the sweater motif. If no connector is connected yet, Mbah answers
from her offline brain and says so plainly — she never fakes a connector call.

Setup: Fly dashboard → your organization → **Connectors** → **Add connection** →
GitHub → approve OAuth → check **Sprite access** for this Sprite → Save.

## Run

Stdlib-only Python, tiny footprint, wakes on request:

```sh
python3 app.py            # PORT env, default 8080
curl localhost:8080/ask.json?q=sweater-ku+gimana
```

On a Sprite:

```sh
fly sprites create --skip-console mbah-sweater-blora
fly sprites exec -s mbah-sweater-blora -- sh -lc 'cd ~/mbah && nohup python3 app.py >app.log 2>&1 &'
```

## Why so ugly?

Comic Sans. Blinking marquee. Seven clashing neon colors, re-rolled per question.
A terminal-green answer box inside a dashed-border card. Santa in a sarong.
Ugliest Sweater is not a category, it's a calling. 🧶
