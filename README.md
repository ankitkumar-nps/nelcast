# Nelcast Pedapariya — captured plant data

A single static page, published to GitHub Pages: what MetalCloud reads from
the plant's PLCs, PLC by PLC, plus the energy-meter map.

One scrolling tab strip across the top — **Overview**, one tab per PLC, and
**Energy meters**. Each PLC board shows that PLC's identity (address, CPU,
rack/slot, gateway, line), how much of its map is arriving, the provenance of
its tag names, and every register with its live value.

## How it gets its data

GitHub Pages is static hosting — no server, no runtime environment — so a
credential placed in this build would be readable by anyone viewing source.
There is none, and there is nothing to read it with:

```
tools/make_snapshot.py   runs on a trusted machine, logs in to ThingsBoard,
                         writes data/snapshot.json
index.html               reads that one file
```

The published page **makes exactly one network request for its data** and no
API calls at all. It ships no ThingsBoard client, no server address, no
credential and no polling timer. The Refresh button re-reads the same file.

**Device status and ages are measured from the moment the snapshot was taken,
never from now.** A PLC that was reporting at capture keeps reading *Live*;
the header states how old the snapshot is. Without this, everything would
decay to *Down* six hours after a refresh and misrepresent the plant.

If the snapshot will not load the page says so plainly. It has no sign-in to
fall back to — an internal login form has no business on a public URL.

## Scope

This is a customer page and carries one customer's data. The scope gate runs
where data *enters* the page, so a device belonging to another plant never
reaches state and cannot be counted, drawn, searched or exported — even if a
snapshot were generated with a fleet-wide login. `make_snapshot.py` applies
the same filter server-side and never even requests another plant's
telemetry.

## Refreshing it

```powershell
$env:TB_USER = '<thingsboard login>'
$env:TB_PASS = '<password>'
powershell -ExecutionPolicy Bypass -File refresh.ps1
```

That regenerates the snapshot, commits it and pushes. Pages republishes in
about a minute. The credentials never leave your shell: the script renews its
JWT mid-run, and refuses to write a snapshot containing a password or token,
whether as a value or embedded in text.

## Rebuilding the page

The register map is embedded in `index.html`, not loaded from the snapshot.
It is generated from the project record in `NowPurchase/IOT_INTEGRATIONS`,
branch `nelcast/pedapariya-s7-plc-capture`:

```
python tools/export_register_map_json.py     # in nelcast-pedapariya/
python tools/inject_register_map.py <path to index.html>
python tools/rebuild_page.py                 # view layer; byte-idempotent
```

Sources are `np_plc_tags.json`, `C_mixer_kw_tags.json`, `np_cooler_collect.py`
and `em6400ng_poll.py` — the same ones behind the workbook given to the
plant's PLC team, so the two cannot drift.

**Named** rows are anchored to the plant's own WinCC/TIA export or to two
discriminating HMI values. **Candidate** rows are read and stored but their
meaning is not established — they are published so the plant's PLC team can
name them, not as delivered data. All PLC access is read-only; no write
function is deployed on any gateway.

## A note on who can read this

This site is public. `robots.txt` and a `noindex` tag keep it out of search
results, but anyone with the link can open it, and it contains Nelcast plant
detail: PLC IP addresses, CPU models, gateway names, the SCADA PC hostname and
the HMI anchor notes. Published deliberately — just know that is the trade.

The page no longer carries NowPurchase's customer list or any internal
hostname, and the snapshot holds no tokens, credentials or device access keys.
