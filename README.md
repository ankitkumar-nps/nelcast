# NowPurchase IoT Status — published page

A single static page: fleet device status across every plant, plus the Nelcast
Pedapariya captured-data view (PLC register map and the energy-meter map).

Live at the repository's GitHub Pages URL.

## How it gets its data

GitHub Pages is static hosting — there is no server and no runtime environment,
so **a credential placed in this build would be readable by anyone viewing
source**. It is therefore not here. Instead:

```
tools/make_snapshot.py   runs on a trusted machine, logs in to ThingsBoard,
                         writes data/snapshot.json
index.html               reads that file. No login, no secret.
```

`index.html` detects the snapshot at load. If it is missing — as when the file
is opened locally — the page falls back to a sign-in card and talks to
ThingsBoard directly, so the same file works both ways.

**Device status and ages are measured from the moment the snapshot was taken,
never from now.** A device that was live at capture keeps reading *Live*; the
header states how old the snapshot is. Without this, everything would decay to
*Down* six hours after a refresh and misrepresent the plant.

## Refreshing it

```powershell
$env:TB_USER = 'you@nowpurchase.com'
$env:TB_PASS = '<password>'
powershell -ExecutionPolicy Bypass -File refresh.ps1
```

That regenerates the snapshot, commits it and pushes. Pages republishes in
about a minute. The credentials never leave your shell.

## The Nelcast register map

The register map is embedded in `index.html`, not loaded from the snapshot. It
is generated from the project record in `NowPurchase/IOT_INTEGRATIONS`, branch
`nelcast/pedapariya-s7-plc-capture`:

```
python tools/export_register_map_json.py     # in nelcast-pedapariya/
python tools/inject_register_map.py <path to index.html>
```

Sources are `np_plc_tags.json`, `C_mixer_kw_tags.json`, `np_cooler_collect.py`
and `em6400ng_poll.py` — the same ones behind the workbook given to the plant's
PLC team, so the two cannot drift. Re-run both after any tag-file change.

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

The snapshot itself holds no tokens, credentials or device access keys;
`make_snapshot.py` refuses to write a file that contains any.
