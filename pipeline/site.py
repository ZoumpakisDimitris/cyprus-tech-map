"""Generate site/index.html from data/generated/ (run build.py first). Single static file, data embedded."""
import csv, json, os, sys

sys.path.insert(0, os.path.dirname(__file__))
from charts import TL_CSS, TL_HTML, TL_JS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GEN = os.path.join(ROOT, "data", "generated")
M = json.load(open(os.path.join(GEN, "metrics.json"), encoding="utf-8"))
rows = list(csv.DictReader(open(os.path.join(GEN, "companies.csv"), encoding="utf-8")))
SECT = {"software": "Software / SaaS", "fintech": "Fintech / crypto", "it-services": "IT services", "gaming": "Gaming", "igaming": "iGaming",
        "adtech": "Adtech / marketing", "ai": "AI / ML", "cybersecurity": "Cybersecurity", "telecom": "Telecom", "hardware": "Hardware", "other": "Other"}
data = [[r["name"], r["city"], r["district"], SECT.get(r["sector"], r["sector"]), r["relevance"], r["website"], r["status_class"],
         r.get("registry_status", ""), r.get("registry_no", ""), r.get("registry_link", ""), r.get("incorporated", "")[:4], r.get("closed_year", ""),
         r["confidence"], 1 if r["review"] == "needs_review" else 0, r["id"], r["scale"]] for r in rows]
T = M["timeline"]; H = M["headline"]
through = M["registry_data_through"]
from datetime import date
th = date.fromisoformat(through).strftime("%-d %b %Y")
fmt = lambda n: f"{n:,}"
REPO = os.environ.get("REPO_URL", "https://github.com/OWNER/cyprus-tech-map")

tiles = [(fmt(H["employers_live"]["value"]), "tech employers on the map, not closed", f'Plus {fmt(H["microentities_live"]["value"])} one-person companies and {fmt(H["companies_live"]["value"]-H["employers_live"]["value"]-H["microentities_live"]["value"])} not yet classified.'),
         (fmt(H["companies_confirmed_active"]["value"]), "confirmed active in the registry", H["companies_confirmed_active"]["definition"]),
         (fmt(H["registry_tech_named_active"]["value"]), "active registry entities with a tech name", H["registry_tech_named_active"]["definition"]),
         (f'~{fmt(H["registry_tech_named_operating_estimate"]["value"])}', f'of those estimated to be operating tech employers (95% range {fmt(H["registry_tech_named_operating_estimate"]["range_95"][0])}–{fmt(H["registry_tech_named_operating_estimate"]["range_95"][1])}, random sample of {H["registry_tech_named_operating_estimate"]["sample_size"]})', "Reviewed in a fixed random order; the share found to be real tech businesses, scaled up. Method in docs/METHOD.md."),
         (f'{H["registry_review_coverage"]["value"]*100:.1f}%', "of those reviewed so far", H["registry_review_coverage"]["definition"])]
tile_html = "".join(f'<div class="tile" title="{d}"><b>{v}</b><span>{l}</span><small>{d}</small></div>' for v, l, d in tiles)

