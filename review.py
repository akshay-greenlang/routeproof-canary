"""Build the offline findings viewer from the supplied synthetic analysis."""
from html import escape
from json import loads
from pathlib import Path
from canary import digest

base=Path(__file__).resolve().parent
data=loads((base/'results/evidence.json').read_text(encoding='utf-8'))
if digest(data)!='dbb5f39c965f9e046d75f19bdac9b02142794ca5c2b2e61e8bc11533d47b310a':
    raise SystemExit('This viewer is specific to the four bundled examples. Rebuild them first with canary.py.')
report=data['balanced']
matrix=report['matrix']
states=report['matrix_order']
def records(items):
    return '<br>'.join(f'{escape(net)} · maximum /{int(m)} · AS{int(asn)}' for net,m,asn in items) or 'No covering record in this view.'
def show_route(row,expanded):
    prefix,origin=escape(row["prefix"]),int(row["origin"])
    before,after=escape(row["before"]),escape(row["after"])
    same=before==after
    return f"""<details class="{'same' if same else 'change'}" {'open' if expanded else ''}>
<summary><span>{prefix} <small>AS{origin}</small></span><b>{before} → {after}</b></summary>
<div class="pair"><div><small>Baseline coverage</small>{records(row['covering_before'])}</div>
<div><small>Candidate coverage</small>{records(row['covering_after'])}</div></div></details>"""
items=sorted(report['rows'],key=lambda r:r['before']==r['after'])
routes=''.join(show_route(r,i==0) for i,r in enumerate(items))
grid='<thead><tr><th scope="col">From ↓ &nbsp; To →</th>'+''.join('<th scope="col">'+s+'</th>' for s in states)+'<th>Total</th></tr></thead><tbody>'
for i,row in enumerate(matrix):
    grid+='<tr><th scope="row">'+states[i]+'</th>'+''.join('<td class="'+('stay' if i==j else 'move')+'">'+str(count)+'</td>' for j,count in enumerate(row))+f'<td>{sum(row)}</td></tr>'
grid+='</tbody><tfoot><tr><th scope="row">Total</th>'+''.join(f'<td>{sum(col)}</td>' for col in zip(*matrix))+f'<td>{len(items)}</td></tr></tfoot>'
others=''
for k,title,note in [('equivalent','Reorder and duplicate','The normalised records are identical.'),('off_snapshot','Add an unrelated record','The new record covers none of the supplied routes.'),('unmatched_context','Remove comparable context','An explicit flag withholds classification. The model cannot yet infer comparability from real exports.')]:
    others+=f'<section><h3>{title}</h3><b>{escape(data[k]["decision"])}</b><p>{note}</p></section>'
raw="""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'">
<title>RouteProof Canary | Synthetic review</title><style>
*{box-sizing:border-box}body{margin:0;font:16px/1.48 system-ui, sans-serif;color:#122e42;background:#f4f7f8}header{background:#102e42;color:#fff;border-top:5px solid #56c5aa}main,.intro{width:min(94%,960px);margin:auto}.intro{padding:26px 0 30px}.intro div{font-size:13px;font-weight:650;color:#8ce0ca;letter-spacing:.105em}h1{font-size:clamp(26px,4vw,39px);line-height:1.12;letter-spacing:-.035em;margin:14px 0}.intro p{max-width:745px;color:#daeaf1;margin:0}h2{font-size:22px;letter-spacing:-.02em;margin:28px 0 8px}p{margin:6px 0 12px}table{background:white;width:100%;border-spacing:4px;font-variant-numeric:tabular-nums}td,th{text-align:center;padding:7px 3px}th:first-child{text-align:left;padding-left:14px}th{font-size:14px}td{font-weight:650}td.stay{color:#00655c;background:#def3ee}td.move{color:#953e10;background:#ffebdf}tfoot td{color:#3c5364}.legend{font-size:14px;display:flex;flex-wrap:wrap;gap:4px 22px;margin:8px 0 12px}.legend span{color:#00655c}.legend b{color:#953e10}input{accent-color:#116e68;width:18px;height:18px;vertical-align:middle;margin:0 5px 0 0}input:checked~article .same{display:none}label{font-size:15px;cursor:pointer}article{margin-top:12px}details{background:white;border-bottom:1px solid #dfebee;border-left:4px solid #00685f;margin-bottom:5px}details.change{border-left-color:#ba531a}summary{cursor:pointer;display:grid;grid-template-columns:16px 1fr auto;align-items:center;gap:8px;padding:13px;font-variant-numeric:tabular-nums;list-style:none}summary::-webkit-details-marker{display:none}summary:before{content:'+';font-weight:bold}details[open] summary:before{content:'−'}summary small{padding-left:12px;color:#476174}summary b{font-size:15px}.pair,.other{display:grid;grid-template-columns:1fr 1fr;gap:10px}.pair{font-size:14px;padding:0 16px 15px 38px}.pair small{display:block;text-transform:uppercase;letter-spacing:.08em;font-size:11px;color:#546978;margin-bottom:4px}.other{grid-template-columns:repeat(3,1fr)}section{background:white;padding:15px 16px;font-size:15px}h3{font-size:16px;margin:0 0 8px}section b,a{color:#00675f}footer{margin:26px auto 40px;border-top:1px solid #ccd7da;padding:17px 0;color:#41586b;font-size:14px}a{margin-right:17px;display:inline-block}code{display:block;overflow-wrap:anywhere}
@media(max-width:680px){.pair,.other{grid-template-columns:1fr}summary{grid-template-columns:15px 1fr}summary b{grid-column:2}summary small{display:block;padding:0}th:first-child{padding-left:1px}th{font-size:11px}td,th{padding:6px 0}table{border-spacing:2px}.intro div{font-size:11px}p{font-size:15px}}
</style></head>
<body><header><div class="intro"><div>ROUTEPROOF CANARY &nbsp; / &nbsp; SYNTHETIC REVIEW &nbsp; / &nbsp; 0.1</div>
<h1>Identical totals. Six routes changed.</h1>
<p>Both views classify four routes as Valid, four as Invalid and four as NotFound. Follow the same twelve route and origin pairs across both views to see what those totals conceal.</p>
</div></header><main>
<h2>Where the classifications moved</h2>
<div class="legend"><span>Diagonal cells · 6 unchanged</span><b>Other cells · 6 require review</b></div>
<table aria-label="Baseline states in rows and candidate states in columns">__GRID__</table>
<h2>Inspect the evidence</h2>
<p>Open a row to see which records cover it. For AS64497, the candidate record allows a different origin. The example does not establish why the underlying record changed.</p>
<input type="checkbox" checked id="only"><label for="only">Show only changed pairs</label>
<article>__ROUTES__</article>
<h2>Three additional checks</h2><div class="other">__OTHERS__</div>
<footer><strong>Offline, synthetic exercise.</strong> These cases use documentation ranges. No validator or router was contacted. The output does not approve or block a deployment.
<p><a href="results/transitions.csv">Twelve transitions (CSV)</a><a href="results/evidence.json">All evidence (JSON)</a><a href="results/scenarios.json">Synthetic inputs (JSON)</a></p>
Full demonstration digest<code>__DIGEST__</code></footer></main></body></html>
"""
(base/'Review.html').write_text(raw.replace('__GRID__',grid).replace('__ROUTES__',routes).replace('__OTHERS__',others).replace('__DIGEST__',digest(data)),encoding='utf-8')
