"""Filma una demo de la web de Moldea en vertical, con voz, música y efectos: 720x1280 a 30 fps.
Se corre dentro de la carpeta del motor de serie-3d: python3 grabar.py episodios/NNN /ruta/a/moldea-web/index.html
Cada corte de episodio.json suma a "dice" y "pausa": "foco" (selector), "tocar" (botón) y "palabra" en que lo toca, "demo", "grande", "opciones" (con "titulo", cuántas palabras van en grande, y "lee", en qué palabra la voz nombra cada una), "escena" (dibujo de escenas.js)."""
import subprocess, sys, pathlib
from tiempos import *
from playwright.sync_api import sync_playwright
W, H, web = 360, 640, pathlib.Path(sys.argv[2]).resolve()
CSS = """nav,section:not(#demos),#demos>header,.tabs,#guia{display:none!important}*{transition:none!important}:focus-visible{outline:0!important}
html,body{height:640px;overflow:hidden}#fondo{height:150%!important;width:150%!important;inset:-25%!important}
#demos{padding:0!important;position:absolute;inset:0;background:rgba(5,6,8,.4)}
#app{position:absolute!important;left:14px;right:14px;top:192px;zoom:.88;overflow:visible!important}#vista{min-height:0!important}.pie,#vista:not(.ia) .chat,#vista.ia .item:nth-child(n+3){display:none!important}
#marca{position:absolute;left:22px;top:22px;font:700 24px/1 Logo}
#rot{position:absolute;left:22px;right:22px;top:62px;height:106px;display:flex;flex-wrap:wrap;gap:0 .26em;align-content:center;font:850 29px/1.06 Archivo;font-stretch:115%;text-transform:uppercase}
#rot.grande{top:150px;height:230px;font-size:42px}#rot span{display:inline-block}
#ops{position:absolute;left:22px;right:22px;top:392px;display:grid;gap:12px}#ops div{padding:16px 18px;font:700 20px Archivo}#ops b{color:var(--verde);margin-right:10px}
#esc{position:absolute;inset:0;width:360px;height:640px}
#dedo{position:absolute;width:34px;height:34px;margin:-17px;border-radius:50%;background:rgba(255,255,255,.55);border:2px solid #fff;opacity:0}"""
JS = """()=>{const $=s=>document.querySelector(s),L=(a,b,k)=>a+(b-a)*k,S=x=>Math.max(0,Math.min(1,x)),sale=x=>1-(1-S(x))**4,salta=x=>{x=S(x);return 1+2.7*(x-1)**3+1.7*(x-1)**2};
$('#demos').insertAdjacentHTML('beforeend','<svg id=esc viewBox="0 0 360 640"></svg><div id=marca>Moldea</div><div id=rot></div><div id=ops></div><div id=dedo></div>');
let P,aro=null,antes=null,tapa=0,tapa0=0,hecho;
const app=()=>$('#app'),v=()=>$('#vista');
const caja=e=>{const t=app().style.transform;app().style.transform='none';const z=app().currentCSSZoom||1,A=app().getBoundingClientRect(),r=e.getBoundingClientRect();app().style.transform=t;return{x:(r.left-A.left)/z-8,y:(r.top-A.top)/z-8,w:r.width/z+14,h:r.height/z+14}};
const lejos=()=>{const o=[],e=P.foco&&v().querySelector(P.foco);if(e)for(let x=e;x!=v();x=x.parentElement)for(const y of x.parentElement.children)if(y!=x)o.push(y);return o};
window.plano=p=>{P=p;hecho=false;antes=aro;tapa0=tapa;if(p.demo)$(`[data-tab="${p.demo}"]`).click();
 if(p.foco&&!v().querySelector(p.foco))throw Error('No existe '+p.foco);
 v().className=/chat|ia/.test(p.foco||'')?'ia':'';$('#rot').className=p.grande?'grande':'';$('#rot').innerHTML='';for(const w of p.pal.slice(0,p.escena||p.foco?0:p.titulo||99)){const s=document.createElement('span');s.textContent=w.replace(/[,.]$/,'');$('#rot').append(s)}
 $('#ops').innerHTML=(p.opciones||[]).map((o,i)=>`<div class="glass"><b>${'AB'[i]}</b>${o}</div>`).join('');
 return Math.max(0,...[...v().querySelectorAll('.item,.horas,.chat')].map(e=>e.getBoundingClientRect().bottom))};
const grupo=t=>{let n=0;P.gr.forEach((x,i)=>{if(t>=P.tp[x[0]]-.06)n=i});const x=P.gr[n],r=$('#rot');if(r.dataset.n!=P.n+'-'+n){r.dataset.n=P.n+'-'+n;r.innerHTML='';for(const i of x){const s=document.createElement('span');s.textContent=P.pal[i].replace(/[,.:]$/,'');s.dataset.i=i;r.append(s)}}};
window.cuadro=t=>{const q=t-P.t,k=sale(q/.26),d=q/P.dur;
 if(P.escena||P.foco)grupo(t);
 const boca=P.e[Math.round((t-P.v)*30)]||0;$('#esc').innerHTML=P.escena?ESCENAS[P.escena](q,P,i=>t-P.tp[Math.max(0,Math.min(i,P.tp.length-1))]+.05,Math.min(1,boca*.8)):'';app().style.visibility=P.escena?'hidden':'';$('#aro').style.visibility=P.escena?'hidden':'';
 if(P.tocar&&t>=P.toque&&!hecho){$(P.tocar).click();hecho=true}
 document.querySelectorAll('#vista *').forEach(e=>{e.style.filter='';e.style.opacity=''});
 for(const e of lejos()){e.style.filter=`blur(${6*k}px)`;e.style.opacity=L(1,.4,k)}
 tapa=L(tapa0,P.grande?1:0,k);v().style.filter=tapa>.01?`blur(${9*tapa}px)`:'';app().style.opacity=1-.75*tapa;
 const e=P.foco&&v().querySelector(P.foco),a=$('#aro');app().classList.remove('foco');
 if(e){const r=caja(e),o=antes||{x:r.x-26,y:r.y-26,w:r.w+52,h:r.h+52},m=salta(q/.3);aro={x:L(o.x,r.x,m),y:L(o.y,r.y,m),w:L(o.w,r.w,m),h:L(o.h,r.h,m)};Object.assign(a.style,{left:aro.x+'px',top:aro.y+'px',width:aro.w+'px',height:aro.h+'px',opacity:antes?1:k});
  app().style.transformOrigin=`50% ${r.y+r.h/2}px`}else{a.style.opacity=0;aro=null;app().style.transformOrigin='50% 40%'}
 const z=(P.foco?L(.95,1,k)+.025*d:L(.9,.96,k)+.03*d);app().style.transform=`translateY(${L(P.grande?0:18,0,k)}px) scale(${z})`;
 $('#fondo').style.transform=`translate(${Math.sin(t*.9)*16}px,${Math.cos(t*.7)*18}px) rotate(${Math.sin(t*.5)*3}deg) scale(${1+.03*Math.sin(t*1.3)})`;
 [...$('#rot').children].forEach((s,j)=>{const i=s.dataset.i??j,x=(t-P.tp[i]+.06)/.2;s.style.opacity=S(x*2);s.style.transform=`translateY(${L(22,0,salta(x))}px) scale(${L(.7,1,salta(x))})`});
 [...$('#ops').children].forEach((s,i)=>{const x=(q-.45-i*.22)/.28;s.style.opacity=S(x*2);const w=P.lee,on=w&&t>=P.tp[w[i]]-.06&&!(t>=P.tp[w[i+1]]-.06),l=on?sale((t-P.tp[w[i]]+.06)/.2):0;s.style.transform=`translateX(${L(60,0,salta(x))}px) scale(${1+.05*l})`;s.style.boxShadow=l?`0 0 0 ${2*l}px #fff,0 0 ${26*l}px rgba(255,255,255,.55)`:'';if(w&&!on&&t>=P.tp[w[0]]-.06)s.style.opacity=.5});
 $('#rot').style.transformOrigin='0 50%';const h=[...$('#rot').children].filter((s,j)=>t>=P.tp[s.dataset.i??j]-.06).pop();[...$('#rot').children].forEach(s=>s.style.color=(P.escena||P.foco)&&s!=h?'#c2c9d1':'#fff');$('#rot').style.transform=`scale(${.96+.07*Math.min(1,q/2)})`;
 const D=$('#dedo');D.style.opacity=0;if(P.tocar){const b=$(P.tocar).getBoundingClientRect(),y=(t-P.toque);const c=sale((y+.4)/.35);D.style.left=L(330,b.left+b.width/2,c)+'px';D.style.top=L(600,b.top+b.height/2,c)+'px';D.style.opacity=S((y+.4)/.1)*S((.45-y)/.15);D.style.transform=`scale(${1-.35*S(1-Math.abs(y)/.09)})`}}}"""