html = '''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Cyprus Tech Map</title>
<meta name="description" content="Open dataset of technology companies in Cyprus, linked to the official company registry.">
<style>
:root{--bg:#f6f7f8;--panel:#fff;--fg:#1b2430;--muted:#5d6b7a;--line:#dde2e8;--accent:#0b5cad;--hi:#1e7a46;--med:#9a6a00;--lo:#8a8f98;--warn:#b4472c;
--sans:system-ui,-apple-system,"Segoe UI",sans-serif;--mono:ui-monospace,"SF Mono",Consolas,monospace}
@media (prefers-color-scheme:dark){:root{--bg:#12171d;--panel:#1a212a;--fg:#e4e9ef;--muted:#93a0ae;--line:#2c3541;--accent:#6aaeff;--hi:#5cc489;--med:#e0ad3c;--lo:#8f98a3;--warn:#ef8a6c;color-scheme:dark}}
body{background:var(--bg);color:var(--fg);font-family:var(--sans);font-size:14px;margin:0;padding:24px 16px}
main{max-width:1200px;margin:0 auto;display:flex;flex-direction:column;gap:18px}
h1{font-size:26px;margin:0}
.sub{color:var(--muted);margin:6px 0 0;max-width:80ch;line-height:1.5}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px}
.tile{background:var(--panel);border:1px solid var(--line);border-radius:6px;padding:14px 16px;display:flex;flex-direction:column;gap:4px}
.tile b{font-size:28px;font-weight:600;font-variant-numeric:tabular-nums}
.tile span{font-size:13px}
.tile small{color:var(--muted);font-size:12px;line-height:1.4}
.bar{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.bar input[type=search],.bar select{font:inherit;color:var(--fg);background:var(--panel);border:1px solid var(--line);border-radius:4px;padding:8px 10px;min-width:0}
.bar input[type=search]{flex:1 1 220px}
.bar label{display:flex;gap:6px;align-items:center;color:var(--muted);font-size:13px}
:focus-visible{outline:2px solid var(--accent);outline-offset:1px}
.count{font-family:var(--mono);color:var(--muted);font-size:12px}
.wrap{overflow-x:auto;background:var(--panel);border:1px solid var(--line);border-radius:6px}
table{border-collapse:collapse;width:100%;min-width:900px}
th,td{text-align:left;padding:9px 12px;border-bottom:1px solid var(--line);vertical-align:top}
th{font-size:11px;letter-spacing:.06em;text-transform:uppercase;color:var(--muted)}
tr:last-child td{border-bottom:0}
td small{display:block;color:var(--muted);font-size:12px;margin-top:2px}
a{color:var(--accent)}
.pill{font-family:var(--mono);font-size:11px;padding:2px 8px;border-radius:99px;border:1px solid currentColor;white-space:nowrap}
.high{color:var(--hi)}.medium{color:var(--med)}.low{color:var(--lo)}
.s-active{color:var(--hi)}.s-at_risk,.s-winding_up{color:var(--med)}.s-closed{color:var(--warn)}.s-unmatched{color:var(--lo)}
.flag{color:var(--warn);font-size:12px;display:block;margin-top:2px}
.more{align-self:flex-start;font:inherit;color:var(--accent);background:none;border:1px solid var(--line);border-radius:4px;padding:8px 14px;cursor:pointer}
.note{color:var(--muted);font-size:12px;line-height:1.6;max-width:95ch}
__TLCSS__
</style></head><body>
<main>
<header><h1>Cyprus Tech Map</h1>
<p class="sub">An open dataset of technology companies in Cyprus, linked to the Registrar of Companies. All-time: companies whose registered entity closed stay listed, marked closed. Registry data to __THROUGH__. <a href="__REPO__">Data, method and how to contribute</a>.</p></header>
<div class="tiles">__TILES__</div>
__TLHTML__
<div class="bar">
<input id="q" type="search" placeholder="Search name, website, city, legal name" aria-label="Search">
<select id="sec" aria-label="Sector"></select>
<select id="dis" aria-label="District"></select>
<select id="st" aria-label="Registry status"><option value="">Any registry status</option><option value="active">Active</option><option value="at_risk">At risk of strike-off</option><option value="winding_up">Winding up</option><option value="closed">Closed</option><option value="unmatched">Not matched to the registry</option></select>
<label><input id="adj" type="checkbox" checked> Marketing/adtech</label>
<label><input id="mic" type="checkbox"> One-person companies</label>
<label><input id="rev" type="checkbox"> Rows awaiting review</label>
</div>
<div class="count" id="count"></div>
<div class="wrap"><table><thead><tr><th>Company</th><th>City</th><th>Sector</th><th>Website</th><th>Registry</th><th>Confidence</th></tr></thead><tbody id="rows"></tbody></table></div>
<button class="more" id="more" type="button">Show more</button>
<p class="note">Registry links: "exact" means the brand name matches the registered legal name; "close" and "related" links are unconfirmed or group entities. A brand trading under a different legal name shows as not matched until someone links it. Sector is this project's classification. Evidence for every row is in <code>data/curated/evidence.csv</code>. Contains data from the Cyprus Registrar of Companies (data.gov.cy, CC BY 4.0). Dataset licence: CC BY 4.0.</p>
</main>
<script>
const D=__DATA__;
const $=id=>document.getElementById(id);
const opts=(el,label,vals)=>{el.innerHTML=`<option value="">${label}</option>`+vals.map(v=>`<option>${v}</option>`).join("")};
opts($("sec"),"All sectors",[...new Set(D.map(r=>r[3]))].sort());
opts($("dis"),"All districts",["Limassol","Nicosia","Larnaca","Paphos","Famagusta","Unknown"]);
const esc=s=>String(s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const SL={active:"Active",at_risk:"At risk",winding_up:"Winding up",closed:"Closed",unmatched:"Not matched"};
let limit=200;
function reg(x){const c=x[6];let t=SL[c]||c;if(c==="closed"&&x[11])t+=" "+x[11];else if(c!=="active"&&c!=="unmatched"&&x[7])t=x[7];
 const sub=x[8]?`No. ${esc(x[8])}${x[9]&&x[9]!=="exact"?" · "+esc(x[9]):""}${x[10]?" · since "+esc(x[10]):""}`:"";
 return `<span class="s-${c}">${esc(t)}</span>${sub?`<small>${sub}</small>`:""}`}
function render(){
 const q=$("q").value.toLowerCase(),s=$("sec").value,di=$("dis").value,st=$("st").value,adj=$("adj").checked,rv=$("rev").checked,mic=$("mic").checked;
 const r=D.filter(x=>(rv||!x[13])&&(mic||x[15]!=="microentity")&&(adj||x[4]!=="adjacent")&&(!s||x[3]===s)&&(!di||(di==="Unknown"?!x[2]:x[2]===di))&&(!st||x[6]===st)&&(!q||(x[0]+" "+x[5]+" "+x[1]).toLowerCase().includes(q)));
 $("count").textContent=r.length+" companies match"+(r.length>limit?` · showing ${limit}`:"");
 $("rows").innerHTML=r.slice(0,limit).map(x=>`<tr><td><b>${esc(x[0])}</b>${x[13]?'<span class="flag">Awaiting review</span>':""}${x[15]==="microentity"?'<small>One-person company</small>':x[15]==="unknown"?'<small>Size not yet classified</small>':""}</td><td>${esc(x[1]||"-")}</td><td>${esc(x[3])}</td><td>${x[5]?`<a href="https://${esc(x[5])}" target="_blank" rel="noopener nofollow">${esc(x[5])}</a>`:"-"}</td><td>${reg(x)}</td><td><span class="pill ${x[12]}">${x[12]}</span></td></tr>`).join("")||'<tr><td colspan="6">No companies match these filters.</td></tr>';
 $("more").hidden=r.length<=limit;
}
["q","sec","dis","st","adj","rev","mic"].forEach(i=>$(i).addEventListener("input",()=>{limit=200;render()}));
$("more").addEventListener("click",()=>{limit+=300;render()});
render();
__TLJS__
</script></body></html>
'''
tl_html = (TL_HTML.replace("__NTECH__", fmt(T["total"])).replace("__LASTYEAR__", str(T["years"][-1])).replace("__THROUGH__", th))
tl_js = (TL_JS.replace("__TL__", json.dumps(T)).replace("__LASTYEAR__", str(T["years"][-1])).replace("__THROUGH__", th))
out = (html.replace("__TLCSS__", TL_CSS).replace("__TLHTML__", tl_html).replace("__TLJS__", tl_js).replace("__TILES__", tile_html)
       .replace("__THROUGH__", th).replace("__REPO__", REPO).replace("__DATA__", json.dumps(data, ensure_ascii=False)))
os.makedirs(os.path.join(ROOT, "site"), exist_ok=True)
open(os.path.join(ROOT, "site", "index.html"), "w", encoding="utf-8").write(out)
print(f"site/index.html: {len(data)} rows, {len(out)//1024} KB")
