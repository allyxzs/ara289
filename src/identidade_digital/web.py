"""UI roxo vidro: cartão de identidade de vidro fosco como herói,
grade de canais fictícios com anéis de consistência."""
import html
import json


def pagina_html(demo):
    dados = json.dumps(demo, ensure_ascii=False).replace("<", "\\u003c")
    canonico = demo["canonico"]
    iniciais = "".join(p[0] for p in canonico["nome"].split()[:2]).upper()
    return f"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ARA 289 — Identidade Digital</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;font-family:system-ui,'Segoe UI',sans-serif;color:#efeaff;
background:radial-gradient(900px 520px at 12% -10%,#3d2070 0,transparent 55%),
radial-gradient(760px 460px at 105% 110%,#241047 0,transparent 52%),#171126;min-height:100vh}}
header{{max-width:1100px;margin:0 auto;padding:26px 20px 4px;display:flex;flex-wrap:wrap;gap:14px;align-items:center;justify-content:space-between}}
h1{{margin:0;font-size:30px}}h1 .n{{color:#b79cff}}.sub{{color:#9d8fc4;margin:4px 0 0}}
nav{{display:flex;gap:8px;background:rgba(255,255,255,.06);border:1px solid rgba(183,156,255,.3);
border-radius:999px;padding:5px;backdrop-filter:blur(10px)}}
nav button{{border:0;background:transparent;color:#d9cfff;font:inherit;padding:7px 16px;border-radius:999px;cursor:pointer}}
nav button.ativo{{background:linear-gradient(120deg,#6d3bd1,#b79cff);color:#170b33;font-weight:700}}
main{{max-width:1100px;margin:0 auto;padding:18px 20px 42px;display:grid;grid-template-columns:400px 1fr;gap:20px}}
@media(max-width:860px){{main{{grid-template-columns:1fr}}}}
.cartao-id{{position:relative;border-radius:26px;padding:26px;transform:rotate(-1.2deg);
background:linear-gradient(135deg,rgba(183,156,255,.32),rgba(109,59,209,.16) 55%,rgba(255,255,255,.05));
border:1px solid rgba(214,196,255,.55);backdrop-filter:blur(16px);
box-shadow:0 26px 60px rgba(0,0,0,.55),inset 0 1px 0 rgba(255,255,255,.45)}}
.cartao-id::after{{content:"";position:absolute;inset:0;border-radius:26px;
background:linear-gradient(115deg,transparent 30%,rgba(255,255,255,.16) 45%,transparent 60%);pointer-events:none}}
.avatar{{width:92px;height:92px;border-radius:28px;display:flex;align-items:center;justify-content:center;
font-size:36px;font-weight:800;color:#170b33;background:linear-gradient(135deg,#d6c4ff,#8a5cff);
box-shadow:0 12px 28px rgba(109,59,209,.55)}}
.nome{{font-size:30px;font-weight:800;margin:16px 0 2px}}
.handle{{color:#cdb8ff;font-size:18px}}.bio{{color:#d9cfff;line-height:1.5}}
.chip{{display:inline-block;background:rgba(183,156,255,.18);border:1px solid rgba(183,156,255,.4);
border-radius:999px;padding:2px 12px;font-size:13px;margin-right:6px}}
.grande{{font-size:64px;font-weight:800;color:#b79cff;line-height:1}}
.painel{{background:rgba(255,255,255,.05);border:1px solid rgba(183,156,255,.25);border-radius:24px;
padding:20px;backdrop-filter:blur(12px);box-shadow:0 18px 40px rgba(0,0,0,.4)}}
.grade{{display:grid;grid-template-columns:1fr 1fr;gap:14px}}
@media(max-width:640px){{.grade{{grid-template-columns:1fr}}}}
.canal{{background:rgba(23,17,38,.55);border:1px solid rgba(183,156,255,.28);border-radius:18px;padding:16px}}
.canal .topo{{display:flex;justify-content:space-between;align-items:center;gap:10px}}
.anel{{width:58px;height:58px;border-radius:50%;display:flex;align-items:center;justify-content:center;
font-weight:800;font-size:17px;color:#efeaff;flex:none}}
.problema{{color:#ffb4a2;font-size:14px;margin:6px 0 0}}
.ok{{color:#9fe8c1;font-size:14px;margin:6px 0 0}}
textarea{{width:100%;min-height:160px;background:#100a20;color:#efeaff;border:1px solid rgba(183,156,255,.4);
border-radius:14px;padding:12px;font-family:ui-monospace,monospace;font-size:12px}}
button.acao{{background:linear-gradient(120deg,#6d3bd1,#b79cff);border:0;color:#170b33;font-weight:700;
border-radius:999px;padding:10px 22px;font:inherit;cursor:pointer}}
.nota{{color:#9d8fc4;font-size:13px}}.oculto{{display:none}}
</style></head><body>
<header><div><h1><span class="n">ARA 289</span> · Identidade Digital</h1>
<p class="sub">Nomes, avatares e presença consistente — local, em 127.0.0.1:2890</p></div>
<nav><button data-aba="canais" class="ativo">Canais</button><button data-aba="conferir">Conferir</button></nav></header>
<main>
<section class="cartao-id" aria-label="Cartão de identidade canônico">
<div class="avatar">{html.escape(iniciais)}</div>
<div class="nome" id="nome"></div><div class="handle" id="handle"></div>
<p class="bio" id="bio"></p>
<p><span class="chip" id="chip-avatar"></span><span class="chip" id="chip-cor"></span></p>
<div class="grande" id="consistencia">–</div>
<p class="bio" id="nivel"></p></section>
<div>
<section class="painel" id="aba-canais"><h2 style="margin-top:0">Consistência entre canais</h2>
<div class="grade" id="grade"></div>
<h2>Sugestões</h2><div id="sugestoes"></div></section>
<section class="painel oculto" id="aba-conferir"><h2 style="margin-top:0">Conferir outra identidade</h2>
<p class="nota">Cole JSON com <code>canonico</code> e <code>canais</code>
(nome, handle, bio, avatar, cor, link). Nada sai da máquina;
segredos são mascarados (••••).</p>
<textarea id="entrada" aria-label="JSON de perfis"></textarea>
<p><button class="acao" id="rodar">Medir consistência</button></p><div id="erro"></div></section>
</div></main>
<script>
let dados={dados};
const esc=s=>String(s).replace(/[&<>"]/g,c=>({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c]));
function mostrar(d){{dados=d;const c=d.canonico;
 document.getElementById('nome').textContent=c.nome;
 document.getElementById('handle').textContent='@'+c.handle;
 document.getElementById('bio').textContent=c.bio;
 document.getElementById('chip-avatar').textContent='avatar: '+c.avatar;
 document.getElementById('chip-cor').textContent='cor: '+c.cor;
 document.getElementById('consistencia').textContent=d.consistencia;
 document.getElementById('nivel').textContent=d.nivel+' · '+d.total_canais+' canais comparados';
 document.getElementById('grade').innerHTML=d.canais.map(x=>
  '<article class="canal"><div class="topo"><div><b>'+esc(x.canal)+'</b><br>'+
  '<span class="nota">'+esc(x.nome)+' · @'+esc(x.handle)+'</span></div>'+
  '<div class="anel" style="background:conic-gradient(#b79cff '+(x.nota*3.6)+'deg,#2a2140 0)">'+
  '<span style="background:#171126;border-radius:50%;width:44px;height:44px;display:flex;align-items:center;justify-content:center">'+x.nota+'</span></div></div>'+
  (x.problemas.length?x.problemas.map(p=>'<p class="problema">⚠ '+esc(p)+'</p>').join('')
   :'<p class="ok">✓ alinhado ao cartão canônico</p>')+'</article>').join('');
 document.getElementById('sugestoes').innerHTML=d.sugestoes.map(s=>'<p>• '+esc(s)+'</p>').join('');
}}
mostrar(dados);
document.querySelectorAll('nav button').forEach(b=>b.onclick=()=>{{
 document.querySelectorAll('nav button').forEach(x=>x.classList.toggle('ativo',x===b));
 ['canais','conferir'].forEach(a=>
  document.getElementById('aba-'+a).classList.toggle('oculto',a!==b.dataset.aba));}});
document.getElementById('rodar').onclick=async()=>{{
 const r=await fetch('/api/conferir',{{method:'POST',headers:{{'content-type':'application/json'}},
  body:document.getElementById('entrada').value}});
 const d=await r.json();
 if(d.erro){{document.getElementById('erro').innerHTML='<p class="problema">'+esc(d.erro)+'</p>';return;}}
 document.getElementById('erro').innerHTML='';mostrar(d.resultado);
 document.querySelector('nav button').click();}};
</script></body></html>"""
