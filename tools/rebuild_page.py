# -*- coding: utf-8 -*-
"""Rebuild the published page as a PLC-wise board behind a scrolling tab bar.

Keeps: the <head>, the design-token stylesheet, and the generated register map.
Replaces: the whole body and view layer.

Drops, deliberately:
  * the device tab and its drawer
  * FOUNDRY_MAP (109 NowPurchase customer names, published in page source)
  * the ThingsBoard auth layer, host URL and 30 s poll - a published build
    reads one JSON file and makes no API calls at all
"""
import io
import re
import sys

P = r"C:\Users\krish\np-iot-status-pages\index.html"
src = io.open(P, encoding="utf-8").read()

# ---- salvage the two pieces worth keeping ---------------------------------
MARK = "/* ==== NP-BOARD-CSS ==== */"
head = src[:src.index("</style>")]                      # doctype, head, all CSS
if MARK in head:                                        # re-run: drop our own CSS
    head = head[:head.index(MARK)]
m = re.search(r"const NELCAST_MAP = /\*__NELCAST_MAP__\*/.*?;\n", src, re.S)
if not m:
    m = re.search(r"const NELCAST_MAP = .*?;\n", src, re.S)
if not m:
    sys.exit("register map not found - refusing to rebuild")
MAP = m.group(0).rstrip("\n")
if "/*__NELCAST_MAP__*/" not in MAP:          # keep the injector's marker alive
    MAP = MAP.replace("const NELCAST_MAP = ",
                      "const NELCAST_MAP = /*__NELCAST_MAP__*/", 1)

if "FOUNDRY_MAP" not in src:
    print("note: FOUNDRY_MAP already absent")

CSS = u"""
/* ==== NP-BOARD-CSS ==== */
/* ============================================================
   TOP-NAV SHELL - replaces the sidebar layout. One scrolling
   tab strip, one board. Nothing below the fold on a tab switch.
   ============================================================ */
.app{display:flex;flex-direction:column;height:100vh;overflow:hidden;padding:14px;gap:12px}
.tb-brand{display:flex;align-items:center;gap:12px;min-width:0}
.tb-ttl{font:700 14px var(--font-heading);color:var(--text-heading-primary);white-space:nowrap}
.tb-sub{font:500 10px var(--font-mono);color:var(--text-body-secondary);white-space:nowrap}

.tabsbar{display:flex;align-items:center;gap:8px;flex-shrink:0}
.tnav{width:30px;height:30px;flex-shrink:0;border-radius:10px;border:1px solid var(--stroke-primary);
  background:var(--surface-card-primary);box-shadow:var(--shadow-drop);color:var(--icon-primary);
  display:flex;align-items:center;justify-content:center;cursor:pointer;font-size:15px}
.tnav:hover{background:var(--blue-100);color:var(--blue-700)}
.tabs{flex:1;min-width:0;display:flex;align-items:center;gap:6px;overflow-x:auto;overflow-y:hidden;
  scroll-behavior:smooth;padding:4px 2px;scrollbar-width:none;-ms-overflow-style:none}
.tabs::-webkit-scrollbar{display:none}
.tab{flex-shrink:0;display:flex;align-items:center;gap:7px;height:34px;padding:0 13px;border-radius:12px;
  background:var(--surface-card-primary);border:1px solid var(--stroke-primary);cursor:pointer;
  font:600 12px var(--font-heading);color:var(--text-body-secondary);white-space:nowrap;
  box-shadow:var(--shadow-drop);transition:background .13s,color .13s,border-color .13s}
.tab:hover{color:var(--blue-700);border-color:var(--blue-600)}
.tab.on{background:var(--blue-600);border-color:var(--blue-600);color:#fff}
.tab i{font-size:14px}
.tab .n{font:var(--font-numeric);font-size:10px;opacity:.7}
.tab.on .n{opacity:.9}
.tab-g{flex-shrink:0;display:flex;align-items:center;height:22px;padding:0 4px 0 10px;
  margin-left:2px;border-left:1px solid var(--stroke-primary);
  font:700 9px var(--font-mono);letter-spacing:.09em;text-transform:uppercase;
  color:var(--text-body-secondary);opacity:.65;white-space:nowrap}
.tab-g.first{border-left:0;padding-left:2px;margin-left:0}

.board{flex:1;display:flex;flex-direction:column;gap:14px;min-height:0;overflow:hidden}
.bscroll{flex:1;min-height:0;overflow-y:auto;display:flex;flex-direction:column;gap:14px;padding-right:2px}
/* Column flex children shrink by default, which squeezed a long table inside
   a .panel down to two visible rows instead of letting the area scroll. */
.bscroll > *{flex:0 0 auto}

.meta{display:flex;flex-wrap:wrap;background:var(--surface-card-primary);border-radius:var(--radius-lg);
  box-shadow:var(--shadow-drop);overflow:hidden;flex-shrink:0}
.meta-i{flex:1;min-width:140px;padding:13px 18px;border-right:1px solid var(--stroke-primary)}
.meta-i:last-child{border-right:0}
.meta-k{font:700 9px var(--font-mono);letter-spacing:.08em;text-transform:uppercase;
  color:var(--text-body-secondary)}
.meta-v{font:600 12px var(--font-mono);color:var(--text-heading-primary);margin-top:3px;word-break:break-word}

.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(248px,1fr));gap:14px}
.card{background:var(--surface-card-primary);border-radius:var(--radius-lg);box-shadow:var(--shadow-drop);
  padding:16px 18px;cursor:pointer;border:1px solid transparent;
  transition:border-color .13s,transform .13s}
.card:hover{border-color:var(--blue-600);transform:translateY(-1px)}
.card-n{font:600 13px var(--font-heading);color:var(--text-heading-primary)}
.card-s{font:500 11px var(--font-mono);color:var(--text-body-secondary);margin-top:3px;
  overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.card-f{display:flex;align-items:center;gap:6px;margin-top:13px;flex-wrap:wrap}

.gws{display:flex;gap:10px;flex-wrap:wrap;flex-shrink:0}
.gw{display:flex;align-items:center;gap:10px;padding:10px 15px;border-radius:12px;
  background:var(--surface-card-primary);box-shadow:var(--shadow-drop)}
.gw-n{font:600 12px var(--font-mono);color:var(--text-heading-primary)}
.gw-s{font:500 10px var(--font-mono);color:var(--text-body-secondary)}

/* Collapsible note. Provenance sits above the data where it belongs, but
   folded shut - a 5-line anchor note left the register table 4 rows tall. */
.nt{padding:0}
.nt>summary{list-style:none;cursor:pointer;padding:12px 20px;display:flex;align-items:center;gap:8px;
  font:700 10px var(--font-mono);letter-spacing:.08em;text-transform:uppercase;
  color:var(--text-body-secondary)}
.nt>summary::-webkit-details-marker{display:none}
.nt>summary:hover{color:var(--blue-700)}
.nt>summary i{margin-left:auto;font-size:15px;transition:transform .15s}
.nt[open]>summary i{transform:rotate(180deg)}
.nt>.nbody{padding:0 20px 15px;font:var(--font-caption);line-height:1.75;color:var(--text-body-primary)}

.bnr{border-left:3px solid var(--yellow-600);flex-shrink:0}
.bl{margin:8px 0 0;padding:0 0 0 18px}
.bl li{margin-bottom:7px;line-height:1.65}
.grp{padding:12px 16px 6px;font:700 10px var(--font-mono);letter-spacing:.08em;
  text-transform:uppercase;color:var(--text-body-secondary);background:var(--surface-table-header)}
@media(max-width:900px){ .app{padding:10px;gap:10px} .meta-i{min-width:120px} }
"""

