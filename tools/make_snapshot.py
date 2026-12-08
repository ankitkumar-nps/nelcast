# -*- coding: utf-8 -*-
"""Write data/snapshot.json for the published Nelcast Pedapariya status page.

GitHub Pages is static hosting: there is no server and no runtime env, so a
credential placed in the build would be readable by anyone viewing source.
This script keeps credentials out of the published site entirely - it runs on
a trusted machine, logs in here, and writes only the resulting data.

    $env:TB_HOST  = 'https://iot.iotnp.com'   # optional, this is the default
    $env:TB_USER  = '<thingsboard login>'
    $env:TB_PASS  = '<password>'
    $env:TB_SCOPE = 'nelcast,loramendi,pedapariya'   # optional, this is the default
    python tools\\make_snapshot.py

Standard library only - no pip install. Read-only against ThingsBoard.

SCOPE
-----
The published page is a customer page. Only devices whose name matches
TB_SCOPE are fetched, written or published: no other plant's telemetry is
read from the server at all, and the script refuses to write a snapshot that
somehow contains one. Set TB_SCOPE to an empty string for the whole fleet -
do that only for a build that stays on your own machine.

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

# Device-name keywords that define this build's customer. Case-insensitive
# substring match, same rule the page's FOUNDRY_MAP uses for the same plant.
SCOPE_DEFAULT = "nelcast,loramendi,pedpariya,pedapariya"
SCOPE = [k.strip().lower()
         for k in os.environ.get("TB_SCOPE", SCOPE_DEFAULT).split(",")
         if k.strip()]

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEST = os.path.join(ROOT, "data", "snapshot.json")

if not USER or not PASS:
    sys.exit("Set TB_USER and TB_PASS in the environment first "
             "(see the comment at the top of this file).")

CTX = ssl.create_default_context()


def _post(path, payload, token=None):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["X-Authorization"] = "Bearer " + token
    req = urllib.request.Request(
        HOST + path, method="POST",
        data=json.dumps(payload).encode("utf-8"), headers=headers)
    with urllib.request.urlopen(req, timeout=30, context=CTX) as r:
        return json.loads(r.read().decode("utf-8"))


class Session(object):
    """A ThingsBoard JWT that renews itself.

    TB access tokens expire in about 15 minutes. A fleet-wide fetch can run
    longer than that, and the failure mode is a 401 most of the way through -
    so renew on a timer well inside the window, and once more on an actual
    401 in case the server's lifetime is shorter than we assume.
    """

    RENEW_AFTER = 10 * 60          # seconds; comfortably inside TB's ~15 min
    _RETRYABLE = (401, 403)

    def __init__(self, user, password):
        d = _post("/api/auth/login", {"username": user, "password": password})
        self.token = d["token"]
        self.refresh_token = d.get("refreshToken", "")
        self.issued = time.time()
        self.renewals = 0

    def _renew(self):
        """Prefer the refresh token; fall back to a fresh login."""
        try:
            if self.refresh_token:
                d = _post("/api/auth/token", {"refreshToken": self.refresh_token})
                self.token = d["token"]
                self.refresh_token = d.get("refreshToken", self.refresh_token)
                self.issued = time.time()
                self.renewals += 1
                return
        except Exception:
            pass
        d = _post("/api/auth/login", {"username": USER, "password": PASS})
        self.token = d["token"]
        self.refresh_token = d.get("refreshToken", "")
        self.issued = time.time()
        self.renewals += 1

    def get(self, path):
        if time.time() - self.issued > self.RENEW_AFTER:
            self._renew()
        try:
            return self._raw_get(path)
        except urllib.error.HTTPError as e:
            if e.code not in self._RETRYABLE:
                raise
            self._renew()
            return self._raw_get(path)

    def _raw_get(self, path):
        req = urllib.request.Request(
            HOST + path, headers={"X-Authorization": "Bearer " + self.token})
        with urllib.request.urlopen(req, timeout=60, context=CTX) as r:
            return json.loads(r.read().decode("utf-8"))


def in_scope(name):
    if not SCOPE:
        return True
    n = (name or "").lower()
    return any(k in n for k in SCOPE)


def _walk(o):
    """Every scalar and key in a nested structure."""
    if isinstance(o, dict):
        for k, v in o.items():
            yield k
            for x in _walk(v):
                yield x
    elif isinstance(o, (list, tuple)):
        for v in o:
            for x in _walk(v):
                yield x
    else:
        yield o


def find_secrets(obj, secrets):
    """Names of any secret that reached the snapshot.

    Two tests, because neither alone is right. An exact match over every
    value catches a short password that a substring scan of the whole blob
    could never flag without also firing on ordinary device names. A
    substring scan catches a long secret embedded inside a larger string -
    a JWT pasted into an attribute, say. Short secrets are not substring
    scanned: 'p' occurs in every snapshot ever written, and a guard that
    cries wolf gets deleted.
    """
    NAMED = {"accessToken", "credentialsValue"}
    secrets = [s for s in secrets if s]
    values = set()
    for v in _walk(obj):
        values.add(v if isinstance(v, str) else str(v))

    hits = []
    if values & NAMED:
        hits.append("a credentials field")
    for s in secrets:
        if s in values:
            hits.append("a secret as a value")
            break
    blob = None
    for s in secrets:
        if len(s) >= 12:
            if blob is None:
                blob = json.dumps(obj)
            if s in blob:
                hits.append("a secret embedded in text")
                break
    return hits


def main():
    try:
        s = Session(USER, PASS)
    except urllib.error.HTTPError as e:
        sys.exit("Login failed: HTTP %s. Check TB_USER / TB_PASS." % e.code)
    except Exception as e:
        sys.exit("Cannot reach %s: %s" % (HOST, e))

    devices, page = [], 0
    while True:
        try:
            d = s.get("/api/tenant/deviceInfos?pageSize=100&page=%d"
                      "&sortProperty=name&sortOrder=ASC" % page)
        except urllib.error.HTTPError:
            d = s.get("/api/tenant/devices?pageSize=100&page=%d" % page)
        devices += d.get("data", [])
        if not d.get("hasNext"):
            break
        page += 1
        if page > 60:
            break

    seen = len(devices)
    devices = [d for d in devices if in_scope(d.get("name", ""))]
    print("%d devices on the server, %d in scope (%s)"
          % (seen, len(devices), ", ".join(SCOPE) if SCOPE else "no filter"))
    if SCOPE and not devices:
        sys.exit("Nothing matched TB_SCOPE - refusing to publish an empty snapshot.")

    # Telemetry is fetched only for in-scope devices: another plant's readings
    # are never even requested from the server.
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
            tele[did] = s.get("/api/plugins/telemetry/DEVICE/%s/values/timeseries" % did)
        except Exception:
            tele[did] = {}
        if i % 20 == 0:
            print("  %d/%d devices" % (i, len(devices)))

    now = int(time.time() * 1000)
    out = {
        "generated": time.strftime("%Y-%m-%d %H:%M:%S"),
        "ts": now,
        "host": HOST,
        "scope": SCOPE,
        "devices": slim,
        "tele": tele,
    }

    # Refusals before anything is written, because this file is published.
    #
    # Empty telemetry is the dangerous one. Each device's fetch is wrapped in
    # a try/except that falls back to {}, so when the server is unwell every
    # device "succeeds" with no keys, this script exits 0, and the caller
    # cheerfully commits and publishes a dashboard with nothing on it. That
    # happened on 2026-12-08 (commit bfe54b7) while ThingsBoard was returning
    # 500s. A snapshot with devices but no readings is a failure, not data.
    total_keys = sum(len(v) for v in tele.values())
    if slim and total_keys == 0:
        sys.exit("Refusing to write: %d device(s) but ZERO telemetry keys - "
                 "the server is probably failing. Keeping the previous "
                 "snapshot." % len(slim))

    stray = [d["name"] for d in slim if not in_scope(d["name"])]
    if stray:
        sys.exit("Refusing to write: out-of-scope device(s) present: %s"
                 % ", ".join(stray[:5]))

    leak = find_secrets(out, [PASS, s.token, s.refresh_token])
    if leak:
        sys.exit("Refusing to write: snapshot contains %s" % ", ".join(leak))

    os.makedirs(os.path.dirname(DEST), exist_ok=True)
    with open(DEST, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, separators=(",", ":"))

    keys = sum(len(v) for v in tele.values())
    fresh = sum(1 for d in slim
                if tele.get(d["id"]["id"]) and
                max((e[0]["ts"] for e in tele[d["id"]["id"]].values() if e), default=0)
                > now - 10 * 60 * 1000)
    print("snapshot: %d devices, %d telemetry keys, %d live at capture, "
          "%d token renewal(s) -> %s (%.0f KB)"
          % (len(slim), keys, fresh, s.renewals, DEST,
             os.path.getsize(DEST) / 1024.0))


if __name__ == "__main__":
    main()
