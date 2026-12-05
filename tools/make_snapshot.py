# -*- coding: utf-8 -*-
"""Write data/snapshot.json for the published NowPurchase IoT status page.

GitHub Pages is static hosting: there is no server and no runtime env, so a
credential placed in the build would be readable by anyone viewing source.
This script keeps credentials out of the published site entirely - it runs on
a trusted machine, logs in here, and writes only the resulting data.

    $env:TB_HOST = 'https://iot.iotnp.com'      # optional, this is the default
    $env:TB_USER = 'you@nowpurchase.com'
    $env:TB_PASS = '<password>'
    python tools\\make_snapshot.py

Standard library only - no pip install. Read-only against ThingsBoard.

The snapshot carries, per device, just what the page renders: id, name, type,
and the latest value of every telemetry key. No tokens, no credentials, no
device access keys.
"""
import json
import os
import ssl
import sys
import time
import urllib.error
import urllib.request

HOST = os.environ.get("TB_HOST", "https://iot.iotnp.com").rstrip("/")
USER = os.environ.get("TB_USER", "")
PASS = os.environ.get("TB_PASS", "")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEST = os.path.join(ROOT, "data", "snapshot.json")

if not USER or not PASS:
    sys.exit("Set TB_USER and TB_PASS in the environment first "
             "(see the comment at the top of this file).")

CTX = ssl.create_default_context()


def post(path, payload):
    req = urllib.request.Request(
        HOST + path, method="POST",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30, context=CTX) as r:
        return json.loads(r.read().decode("utf-8"))


def get(path, token):
    req = urllib.request.Request(
        HOST + path, headers={"X-Authorization": "Bearer " + token})
    with urllib.request.urlopen(req, timeout=60, context=CTX) as r:
        return json.loads(r.read().decode("utf-8"))


def main():
    try:
        tok = post("/api/auth/login", {"username": USER, "password": PASS})["token"]
    except urllib.error.HTTPError as e:
        sys.exit("Login failed: HTTP %s. Check TB_USER / TB_PASS." % e.code)
    except Exception as e:
        sys.exit("Cannot reach %s: %s" % (HOST, e))

    devices, page = [], 0
    while True:
        try:
            d = get("/api/tenant/deviceInfos?pageSize=100&page=%d"
                    "&sortProperty=name&sortOrder=ASC" % page, tok)
        except urllib.error.HTTPError:
            d = get("/api/tenant/devices?pageSize=100&page=%d" % page, tok)
        devices += d.get("data", [])
        if not d.get("hasNext"):
            break
        page += 1
        if page > 60:
            break

    slim, tele = [], {}
    for i, dev in enumerate(devices, 1):
        did = dev["id"]["id"]
        slim.append({
            "id": {"id": did},
            "name": dev.get("name", ""),
            "type": dev.get("type", ""),
            "deviceProfileName": dev.get("deviceProfileName", ""),
        })
        try:
            tele[did] = get("/api/plugins/telemetry/DEVICE/%s/values/timeseries" % did, tok)
        except Exception:
            tele[did] = {}
        if i % 20 == 0:
            print("  %d/%d devices" % (i, len(devices)))

    now = int(time.time() * 1000)
    out = {
        "generated": time.strftime("%Y-%m-%d %H:%M:%S"),
        "ts": now,
        "host": HOST,
        "devices": slim,
        "tele": tele,
    }

    # Refuse to publish anything that looks like a credential.
    blob = json.dumps(out)
    for bad in (PASS, "accessToken", "credentialsValue"):
        if bad and bad in blob:
            sys.exit("Refusing to write: snapshot contains %r" % bad[:12])

    os.makedirs(os.path.dirname(DEST), exist_ok=True)
    with open(DEST, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, separators=(",", ":"))

    keys = sum(len(v) for v in tele.values())
    fresh = sum(1 for d in slim
                if tele.get(d["id"]["id"]) and
                max((e[0]["ts"] for e in tele[d["id"]["id"]].values() if e), default=0)
                > now - 10 * 60 * 1000)
    print("snapshot: %d devices, %d telemetry keys, %d live at capture -> %s (%.0f KB)"
          % (len(slim), keys, fresh, DEST, os.path.getsize(DEST) / 1024.0))


if __name__ == "__main__":
    main()
