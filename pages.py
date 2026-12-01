"""MailRouter pages: sign-in, dashboard, and the consent screen shown when an AI app connects.
All email text is inserted with textContent (XSS-safe)."""
import html, json

_P = {"search": '<circle cx="7" cy="7" r="4.5"/><path d="M10.5 10.5 14 14"/>',
      "mail": '<path d="M2 9h3l1 2h4l1-2h3"/><path d="m2 9 1.6-5.2A1 1 0 0 1 4.5 3h7a1 1 0 0 1 .9.8L14 9v3a1 1 0 0 1-1 1H3a1 1 0 0 1-1-1z"/>',
      "out": '<path d="M6 13H3.5A1.5 1.5 0 0 1 2 11.5v-7A1.5 1.5 0 0 1 3.5 3H6"/><path d="m10.5 11 3.5-3-3.5-3M14 8H6"/>',
      "x": '<path d="m4 4 8 8M12 4l-8 8"/>'}
def icon(n): return f'<svg class="i" viewBox="0 0 16 16" aria-hidden="true">{_P[n]}</svg>'

CSS = r"""@import url('https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,400..600&display=swap');
*{box-sizing:border-box}
:root{--bg:#f4f4f5;--surface:#fff;--raised:#ededef;--ink:#17181a;--ink2:#5b5e66;--ink3:#6b6e76;--line:rgba(23,24,26,.1);--accent:#b4311f;--btn:#17181a;--on-btn:#fff;color-scheme:light dark}
@media(prefers-color-scheme:dark){:root{--bg:#121315;--surface:#1a1b1e;--raised:#232428;--ink:#ececee;--ink2:#a2a5ad;--ink3:#8a8d95;--line:rgba(236,236,238,.1);--accent:#e4705f;--btn:#ececee;--on-btn:#17181a}}
body{margin:0;background:var(--bg);color:var(--ink);font:400 14px/20px Archivo,system-ui,"Segoe UI",sans-serif}
button,input,select{font:inherit;color:inherit}
svg.i{width:16px;height:16px;fill:none;stroke:currentColor;stroke-width:1.5;stroke-linecap:round;stroke-linejoin:round;flex:none}
.brand{display:flex;align-items:center;gap:8px;font-size:16px;font-weight:500}.mark{width:20px;height:20px}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;height:36px;padding:0 16px;border:1px solid transparent;border-radius:8px;background:var(--btn);color:var(--on-btn);font-weight:500;cursor:pointer;transition:opacity .12s}
.btn:hover{opacity:.88}.btn:disabled{opacity:.5;cursor:wait}.btn.ghost{background:none;color:var(--ink2);border-color:var(--line)}.btn.ghost:hover{background:var(--raised);color:var(--ink);opacity:1}
input[type=text],input[type=password],input[type=search],select{height:36px;padding:0 12px;border:1px solid var(--line);border-radius:8px;background:var(--surface);transition:border-color .12s}
input:focus,select:focus{border-color:var(--ink3)}:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.auth{min-height:100vh;display:grid;place-items:center;padding:24px}
.card{width:100%;max-width:400px;background:var(--surface);border:1px solid var(--line);border-radius:16px;padding:32px}
.card h1{margin:32px 0 4px;font-size:24px;line-height:32px;font-weight:500}.card p{margin:0;color:var(--ink2)}.card ul{margin:16px 0 8px;padding-left:20px;color:var(--ink2)}.card li{margin:4px 0}
.card label{display:block;margin:20px 0 8px;font-weight:500}.card input{width:100%}
.err{display:none;margin-top:16px!important;color:var(--accent)!important}.err.on{display:block}
.actions{display:flex;gap:8px;margin-top:24px}.actions .btn{flex:1}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}"""

MARK = '<svg class="mark" viewBox="0 0 32 32" aria-hidden="true"><circle cx="16" cy="16" r="13" fill="none" stroke="currentColor" stroke-width="2.4"/><path d="M7 13c3-2 5 2 9 0s6-2 9 0M7 18c3-2 5 2 9 0s6-2 9 0" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>'
HEAD = '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>%s</title><style>'
BRAND = '<div class="brand">' + MARK + '<span>MailRouter</span></div>'