BODY = u"""</style>
</head>
<body class="light">

<!-- ───────── LOADING / UNAVAILABLE ───────── -->
<div class="gate" id="gate">
  <div class="gate-card">
    <div class="gate-logo">
      <div class="mark"><i class="ri-stack-line"></i></div>
      <div>
        <div class="brand-n">MetalCloud</div>
        <div class="brand-s">Nelcast Pedapariya</div>
      </div>
    </div>
    <div id="gateTtl" style="font:var(--font-h4);color:var(--text-heading-primary);margin-bottom:9px">
      Loading plant data</div>
    <div id="gateMsg" style="font:500 12px var(--font-mono);color:var(--text-body-secondary);line-height:1.7">
      Reading the latest published snapshot.</div>
  </div>
</div>

<!-- ───────── APP ───────── -->
<div class="app" id="app" style="display:none">

  <header class="topbar">
    <div class="tb-brand">
      <div class="mark"><i class="ri-stack-line"></i></div>
      <div>
        <div class="tb-ttl">Nelcast Pedapariya</div>
        <div class="tb-sub" id="brandSub">Captured plant data · MetalCloud</div>
      </div>
    </div>
    <div class="tb-act">
      <span class="stamp" id="lastUpdate"></span>
      <div class="icon-btn" onclick="toggleTheme()" title="Toggle theme" id="themeBtn"><i class="ri-moon-line"></i></div>
      <button class="btn btn-ghost" onclick="exportCsv()"><i class="ri-download-line"></i>Export</button>
      <button class="btn btn-primary" id="refreshBtn" onclick="manualRefresh()">
        <i class="ri-refresh-line"></i>Refresh</button>
    </div>
  </header>

  <div class="tabsbar">
    <button class="tnav" onclick="scrollTabs(-1)" title="Scroll tabs left"><i class="ri-arrow-left-s-line"></i></button>
    <div class="tabs" id="tabs"></div>
    <button class="tnav" onclick="scrollTabs(1)" title="Scroll tabs right"><i class="ri-arrow-right-s-line"></i></button>
  </div>

  <div class="board" id="board"></div>
</div>

<script>
/* ============================================================
   CONFIG

   This is a PUBLISHED build. It reads exactly one file -
   data/snapshot.json, written on a trusted machine by
   tools/make_snapshot.py - and makes no API calls, holds no
   credentials and knows no server address. The refresh button
   re-reads that same file; there is no polling.
   ============================================================ */
const CFG = {
  LIVE_MS:  10 * 60 * 1000,        // newer than this -> Live
  STALE_MS: 6 * 60 * 60 * 1000,    // older than this -> Down
  SNAPSHOT: 'data/snapshot.json',
};

/* Raw / housekeeping keys - never shown as a device's headline reading. */
const NOISE = /^(cand_|log$|logship|wd_|sw_|svc_|spool|rssi$|uptime)/i;

/* Scope gate. This build belongs to one customer; a device that is not
   theirs never reaches state, so it cannot be counted, drawn or exported
   even if a snapshot were generated with a wider login. */
const SCOPE_KEYS = ['nelcast','loramendi','pedpariya','pedapariya'];
function inScope(d){
  const n = (d && d.name || '').toLowerCase();
  return SCOPE_KEYS.some(k => n.includes(k));
}
function applyScope(devs){ return (devs||[]).filter(inScope); }

/* ============================================================
   NELCAST PEDAPARIYA REGISTER MAP
   Generated by nelcast-pedapariya/tools/export_register_map_json.py from the
   committed project record: np_plc_tags.json, C_mixer_kw_tags.json,
   np_cooler_collect.py and em6400ng_poll.py. Nothing here is hand-written.
   ============================================================ */
__MAP__

/* Short tab labels. Keyed by the exporter's own panel id, with a derived
   fallback so a PLC added upstream still gets a sensible tab. */
const SHORT = {
  fa3573:'FA3573 main', plc_hyd:'Hydraulics', plc_kev:'Sister line',
  sand_cooler:'Sand coolers', cpu704_sandplant:'KW mixer',
  spc_1:'Sand test 1', spc_2:'Sand test 2',
  field_9:'Field .9', field_10:'Field .10', field_61:'Field .61',
  field_62:'Field .62', field_63:'Field .63',
  loramendi:'Core shooter', mdr3:'MDR3 mixer',
};
const SEG = {
  _ov:'', A_moulding:'Moulding', B_sand_cooler:'Sand coolers',
  C_mixer:'Sand plant', D_loramendi:'Core shop', _meters:'Energy',
};
function shortName(p){
  if(SHORT[p.panel]) return SHORT[p.panel];
  const t = (p.title||'').replace(/\\s*\\([^)]*\\)/g,'').trim();
  const tail = t.includes(' - ') ? t.slice(t.lastIndexOf(' - ')+3) : t;
  const s = tail.charAt(0).toUpperCase()+tail.slice(1);
  return s.length>20 ? s.slice(0,19)+'\\u2026' : s;
}

/* ============================================================
   STATE
   ============================================================ */
const S = {
  devices:[], tele:{}, live:{},
  snapshotAt:0, snapshotGen:'',
  tab:'overview', status:'CONFIRMED', q:'',
  fetches:0,                       // every network request this page makes
};

/* ============================================================
   THEME
   ============================================================ */
function toggleTheme(){
  const dark = document.body.classList.contains('dark');
  document.body.classList.toggle('dark', !dark);
  document.body.classList.toggle('light', dark);
  document.getElementById('themeBtn').innerHTML =
    dark ? '<i class="ri-moon-line"></i>' : '<i class="ri-sun-line"></i>';
  try{ localStorage.setItem('np_theme', dark?'light':'dark'); }catch(e){}
}
(function(){
  try{
    if(localStorage.getItem('np_theme')==='dark'){
      document.body.classList.add('dark'); document.body.classList.remove('light');
      document.getElementById('themeBtn').innerHTML = '<i class="ri-sun-line"></i>';
    }
  }catch(e){}
})();

/* ============================================================
   DATA - one file, no credentials, no polling

   Status and ages are measured from the moment the snapshot was taken,
   never from now, so nothing drifts to "Down" simply because the file is
   old. The header states how old it is.
   ============================================================ */
async function loadSnapshot(){
  const btn = document.getElementById('refreshBtn');
  if(btn) btn.classList.add('spin');
  let ok = false;
  try{
    S.fetches++;
    const r = await fetch(CFG.SNAPSHOT+'?t='+Date.now(), {cache:'no-store'});
    if(r.ok){
      const d = await r.json();
      if(d && Array.isArray(d.devices)){
        S.devices    = applyScope(d.devices);
        S.tele       = d.tele || {};
        /* A placeholder snapshot has ts 0. Never substitute "now" for it:
           that stamps the page as freshly captured and makes an unpublished
           plant look like a plant that has gone dark. */
        S.snapshotAt = d.ts || 0;
        S.snapshotGen= d.generated || '';
        buildLive();
        ok = true;
      }
    }
  }catch(e){}
  if(btn) btn.classList.remove('spin');
  if(ok){ stampSnapshot(); renderTabs(); renderBoard(); }
  return ok;
}
function manualRefresh(){ loadSnapshot(); }

function hasData(){ return S.snapshotAt > 0 && S.devices.length > 0; }

function stampSnapshot(){
  if(!hasData()){
    document.getElementById('lastUpdate').textContent = 'No data snapshot published yet';
    return;
  }
  const age = Math.max(0, Math.floor((Date.now()-S.snapshotAt)/1000));
  const h = Math.floor(age/3600), m = Math.floor(age%3600/60);
  document.getElementById('lastUpdate').textContent =
    'Snapshot ' + new Date(S.snapshotAt).toLocaleString('en-IN',
      {day:'2-digit',month:'short',hour:'2-digit',minute:'2-digit',hour12:false}) +
    ' \\u00b7 ' + (h ? h+'h '+m+'m' : m+'m') + ' old';
}

/* Latest value per telemetry key, across the plant's devices. Built once
   per load, not per render - the boards read it thousands of times. */
function buildLive(){
  const idx = {};
  S.devices.forEach(d=>{
    const t = S.tele[d.id.id] || {};
    for(const k in t){
      const e = t[k] && t[k][0];
      if(!e) continue;
      if(!idx[k] || e.ts > idx[k].ts) idx[k] = {value:e.value, ts:e.ts, dev:d.name};
    }
  });
  S.live = idx;
}

/* ============================================================
   DERIVE
   ============================================================ */
const LABEL = {ok:'Live', stale:'Stale', down:'Down', none:'No data'};
function NOW(){ return S.snapshotAt || Date.now(); }
function newestTs(id){
  const t = S.tele[id]; if(!t) return 0;
  let m = 0;
  for(const k in t){ const e=t[k]&&t[k][0]; if(e&&e.ts>m) m=e.ts; }
  return m;
}
function stateOf(ts){
  if(!ts) return 'none';
  const age = NOW()-ts;
  if(age < CFG.LIVE_MS)  return 'ok';
  if(age < CFG.STALE_MS) return 'stale';
  return 'down';
}
function statusOf(id){ return stateOf(newestTs(id)); }
function ago(ms){
  if(!ms) return '\\u2014';
  let s = Math.max(0,Math.floor((NOW()-ms)/1000));
  if(s<60)    return s+'s';
  if(s<3600)  return Math.floor(s/60)+'m';
  if(s<86400) return Math.floor(s/3600)+'h '+Math.floor(s%3600/60)+'m';
  return Math.floor(s/86400)+'d '+Math.floor(s%86400/3600)+'h';
}
function fmt(v){
  if(v===null||v===undefined||v==='') return '\\u2014';
  if(typeof v==='boolean') return v?'true':'false';
  if(typeof v==='object') return JSON.stringify(v).slice(0,60);
  const n = Number(v);
  if(!isNaN(n) && isFinite(n)){
    if(Number.isInteger(n)) return String(n);
    return (Math.abs(n)<1000) ? n.toFixed(3).replace(/\\.?0+$/,'') : n.toFixed(1);
  }
  const s = String(v);
  return s.length>26 ? s.slice(0,26)+'\\u2026' : s;
}
function esc(s){
  return String(s==null?'':s).replace(/[&<>"]/g,
    c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
}

/* Per-PLC roll-up: how much of this PLC's map is actually arriving. */
function plcStats(p){
  let named=0, rep=0, newest=0;
  (p.rows||[]).forEach(r=>{
    if(r.s==='CONFIRMED') named++;
    const l = S.live[r.k];
    if(l){ rep++; if(l.ts>newest) newest=l.ts; }
  });
  return {named, cand:(p.rows||[]).length-named, rep, newest,
          total:(p.rows||[]).length, state:stateOf(newest)};
}
/* Gateway health, judged by the DATA rather than by device names.
   ThingsBoard device names do not carry the gateway id - matching on them
   reported every gateway as absent while 800+ of its own registers were
   arriving. A gateway is reporting when keys belonging to its own PLCs are
   present, which is what "this gateway is working" actually means. */
function gwList(){
  const names = [], keysOf = {};
  (NELCAST_MAP.plcs||[]).forEach(p=>{
    if(!p.gateway) return;
    if(names.indexOf(p.gateway) < 0){ names.push(p.gateway); keysOf[p.gateway] = {}; }
    (p.rows||[]).forEach(r=>{ keysOf[p.gateway][r.k] = 1; });
  });
  names.sort();
  return names.map(n=>{
    const want = keysOf[n];
    let ts = 0, hits = 0;
    for(const k in S.live){
      if(want[k]){ hits++; if(S.live[k].ts > ts) ts = S.live[k].ts; }
    }
    return {name:n, tags:hits, ts, state: hits ? stateOf(ts) : 'none'};
  });
}

/* ============================================================
   TABS
   ============================================================ */
const TABS = [{id:'overview', label:'Overview', icon:'ri-dashboard-3-line', seg:'_ov'}]
  .concat((NELCAST_MAP.plcs||[]).map((p,i)=>({
     id:'plc'+i, label:shortName(p), full:p.title, icon:'ri-cpu-line',
     seg:p.segment, plc:i, n:(p.rows||[]).length })))
  .concat([{id:'meters', label:'Energy meters', icon:'ri-flashlight-line',
            seg:'_meters', n:((NELCAST_MAP.meters||{}).rows||[]).length}]);

function renderTabs(){
  let html = '', last = null, first = true;
  TABS.forEach(t=>{
    if(t.seg!==last && SEG[t.seg]){
      html += '<div class="tab-g'+(first?' first':'')+'">'+esc(SEG[t.seg])+'</div>';
      first = false;
    }
    last = t.seg;
    html += '<div class="tab '+(S.tab===t.id?'on':'')+'" id="tab_'+t.id+'" '+
            'onclick="setTab(\\''+t.id+'\\')" title="'+esc(t.full||t.label)+'">'+
            '<i class="'+t.icon+'"></i><span>'+esc(t.label)+'</span>'+
            (t.n!=null ? '<span class="n">'+t.n+'</span>' : '')+'</div>';
  });
  document.getElementById('tabs').innerHTML = html;
}
function setTab(id){
  S.tab = id; S.q = ''; S.status = 'CONFIRMED';
  renderTabs(); renderBoard();
  const el = document.getElementById('tab_'+id);
  if(el && el.scrollIntoView) el.scrollIntoView({inline:'center', block:'nearest', behavior:'smooth'});
}
function scrollTabs(dir){
  const t = document.getElementById('tabs');
  if(t) t.scrollLeft += dir*300;
}

/* ============================================================
   RENDER
   ============================================================ */
function tile(ic,bg,col,val,lab,sub){
  return '<div class="stat"><div class="stat-ic" style="background:'+bg+';color:'+col+'">'+
    '<i class="'+ic+'"></i></div><div><div class="stat-v" style="color:'+col+'">'+val+'</div>'+
    '<div class="stat-l">'+lab+'</div><div class="stat-s">'+sub+'</div></div></div>';
}
function pill(st){ return '<span class="pill '+st+'"><span class="d"></span>'+LABEL[st]+'</span>'; }
/* Shown on every board while no data snapshot exists. Without it the page
   renders a complete map with every value blank, which reads as a plant that
   has gone offline rather than one whose first snapshot is not published. */
function banner(){
  if(hasData()) return '';
  return '<div class="note bnr"><div class="note-t">No plant data published yet</div>'+
    'The register map on this page is complete and current \\u2014 every PLC, address and '+
    'tag below is real. Live <b>values</b> appear once the first data snapshot is '+
    'published from the plant gateways; until then every reading shows as \\u2014 and every '+
    'PLC reads <b>No data</b>. This is not an outage.</div>';
}
function note(title, html, open){
  return '<details class="note nt"'+(open?' open':'')+'><summary><span>'+esc(title)+'</span>'+
         '<i class="ri-arrow-down-s-line"></i></summary>'+
         '<div class="nbody">'+html+'</div></details>';
}

function renderBoard(){
  const t = TABS.find(x=>x.id===S.tab) || TABS[0];
  if(t.id==='overview')   return renderOverview();
  if(t.id==='meters')     return renderMeters();
  return renderPlc(NELCAST_MAP.plcs[t.plc], t);
}

/* ---------- overview ---------- */
function renderOverview(){
  const M = NELCAST_MAP, T = M.totals||{}, gws = gwList();
  let rep=0, newest=0;
  (M.plcs||[]).forEach(p=>{ const s=plcStats(p); rep+=s.rep; if(s.newest>newest) newest=s.newest; });

  const cards = (M.plcs||[]).map((p,i)=>{
    const s = plcStats(p);
    return '<div class="card" onclick="setTab(\\'plc'+i+'\\')">'+
      '<div class="card-n">'+esc(shortName(p))+'</div>'+
      '<div class="card-s" title="'+esc(p.title)+'">'+esc(p.title)+'</div>'+
      '<div class="card-s">'+esc(p.ip)+' \\u00b7 '+esc(p.gateway)+'</div>'+
      '<div class="card-f">'+pill(s.state)+
        '<span class="tag">'+s.named+' named</span>'+
        '<span class="tag">'+s.cand+' candidate</span>'+
      '</div></div>';
  }).join('');

  document.getElementById('board').innerHTML =
    banner()+
    '<div class="stats">'+
      tile('ri-cpu-line','var(--blue-100)','var(--blue-700)',(M.plcs||[]).length,'PLCs read',
           (T.lines||0)+' lines \\u00b7 '+(T.gateways||0)+' gateways')+
      tile('ri-price-tag-3-line','var(--green-100)','var(--green-600)',T.confirmed||0,'Named tags',
           'meaning verified at the HMI')+
      tile('ri-question-line','var(--yellow-100)','var(--yellow-600)',T.candidates||0,'Candidates',
           'read and stored, not yet named')+
      tile('ri-pulse-line','var(--grey-200)','var(--grey-700)',rep,'Reporting now',
           newest ? 'newest '+ago(newest)+' ago' : 'no data in this snapshot')+
    '</div>'+
    '<div class="bscroll">'+
      '<div class="gws">'+ (gws.map(g=>
        '<div class="gw"><i class="ri-router-line" style="color:var(--blue-600);font-size:17px"></i>'+
        '<div><div class="gw-n">'+esc(g.name)+'</div>'+
        '<div class="gw-s">'+(g.tags?g.tags.toLocaleString('en-IN')+' tags reporting':'no tags in snapshot')+
        (g.ts?' \\u00b7 '+ago(g.ts)+' ago':'')+'</div></div>'+pill(g.state)+'</div>').join('')
        || '<div class="empty" style="padding:18px">No gateways in this snapshot.</div>')+
      '</div>'+
      '<div class="cards">'+cards+'</div>'+
      note('How to read this',
        '<b>Named</b> tags are anchored to the plant\\'s own WinCC/TIA export or to two '+
        'discriminating HMI values \\u2014 their meaning is established. <b>Candidate</b> rows are '+
        'read and stored, but their meaning is not; they are published so the plant\\'s PLC team '+
        'can name them, not as delivered data. All PLC access is <b>read-only</b>: no write '+
        'function is deployed on any gateway. Generated '+esc(M.generated||'')+' from '+
        esc((M.sources||[]).join(', '))+'.')+
    '</div>';
}

/* ---------- one PLC ---------- */
function renderPlc(p, tab){
  if(!p){ document.getElementById('board').innerHTML = '<div class="empty">Unknown PLC.</div>'; return; }
  const s = plcStats(p);
  document.getElementById('board').innerHTML =
    banner()+
    '<div class="stats">'+
      tile('ri-price-tag-3-line','var(--green-100)','var(--green-600)',s.named,'Named tags','meaning verified')+
      tile('ri-question-line','var(--yellow-100)','var(--yellow-600)',s.cand,'Candidates','not yet named')+
      tile('ri-pulse-line','var(--blue-100)','var(--blue-700)',s.rep,'Reporting now','of '+s.total+' registers')+
      tile('ri-time-line','var(--grey-200)','var(--grey-700)',s.newest?ago(s.newest):'\\u2014','Newest data',
           s.newest ? LABEL[s.state] + ' at capture' : 'nothing in this snapshot')+
    '</div>'+
    '<div class="meta">'+
      mi('PLC', p.title)+ mi('Address', p.ip)+ mi('CPU', p.cpu||'\\u2014')+
      mi('Rack / slot', (p.rack!=null?p.rack:'\\u2014')+' / '+(p.slot!=null?p.slot:'\\u2014'))+
      mi('Gateway', p.gateway)+ mi('Line', p.line)+
    '</div>'+
    (p.anchor ? note('How these tags were anchored',
                     esc(p.anchor)+' <i>Source: '+esc(p.source||'')+'.</i>') : '')+
    '<div class="row"><div class="panel">'+
      '<div class="panel-tb">'+
        '<div class="search"><i class="ri-search-line"></i>'+
          '<input id="srch" placeholder="Search address, tag or note\\u2026" oninput="onSearch(this.value)" /></div>'+
        '<div class="chips" style="margin-left:auto">'+
          chip('CONFIRMED','Named',s.named)+chip('CANDIDATE','Candidate',s.cand)+chip('all','All',s.total)+
        '</div>'+
        '<div class="count" id="rowCount"></div>'+
      '</div>'+
      '<div class="scroll" id="rows"></div>'+
    '</div></div>';
  renderRows();
}
function mi(k,v){ return '<div class="meta-i"><div class="meta-k">'+esc(k)+'</div>'+
                         '<div class="meta-v">'+esc(v)+'</div></div>'; }
function chip(k,lab,n){
  return '<div class="chip '+(S.status===k?'on':'')+'" onclick="setStatus(\\''+k+'\\')">'+
         '<span class="lbl">'+lab+'</span><span class="n">('+n+')</span></div>';
}
function setStatus(k){ S.status=k; renderBoard(); }

let _searchT = null;
function onSearch(v){
  S.q = v;
  clearTimeout(_searchT);
  _searchT = setTimeout(renderRows, 110);   // keep typing smooth on a 500-row PLC
}

function visibleRows(){
  const t = TABS.find(x=>x.id===S.tab);
  if(!t || t.plc==null) return [];
  const p = NELCAST_MAP.plcs[t.plc], q = S.q.trim().toLowerCase();
  return (p.rows||[]).filter(r=>{
    if(S.status!=='all' && r.s!==S.status) return false;
    if(!q) return true;
    return (r.a||'').toLowerCase().includes(q)
        || (r.k||'').toLowerCase().includes(q)
        || (r.e||'').toLowerCase().includes(q);
  });
}
function renderRows(){
  const rows = visibleRows();
  const host = document.getElementById('rows');
  const cnt  = document.getElementById('rowCount');
  if(!host) return;
  if(cnt) cnt.textContent = rows.length.toLocaleString('en-IN')+' registers';
  if(!rows.length){
    host.innerHTML = '<div class="empty">No register matches this filter.</div>';
    return;
  }
  host.innerHTML = '<table><thead><tr>'+
    '<th>Address</th><th>Tag</th><th>Type</th><th class="r">Value</th>'+
    '<th class="r">Age</th><th>Note</th></tr></thead><tbody>'+
    rows.map(r=>{
      const l = S.live[r.k];
      return '<tr>'+
        '<td><span class="addr">'+esc(r.a)+'</span></td>'+
        '<td><div class="nm">'+esc(r.k)+'</div>'+
          (r.s==='CANDIDATE' ? '<div class="sub">meaning not established</div>' : '')+'</td>'+
        '<td><span class="tag">'+esc(r.t)+'</span>'+(r.u?'<span class="tag">'+esc(r.u)+'</span>':'')+'</td>'+
        '<td class="r"><span class="val'+(l?' has':'')+'">'+(l?esc(fmt(l.value)):'\\u2014')+'</span></td>'+
        '<td class="r"><span class="val">'+(l?ago(l.ts):'\\u2014')+'</span></td>'+
        '<td><div class="sub">'+esc(r.e||'')+'</div></td>'+
      '</tr>';
    }).join('')+'</tbody></table>';
}

/* ---------- energy meters ----------

   Two separate things live on this board, and they must not be conflated:

   1. The TDU energy feed, which is ARRIVING NOW. Its channels are paired up
      from the ThingsBoard keys themselves (<id>_kw and <id>_kwh).
   2. The EM6400NG direct-Modbus map, which is NOT yet collecting - a planned
      second path to the meters, listed so the plant can see what it covers.

   Channel labels below are derived from the key text, not anchored to a
   drawing or an HMI, so they are shown beside the raw key and marked as
   such. Naming a feeder from a key alone is exactly the guess this project
   does not make.                                                           */
function tduMeters(){
  const out = {};
  S.devices.forEach(d=>{
    const isEnergy = /energy/i.test(d.type||'') || /energy/i.test(d.deviceProfileName||'')
                  || /energy/i.test(d.name||'');
    if(!isEnergy) return;
    const t = S.tele[d.id.id] || {};
    for(const k in t){
      const e = t[k] && t[k][0]; if(!e) continue;
      const m = /^(.*?)_(kwh|kw)$/i.exec(k);
      if(!m) continue;
      const id = m[1], metric = m[2].toLowerCase();
      if(!out[id]) out[id] = {id, kw:null, kwh:null, kwKey:'', kwhKey:'', ts:0, dev:d.name};
      out[id][metric] = e.value;
      out[id][metric==='kw' ? 'kwKey' : 'kwhKey'] = k;
      if(e.ts > out[id].ts) out[id].ts = e.ts;
    }
  });
  return Object.keys(out).sort().map(k=>out[k]);
}
function meterLabel(id){
  return id.replace(/_/g,' ').replace(/\\b([a-z])/g, c=>c.toUpperCase());
}

function renderMeters(){
  const M = NELCAST_MAP.meters || {};
  const rows = M.rows || [];
  const groups = [];
  rows.forEach(r=>{ if(groups.indexOf(r.g)<0) groups.push(r.g); });
  const live = rows.filter(r=>S.live[r.n]).length;

  let body = '';
  groups.forEach(g=>{
    body += '<div class="grp">'+esc(g)+'</div><table><thead><tr>'+
      '<th>Parameter</th><th>Type</th><th class="r">Protocol addr</th>'+
      '<th class="r">Register</th><th class="r">Value</th></tr></thead><tbody>'+
      rows.filter(r=>r.g===g).map(r=>{
        const l = S.live[r.n];
        return '<tr><td><div class="nm">'+esc(r.n)+'</div>'+
          (r.u?'<div class="sub">'+esc(r.u)+'</div>':'')+'</td>'+
          '<td><span class="tag">'+esc(r.t)+'</span></td>'+
          '<td class="r"><span class="addr">'+esc(r.a0)+'</span></td>'+
          '<td class="r"><span class="addr">'+esc(r.reg)+'</span></td>'+
          '<td class="r"><span class="val'+(l?' has':'')+'">'+(l?esc(fmt(l.value)):'\\u2014')+'</span></td>'+
        '</tr>';
      }).join('')+'</tbody></table>';
  });

  /* ---- the live TDU feed ---- */
  const tdu     = tduMeters();
  const withKwh = tdu.filter(m=>m.kwh !== null);
  const newest  = tdu.reduce((a,m)=>Math.max(a,m.ts), 0);

  const tduTable = !tdu.length ? '' :
    '<div class="panel"><div class="grp">Live energy feed \\u2014 '+esc(tdu[0].dev)+'</div>'+
    '<table><thead><tr><th>Channel</th><th>ThingsBoard key</th>'+
    '<th class="r">kW</th><th class="r">kWh</th><th class="r">Age</th>'+
    '</tr></thead><tbody>'+
    tdu.map(m=>
      '<tr><td><div class="nm">'+esc(meterLabel(m.id))+'</div>'+
        (m.kwh===null?'<div class="sub">demand only</div>':'')+'</td>'+
      '<td><span class="addr">'+esc(m.kwKey||m.kwhKey)+'</span></td>'+
      '<td class="r"><span class="val'+(m.kw!==null?' has':'')+'">'+
        (m.kw!==null?esc(fmt(m.kw)):'\\u2014')+'</span></td>'+
      '<td class="r"><span class="val'+(m.kwh!==null?' has':'')+'">'+
        (m.kwh!==null?esc(fmt(m.kwh)):'\\u2014')+'</span></td>'+
      '<td class="r"><span class="val">'+ago(m.ts)+'</span></td></tr>').join('')+
    '</tbody></table></div>';

  document.getElementById('board').innerHTML =
    banner()+
    '<div class="stats">'+
      tile('ri-flashlight-line','var(--green-100)','var(--green-600)',tdu.length,'Channels live',
           tdu.length ? withKwh.length+' with energy totals \\u00b7 newest '+ago(newest)+' ago'
                      : 'no energy feed in this snapshot')+
      tile('ri-dashboard-3-line','var(--blue-100)','var(--blue-700)',rows.length,'Parameters mapped',
           esc(M.model||'')+' \\u2014 planned direct read')+
      tile('ri-pulse-line','var(--grey-200)','var(--grey-700)',live,'Direct read reporting',
           esc(M.status||''))+
      tile('ri-alert-line','var(--yellow-100)','var(--yellow-600)',(M.blockers||[]).length,'Open blockers',
           'before the direct read starts')+
    '</div>'+
    '<div class="bscroll">'+
      tduTable+
      (tdu.length ? note('About these channel names',
        'Each row pairs the <b>_kw</b> and <b>_kwh</b> keys that share a prefix, straight from '+
        'ThingsBoard. The readable name is derived from that key text \\u2014 it is <b>not</b> '+
        'anchored to a single-line diagram or an HMI, so treat it as a label, not as a verified '+
        'identification of which feeder or load it measures. The raw key beside it is the '+
        'authoritative identifier.') : '')+
      note('Second path \\u2014 '+esc(M.status||'')+' (EM6400NG direct Modbus)',
        'This is a <b>separate, planned</b> route to the meters, independent of the live feed '+
        'above: reading the EM6400NG units directly over Modbus for full electrical detail '+
        '(per-phase current and voltage, power factor, frequency). '+
        esc(M.where||'')+'<br><b>Comms:</b> '+esc(M.comms||'')+
        '<br><b>Addressing:</b> '+esc(M.addressing||'')+
        '<br><b>Poller:</b> '+esc(M.poller||''))+
      note('What the direct read still needs', '<ol class="bl">'+
        (M.blockers||[]).map(b=>'<li>'+esc(b)+'</li>').join('')+'</ol>')+
      '<div class="panel">'+body+'</div>'+
    '</div>';
}

/* ============================================================
   EXPORT
   ============================================================ */
function exportCsv(){
  const t = TABS.find(x=>x.id===S.tab) || TABS[0];
  if(t.id==='overview'){
    const rows = [['PLC','Address','CPU','Gateway','Line','Segment','Named','Candidates','Reporting','Newest']];
    (NELCAST_MAP.plcs||[]).forEach(p=>{
      const s = plcStats(p);
      rows.push([p.title,p.ip,p.cpu||'',p.gateway,p.line,p.segment,s.named,s.cand,s.rep,
                 s.newest?new Date(s.newest).toISOString():'']);
    });
    return dlCsv(rows,'nelcast_plc_overview_');
  }
  if(t.id==='meters'){
    const rows = [['Source','Channel / parameter','ThingsBoard key','kW','kWh',
                   'Group','Type','Unit','Protocol address','Register']];
    tduMeters().forEach(m=>{
      rows.push(['TDU live feed', meterLabel(m.id), m.kwKey||m.kwhKey,
                 m.kw!==null?m.kw:'', m.kwh!==null?m.kwh:'', '','','','','']);
    });
    ((NELCAST_MAP.meters||{}).rows||[]).forEach(r=>{
      const l = S.live[r.n];
      rows.push(['EM6400NG direct (planned)', r.n, '', l?fmt(l.value):'', '',
                 r.g, r.t, r.u||'', r.a0, r.reg]);
    });
    return dlCsv(rows,'nelcast_energy_');
  }
  const p = NELCAST_MAP.plcs[t.plc];
  const rows = [['PLC','Address','DB','Offset','Type','Status','ThingsBoard key','Unit','Value','Age','Note']];
  visibleRows().forEach(r=>{
    const l = S.live[r.k];
    rows.push([p.title,r.a,r.db,r.o,r.t,r.s,r.k,r.u||'',l?fmt(l.value):'',l?ago(l.ts):'',r.e||'']);
  });
  dlCsv(rows,'nelcast_'+(p.panel||'plc')+'_');
}
function dlCsv(rows, prefix){
  const csv = rows.map(r=>r.map(c=>'"'+String(c==null?'':c).replace(/"/g,'""')+'"').join(',')).join('\\r\\n');
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([csv],{type:'text/csv'}));
  a.download = prefix+new Date().toISOString().slice(0,10)+'.csv';
  a.click(); URL.revokeObjectURL(a.href);
}

/* ============================================================
   SHELL
   ============================================================ */
function enterApp(){
  document.getElementById('gate').style.display = 'none';
  document.getElementById('app').style.display = 'flex';
  const sub = document.getElementById('brandSub');
  if(sub) sub.textContent = 'Captured plant data \\u00b7 read-only \\u00b7 MetalCloud';
}
/* This page is published to the open web. If the snapshot will not load it
   says so plainly - it has no sign-in to fall back to, and nothing to ask. */
function showUnavailable(){
  const t = document.getElementById('gateTtl'), m = document.getElementById('gateMsg');
  if(t) t.textContent = 'Status data unavailable';
  if(m) m.textContent = 'This page could not load its data snapshot. It returns on its own '+
                        'once the next snapshot is published \\u2014 nothing needs doing here.';
}

/* ============================================================
   BOOT - one request, then nothing
   ============================================================ */
(async function(){
  renderTabs();
  if(await loadSnapshot()){ enterApp(); return; }
  showUnavailable();
})();
</script>
</body>
</html>
"""

BODY = BODY.replace("__MAP__", MAP)
out = head.rstrip() + chr(10) + CSS.lstrip(chr(10)) + BODY
io.open(P, "w", encoding="utf-8", newline="").write(out)

print("rebuilt %s" % P)
print("  before : %d bytes" % len(src))
print("  after  : %d bytes" % len(out))
print("  map    : %d bytes carried through unchanged" % len(MAP))
for gone in ("FOUNDRY_MAP", "iot.iotnp.com", "tbLogin", "setInterval", "gPass"):
    print("  %-14s present after rebuild: %s" % (gone, gone in out))