sale, mudo = f'{C}/video.mp4', f'{C}/mudo.mp4'
ini = [0]+[round(l['t']-.06, 3) for l in V[1:]]+[DUR]
planos = [{**{k: x for k, x in c.items() if k != 'dice'}, 'pal': l['pal'], 'tp': l['tp'], 'gr': l['gr'], 'e': l['e'], 'v': l['t'], 'n': n, 't': a, 'dur': b-a, 'toque': l['tp'][min(c.get('palabra', 1), len(l['tp'])-1)]} for n, (c, l, a, b) in enumerate(zip(E['cortes'], V, ini, ini[1:]))]
planos[0]['tp'][:len(V[0]['gr'][0])] = [-1]*len(V[0]['gr'][0]) # la portada ya arranca con texto
for p in planos:
    if p.get('opciones') and p['dur'] < 2.5: print(f"OJO: las opciones duran {p['dur']:.1f} s y no se llegan a leer: subí la pausa del corte siguiente")
    if p['dur'] > (5.5 if p.get('escena') else 3.2) and not p.get('opciones'): print(f"OJO: plano lento, {p['dur']:.1f} s: {' '.join(p['pal'])}")
mezcla = pathlib.Path('audio.py').read_text(); assert mezcla.count('m = (amb*') == 1
subprocess.run([sys.executable, '-c', mezcla.replace('m = (amb*', 'm = (0*amb*'), C], check=True) # el motor suma lluvia de fondo: acá suena a ruido blanco
ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-r', str(FPS), '-i', '-', '-vf', 'format=yuv420p', '-c:v', 'libx264', '-crf', '17', mudo], stdin=subprocess.PIPE)
with sync_playwright() as p:
    try: b = p.chromium.launch(args=['--no-sandbox'])
    except Exception: b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    g = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=2)
    g.goto(web.as_uri()); g.add_style_tag(content=CSS); g.evaluate(pathlib.Path(__file__).with_name('escenas.js').read_text()); g.evaluate(JS); g.evaluate('document.fonts.ready.then(()=>1)')
    act = -1
    for f in range(round(DUR*FPS)):
        t = f/FPS; n = max(i for i, x in enumerate(planos) if x['t'] <= t)
        if n != act:
            fondo = g.evaluate('p=>plano(p)', planos[n]); act = n
            if fondo > 545 and not planos[n].get('grande') and not planos[n].get('escena'): print(f'OJO: Instagram tapa el pie de la demo ({fondo:.0f}, máximo 545) en el plano {n}')
        g.evaluate('t=>cuadro(t)', t); ff.stdin.write(g.screenshot(type='jpeg', quality=95))
    b.close()
ff.stdin.close(); assert ff.wait() == 0
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', mudo, '-i', f'{C}/mezcla.wav', '-af', 'loudnorm=I=-14:TP=-2:LRA=11', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', '-movflags', '+faststart', sale], check=True)
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', sale, '-vf', 'fps=3,scale=180:-1,tile=9x4', '-frames:v', '1', f'{C}/hoja.png'], check=True)
quieto = subprocess.run(['ffmpeg', '-v', 'info', '-i', sale, '-vf', 'freezedetect=n=0.0003:d=0.2', '-an', '-f', 'null', '-'], capture_output=True, text=True).stderr
if 'freeze_start' in quieto: print('OJO: hay momentos quietos', [x.split(':')[-1].strip() for x in quieto.split('\n') if 'freeze_start' in x])
d = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', sale])); assert abs(d-DUR) < .2, (d, DUR); print('ok', round(d, 1), 's')