LOGIN = (HEAD % "Sign in - MailRouter") + CSS + r"""</style>
<main class="auth"><form class="card" id="f">""" + BRAND + r"""<h1>Sign in</h1><p>See the mail routed to your department</p>
<label for="u">Username</label><input type="text" id="u" autocomplete="username" required autofocus>
<label for="p">Password</label><input type="password" id="p" autocomplete="current-password" required>
<p class="err" id="err" role="alert"></p>
<div class="actions"><button class="btn" id="go">Sign in</button></div></form></main>
<script>
const f=document.getElementById('f'),err=document.getElementById('err'),b=document.getElementById('go'),u=document.getElementById('u'),p=document.getElementById('p');
f.onsubmit=async e=>{e.preventDefault();err.classList.remove('on');b.disabled=true;b.textContent='Signing in';
 try{const r=await fetch('/api/login',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({username:u.value,password:p.value})});
  if(r.ok){location.href='/app';return}
  const j=await r.json().catch(()=>({}));err.textContent=j.detail||'Sign-in failed. Check your username and password.';err.classList.add('on');p.select()}
 catch(x){err.textContent='Could not reach the server. Check your connection and try again.';err.classList.add('on')}
 b.disabled=false;b.textContent='Sign in'};
</script></html>"""

_CONSENT = (HEAD % "Connect to MailRouter") + CSS + r"""</style>
<main class="auth"><form class="card" id="f">""" + BRAND + r"""<h1>Connect {{client}}</h1><p>{{client}} is asking to use your MailRouter account. It will be able to:</p>
<ul><li>See your departments and search routed mail</li><li>Move emails between departments</li></ul>
<p>Email text is shared with {{client}} when it uses these. It cannot delete or send mail.</p>
<label for="u">Username</label><input type="text" id="u" autocomplete="username" required autofocus>
<label for="p">Password</label><input type="password" id="p" autocomplete="current-password" required>
<p class="err" id="err" role="alert"></p>
<div class="actions"><button class="btn" id="ok">Allow access</button><button class="btn ghost" type="button" id="no">Cancel</button></div></form></main>
<script>
const q=new URLSearchParams(location.search).get('req'),err=document.getElementById('err'),u=document.getElementById('u'),p=document.getElementById('p');
async function send(deny){err.classList.remove('on');
 try{const r=await fetch('/oauth/approve',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({req:q,deny,username:u.value,password:p.value})});
  const j=await r.json().catch(()=>({}));if(r.ok&&j.redirect){location.href=j.redirect;return}
  err.textContent=j.detail||'Could not complete sign-in.';err.classList.add('on')}
 catch(x){err.textContent='Could not reach the server. Try again.';err.classList.add('on')}}
document.getElementById('f').onsubmit=e=>{e.preventDefault();send(false)};document.getElementById('no').onclick=()=>send(true);
</script></html>"""

def consent_page(client: str) -> str: return _CONSENT.replace("{{client}}", html.escape(client))
def message_page(title: str, body: str) -> str:
    return (HEAD % html.escape(title)) + CSS + '</style><main class="auth"><div class="card">' + BRAND + "<h1>" + html.escape(title) + "</h1><p>" + html.escape(body) + "</p></div></main></html>"

APP = (HEAD % "MailRouter") + CSS + r"""
.shell{display:grid;grid-template-columns:248px 1fr;min-height:100vh}
aside{position:sticky;top:0;height:100vh;display:flex;flex-direction:column;gap:24px;padding:20px 12px 16px;background:var(--surface);border-right:1px solid var(--line)}aside .brand{padding:0 8px}
nav{flex:1;overflow:auto;display:flex;flex-direction:column;gap:2px}
nav button{display:grid;grid-template-columns:16px 1fr auto;gap:8px;align-items:center;height:32px;padding:0 8px;border:0;border-radius:8px;background:none;color:var(--ink2);text-align:left;cursor:pointer;transition:background-color .12s,color .12s}
nav button:hover{background:var(--raised);color:var(--ink)}nav button.on{background:var(--raised);color:var(--ink);box-shadow:inset 0 0 0 1px var(--line)}
nav .n{font-size:12px;color:var(--ink3);font-variant-numeric:tabular-nums}.sec{margin-top:16px;padding:0 8px 8px;font-size:12px;color:var(--ink3)}
.dot{width:8px;height:8px;border-radius:50%;background:hsl(var(--h) 38% 52%);justify-self:center}
.foot{display:flex;flex-direction:column;gap:12px;padding:0 4px;font-size:12px;color:var(--ink3)}.foot .btn{justify-content:flex-start}
main{padding:32px;max-width:1440px;width:100%}
.top{display:flex;justify-content:space-between;align-items:flex-end;gap:16px;flex-wrap:wrap;margin-bottom:24px}
h1{margin:0;font-size:32px;line-height:36px;font-weight:600;font-stretch:75%}.sub{margin:4px 0 0;color:var(--ink2);font-variant-numeric:tabular-nums}
.search{position:relative;width:320px;max-width:100%}.search input{width:100%;padding:0 40px 0 36px}.search .i{position:absolute;left:12px;top:10px;color:var(--ink3)}
kbd{position:absolute;right:8px;top:6px;height:24px;min-width:24px;padding:0 6px;display:grid;place-items:center;border:1px solid var(--line);border-bottom-width:2px;border-radius:6px;font:12px ui-monospace,Consolas,monospace;color:var(--ink3)}
.panel{background:var(--surface);border:1px solid var(--line);border-radius:12px}
.stats{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin-bottom:16px}.stat{padding:20px}.stat p{margin:0;color:var(--ink2)}
.stat b{display:block;margin:4px 0;font-size:32px;line-height:40px;font-weight:500;font-variant-numeric:tabular-nums}.stat span{font-size:12px;color:var(--ink3)}
.viz{display:grid;grid-template-columns:2fr 1fr;gap:16px;margin-bottom:24px}.viz h2{margin:0 0 16px;font-size:14px;font-weight:500}.chart,.rank{padding:20px}
.chart svg{display:block;width:100%;height:auto}.gl{stroke:var(--line)}.ax{fill:var(--ink3);font:11px ui-monospace,Consolas,monospace}.col{fill:var(--ink3);fill-opacity:.35}.col.now{fill:var(--accent);fill-opacity:1}
.rank ul{margin:0;padding:0;list-style:none}.rank li{display:grid;grid-template-columns:1fr auto;gap:4px 8px;margin-bottom:12px}.rank li:last-child{margin:0}.rank .c{color:var(--ink3);font-variant-numeric:tabular-nums}
.rank .bar{grid-column:1/-1;height:4px;border-radius:2px;background:var(--raised)}.rank .bar i{display:block;height:100%;border-radius:2px;background:var(--ink3)}
.list{overflow:hidden}.head{display:flex;align-items:center;justify-content:space-between;gap:16px;min-height:52px;padding:8px 16px;border-bottom:1px solid var(--line)}
.seg{display:flex;gap:2px;padding:2px;background:var(--raised);border-radius:8px;flex-wrap:wrap}.seg button{height:28px;padding:0 12px;border:0;border-radius:6px;background:none;color:var(--ink2);cursor:pointer}
.seg button[aria-pressed=true]{background:var(--surface);color:var(--ink);box-shadow:0 0 0 1px var(--line)}
.bulk{display:flex;align-items:center;gap:8px}.bulk select{height:32px}
.day{padding:8px 16px 4px;font-size:12px;color:var(--ink3);background:var(--bg);border-bottom:1px solid var(--line)}
.row{display:grid;grid-template-columns:44px 1fr;border-bottom:1px solid var(--line);position:relative;transition:background-color .12s}.row:last-child{border-bottom:0}
.row:hover,.row.sel{background:var(--raised)}.row input{align-self:center;justify-self:center;width:16px;height:16px;accent-color:var(--accent)}
.line{display:grid;grid-template-columns:56px 176px 1fr auto;gap:12px;align-items:center;min-height:44px;padding:0 16px 0 0;border:0;background:none;text-align:left;cursor:pointer}
.line:focus-visible{outline-offset:-2px}.t{font:12px ui-monospace,Consolas,monospace;color:var(--ink3)}.who{font-weight:500}.who,.what{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.what span{color:var(--ink3)}.where{display:flex;align-items:center;gap:8px;width:136px;color:var(--ink2);font-size:13px}.where span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.more{display:none;grid-column:2;padding:0 16px 16px 68px}.row.open .more{display:block}.more p{max-width:70ch;margin:0 0 12px;color:var(--ink2)}
dl{display:grid;grid-template-columns:96px 1fr;gap:4px 12px;margin:0 0 16px;font-size:13px}dt{color:var(--ink3)}dd{margin:0;word-break:break-word}
.mv{display:flex;align-items:center;gap:12px}.mv label{color:var(--ink3);font-size:13px}.mv select{height:32px}
.stamp{position:absolute;right:16px;top:8px;padding:2px 12px;border:1.5px solid var(--accent);border-radius:4px;background:var(--surface);color:var(--accent);font-weight:600;transform:rotate(-4deg);pointer-events:none;animation:stamp 1.6s cubic-bezier(.2,.7,.2,1) forwards}
@keyframes stamp{0%{opacity:0;transform:scale(1.15) rotate(-4deg)}12%{opacity:1;transform:scale(1) rotate(-4deg)}82%{opacity:1}100%{opacity:0}}
.empty{padding:48px 24px;color:var(--ink2)}.empty .btn{margin-top:16px}.more-btn{margin:16px}
.toast{position:fixed;bottom:24px;left:50%;transform:translateX(-50%);padding:12px 16px;border-radius:8px;background:var(--btn);color:var(--on-btn);opacity:0;transition:opacity .2s;pointer-events:none}.toast.on{opacity:1}
@media(max-width:900px){.shell{grid-template-columns:1fr}aside{position:static;height:auto;flex-direction:row;align-items:center;gap:12px;overflow-x:auto;border-right:0;border-bottom:1px solid var(--line)}aside .brand{flex:none}nav{flex-direction:row;overflow:visible}nav button{white-space:nowrap}.sec,.foot span{display:none}main{padding:20px 16px}.stats,.viz{grid-template-columns:1fr}.line{grid-template-columns:48px 1fr}.line .what{grid-column:1/-1}.where{display:none}.more{padding-left:16px}h1{font-size:28px}}
</style>
<div class="shell"><aside>""" + BRAND + r"""<nav id="nav" aria-label="Departments"></nav><div class="foot"><span id="upd"></span><button class="btn ghost" id="out">""" + icon("out") + r"""Sign out</button></div></aside>
<main><div class="top"><div><h1 id="title">All mail</h1><p class="sub" id="count"></p></div><div class="search">""" + icon("search") + r"""<input id="q" type="search" placeholder="Search" aria-label="Search mail"><kbd>/</kbd></div></div>
<div id="over"></div><section class="panel list" id="panel" aria-busy="true"></section></main></div><div class="toast" id="toast" role="status"></div>
<script>
const ICON=""" + json.dumps(_P) + r""",$=s=>document.querySelector(s),NS='http://www.w3.org/2000/svg';
const S={dept:null,q:'',src:null,limit:100,depts:[],counts:{},total:0,manual:0,act:null,sel:new Set()};
const el=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e};
const ic=n=>{const s=document.createElementNS(NS,'svg');s.setAttribute('viewBox','0 0 16 16');s.setAttribute('class','i');s.setAttribute('aria-hidden','true');s.innerHTML=ICON[n];return s};
const hue=s=>{let h=0;for(const c of s)h=(h*31+c.charCodeAt(0))%360;return h},fmt=n=>Number(n).toLocaleString();
const dot=d=>{const e=el('i','dot');e.style.setProperty('--h',hue(d));return e};
const HOW={folder:'Filed in Outlook',auto:'Routed by rules',manual:'Routed by hand'},SRC=[[null,'All'],['folder','Filed'],['auto','By rules'],['manual','By hand']];
async function api(p,o){const r=await fetch(p,o);if(r.status===401){location.href='/login';throw new Error('signed out')}if(!r.ok)throw new Error('request failed');return r.json()}
function toast(m){const t=$('#toast');t.textContent=m;t.classList.add('on');clearTimeout(toast.t);toast.t=setTimeout(()=>t.classList.remove('on'),2600)}
function day(d){const x=new Date(d),t=new Date(),y=new Date(t-864e5),k=z=>z.toDateString();if(isNaN(x))return'Earlier';return k(x)===k(t)?'Today':k(x)===k(y)?'Yesterday':x.toLocaleDateString(undefined,{day:'numeric',month:'long',year:x.getFullYear()===t.getFullYear()?undefined:'numeric'})}
const clock=d=>{const x=new Date(d);return isNaN(x)?'':x.toLocaleTimeString([],{hour:'2-digit',minute:'2-digit'})};
function nav(){const a=$('#nav');a.replaceChildren();
 const add=(label,n,d,lead)=>{const b=el('button',S.dept===d?'on':'');b.setAttribute('aria-current',String(S.dept===d));b.append(lead,el('span','',label),el('span','n',fmt(n)));b.onclick=()=>{S.dept=d;S.limit=100;S.sel.clear();reload()};a.append(b)};
 add('All mail',S.total,null,ic('mail'));a.append(el('div','sec','Departments'));S.depts.forEach(d=>add(d,S.counts[d]||0,d,dot(d)))}
async function stats(){const [s,a]=await Promise.all([api('/api/stats'),api('/api/activity')]);Object.assign(S,{counts:s.counts,total:s.total,manual:s.manual||0,depts:s.departments,act:a});$('#upd').textContent='Updated '+clock(new Date());nav()}
function svg(t,a,x){const e=document.createElementNS(NS,t);for(const k in a)e.setAttribute(k,a[k]);if(x!=null)e.textContent=x;return e}
function chart(days){const W=640,H=180,L=28,B=22,T=8,max=Math.max(4,...days.map(d=>d.count)),bw=(W-L)/days.length,s=svg('svg',{viewBox:`0 0 ${W} ${H}`,role:'img','aria-label':'Mail received per day, last 14 days'});
 [0,.5,1].forEach(f=>{const y=T+(H-T-B)*(1-f);s.append(svg('line',{x1:L,x2:W,y1:y,y2:y,class:'gl'}),svg('text',{x:0,y:y+4,class:'ax'},Math.round(max*f)))});
 days.forEach((d,i)=>{const h=(H-T-B)*d.count/max,x=L+i*bw+4,r=svg('rect',{x,y:H-B-h,width:bw-8,height:d.count?Math.max(h,2):0,rx:2,class:'col'+(i===days.length-1?' now':'')});r.append(svg('title',{},d.date+': '+d.count+' emails'));s.append(r,svg('text',{x:x+(bw-8)/2,y:H-6,'text-anchor':'middle',class:'ax'},d.date.slice(8)))});return s}
function overview(){const o=$('#over');o.replaceChildren();if(S.dept||S.q||S.src||!S.act)return;const dy=S.act.days,td=dy[dy.length-1].count,yd=dy[dy.length-2].count,diff=td-yd,inb=S.counts.Inbox||0;
 const st=el('div','stats');[['Received today',fmt(td),(diff>=0?'+':'')+diff+' vs yesterday'],['Needs routing',fmt(inb),(S.total?Math.round(100*inb/S.total):0)+'% of all mail is still in Inbox'],['Routed by hand',fmt(S.manual),'Corrections made by your team']].forEach(([l,v,c])=>{const p=el('div','panel stat');p.append(el('p','',l),el('b','',v),el('span','',c));st.append(p)});
 const v=el('div','viz'),c=el('div','panel chart'),r=el('div','panel rank'),mx=Math.max(1,...S.act.departments.map(d=>d.count)),ul=el('ul');c.append(el('h2','','Mail received, last 14 days'),chart(dy));r.append(el('h2','','Busiest departments'));
 S.act.departments.forEach(d=>{const li=el('li');li.append(el('span','',d.name),el('span','c',fmt(d.count)));const b=el('div','bar'),i=el('i');i.style.width=Math.round(100*d.count/mx)+'%';b.append(i);li.append(b);ul.append(li)});r.append(ul);v.append(c,r);o.append(st,v)}
async function route(ids,d,rows){try{await Promise.all(ids.map(id=>api('/api/route',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({email_id:id,department:d})})));
 rows.forEach(r=>r.append(el('span','stamp',d)));toast(ids.length>1?ids.length+' emails routed to '+d:'Routed to '+d);S.sel.clear();setTimeout(async()=>{await stats();overview();await page()},ids.length>1?500:1400)}
 catch(x){toast('Could not route. Check your connection and try again.')}}
function deptSelect(cur,ph){const s=el('select');s.setAttribute('aria-label',ph||'Move to');if(ph){const o=el('option','',ph);o.value='';s.append(o)}S.depts.forEach(d=>{const o=el('option','',d);o.value=d;o.selected=d===cur;s.append(o)});return s}
function row(e){const r=el('article','row'),who=e.sender_name||e.sender||'Unknown sender',cb=el('input');cb.type='checkbox';cb.checked=S.sel.has(e.id);cb.setAttribute('aria-label','Select '+(e.subject||'email'));r.classList.toggle('sel',cb.checked);
 cb.onchange=()=>{cb.checked?S.sel.add(e.id):S.sel.delete(e.id);r.classList.toggle('sel',cb.checked);head()};
 const b=el('button','line'),w=el('span','what'),wh=el('span','where');b.setAttribute('aria-expanded','false');w.append(el('b','',e.subject||'(no subject)'),el('span','','  '+(e.preview||'')));
 b.append(el('span','t',clock(e.received)),el('span','who',who),w);if(!S.dept){wh.append(dot(e.department),el('span','',e.department));b.append(wh)}
 const m=el('div','more'),dl=el('dl');m.append(el('p','',e.preview||'No preview available'));
 [['From',e.sender||'Unknown'],['Outlook folder',(e.folder||'').split('/').map(s=>s.replace(/^[\W_]+/,'')).join(' / ')||'Unknown'],['Routing',HOW[e.routed_by]||'Unknown'],['Received',new Date(e.received).toLocaleString()]].forEach(([k,v])=>dl.append(el('dt','',k),el('dd','',v)));
 const mv=el('div','mv'),sel=deptSelect(e.department),lb=el('label','','Move to');sel.onchange=()=>sel.value!==e.department&&route([e.id],sel.value,[r]);mv.append(lb,sel);m.append(dl,mv);
 b.onclick=()=>b.setAttribute('aria-expanded',String(r.classList.toggle('open')));r.append(cb,b,m);return r}
function head(){const h=$('#panel .head');if(!h)return;h.replaceChildren();
 if(S.sel.size){const bk=el('div','bulk');const sel=deptSelect(null,'Move to');sel.onchange=()=>sel.value&&route([...S.sel],sel.value,[...document.querySelectorAll('.row.sel')]);const x=el('button','btn ghost');x.append(ic('x'),'Clear');x.onclick=()=>{S.sel.clear();page()};bk.append(el('b','',S.sel.size+' selected'),sel,x);h.append(bk);return}
 const g=el('div','seg');SRC.forEach(([k,l])=>{const b=el('button','',l);b.setAttribute('aria-pressed',String(S.src===k));b.onclick=()=>{S.src=k;S.limit=100;reload()};g.append(b)});h.append(g,el('span','sub',''))}
async function page(){const p=$('#panel');p.setAttribute('aria-busy','true');
 try{const u='/api/emails?limit='+S.limit+(S.dept?'&department='+encodeURIComponent(S.dept):'')+(S.q?'&q='+encodeURIComponent(S.q):'')+(S.src?'&source='+S.src:'');const {emails}=await api(u);
  p.replaceChildren(el('div','head'));head();$('#title').textContent=S.dept||'All mail';$('#count').textContent=fmt(S.dept?S.counts[S.dept]||0:S.total)+' emails';
  if(!emails.length){p.append(el('div','empty',S.q?'No mail matches "'+S.q+'". Try a sender name or a word from the subject.':'Nothing here yet. New mail appears after the next sync.'));}
  else{let last='';emails.forEach(e=>{const d=day(e.received);if(d!==last){p.append(el('div','day',d));last=d}p.append(row(e))});
   if(emails.length>=S.limit){const m=el('button','btn ghost more-btn','Show more');m.onclick=()=>{S.limit+=100;page()};p.append(m)}}}
 catch(x){if(x.message==='signed out')return;const d=el('div','empty','Could not load mail. Check your connection and try again.'),b=el('button','btn ghost','Retry');b.onclick=page;d.append(el('br'),b);p.replaceChildren(d)}
 p.setAttribute('aria-busy','false')}
const reload=async()=>{nav();overview();await page()};let t;
$('#q').oninput=()=>{clearTimeout(t);t=setTimeout(()=>{S.q=$('#q').value.trim();S.limit=100;reload()},300)};
$('#out').onclick=async()=>{await fetch('/api/logout',{method:'POST'});location.href='/login'};
document.addEventListener('keydown',e=>{if(e.key==='Escape'){if(S.sel.size){S.sel.clear();page()}else if($('#q').value){$('#q').value='';S.q='';reload()}$('#q').blur();return}
 const tg=e.target.tagName;if(tg==='INPUT'||tg==='SELECT'||e.metaKey||e.ctrlKey||e.altKey)return;
 if(e.key==='/'){e.preventDefault();$('#q').focus()}else if(e.key==='j'||e.key==='k'){const L=[...document.querySelectorAll('.line')],i=L.indexOf(document.activeElement);(L[Math.max(0,Math.min(L.length-1,i+(e.key==='j'?1:-1)))])?.focus()}});
stats().then(()=>{overview();return page()}).catch(()=>page());
setInterval(async()=>{if(document.querySelector('.row.open')||S.sel.size||document.activeElement.id==='q'||document.activeElement.tagName==='SELECT')return;try{await stats();overview();await page()}catch(x){}},30000);
</script></html>"""
