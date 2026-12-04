"""Gerador de estáticos com verificação automática. Exemplo com a Marca Exemplo (marca e produto fictícios).

Para um cliente real: troque PAL (cores do design system), FORBIDDEN (termos proibidos), os produtos,
PIECES (textos de cada peça), o slogan, o CTA e os arquivos logo.png / logo_branca.png / foto do produto.

Uso:
  python -I build.py            -> gera, verifica e corrige até passar (todas as peças, 4x5 e 9x16)
  python -I build.py P1 P2      -> só essas peças

Saída (pasta de cima):
  <produto>_<tema>_<formato>.png   1080x1350 e 1080x1920 (renderizado em 2x e reduzido: texto e foto mais nítidos)
  _alta/...png                     2160x2700 e 2160x3840 (mestre)
  QA.md                            resultado de cada verificação, rodada a rodada
  _contato.jpg                     todas as peças lado a lado

Laço: renderiza -> verifica -> se falhar algo que tem conserto mecânico (texto estourando, sobreposição, área segura),
ajusta o parâmetro (título -4 px, produto -6%) e renderiza de novo, até 8 rodadas. Falha de conteúdo (palavras,
termo proibido, cor fora da paleta, foto ampliada) não tem conserto automático: para e fica no QA.md como REPROVADA.

Fotos: só fotos reais do produto, em alta e com fundo transparente. Nunca ampliar.
"""
import json, pathlib, re, subprocess, sys
from PIL import Image
import numpy as np

HERE = pathlib.Path(__file__).parent
OUT = HERE.parent
ALTA = OUT / "_alta"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
SCALE = 2
FMT = {"4x5": (1080, 1350), "9x16": (1080, 1920)}
SAFE = {"4x5": (0, 0), "9x16": (250, 340)}         # faixas proibidas (topo, base) do guia
MARGIN = 64

# Paleta do design system (6 cores) + branco. As chaves são usadas no CSS abaixo.
PAL = {"azul": "#127A5F", "azulclaro": "#2FB88C", "turquesa": "#0E8F86", "marinho": "#0B3B33", "texto": "#14231F", "gelo": "#EEF4F1"}
ALLOWED = {tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) for h in PAL.values()} | {(255, 255, 255)}
FORBIDDEN = [r"promo", r"condi[cç][oõ]es especiais", r"melhor", r"[uú]nic[oa]", r"l[ií]der", r"black friday",
             r"pre[cç]o", r"desconto", r"R\$", r"garantimos", r"cura"]
MAX_WORDS = 20
MIN_PX = 26

FOTO = "produto.png"
PROD = ("Purificador de ar", "Modelo P1")
MARCA = "Marca Exemplo"
MARCA_DAGUA = "P1"
SLOGAN = "Ar limpo, <b>todo dia.</b>"
CTA = "Pedir orçamento"

# Cada peça: tema, fundo (azul = cor principal | claro), produto, foto, kicker, título (ou stat), checklist (até 4)
PIECES = {
    "P1": dict(prod=PROD, tema="filtragem", bg="azul", img=FOTO, kicker="Purificador de ar",
               title='Ar puro em <span class="hl">cada cômodo.</span>',
               checks=["Filtro em 3 camadas", "Sensor de qualidade do ar", "Modo noturno silencioso"]),
    "P2": dict(prod=PROD, tema="ambientes", bg="claro", img=FOTO, kicker="Para casa e escritório",
               title='Um aparelho, <span class="hl">vários ambientes.</span>',
               checks=["Quartos", "Salas de reunião", "Consultórios"]),
    "P3": dict(prod=PROD, tema="suporte", bg="azul", img=FOTO, kicker="Assistência técnica",
               title='Suporte do <span class="hl">começo ao fim.</span>',
               checks=["Instalação no local", "Troca de filtro agendada", "Atendimento por WhatsApp"]),
    "P4": dict(prod=PROD, tema="sensor", bg="claro", img=FOTO, kicker="Sensor inteligente",
               title='Mostra a <span class="hl">qualidade do ar.</span>',
               checks=["Índice na tela", "Ajuste automático", "Histórico no app"]),
}

FONTS = "".join(f"@font-face{{font-family:'Poppins';src:url('fonts/poppins-{w}.woff2') format('woff2');font-weight:{w};font-display:block}}"
                for w in (400, 500, 600, 700))
CK = ('<span class="ck"><svg viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="3.2" stroke-linecap="round" '
      'stroke-linejoin="round"><path d="M5 12.5l4.2 4.2L19 7"/></svg></span>')
ARROW = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" '
         'stroke-linejoin="round"><path d="M9 5l7 7-7 7"/></svg>')


def css(fmt, p, prm):
    w, h = FMT[fmt]
    top, bot = SAFE[fmt]
    A, AC, T, M, X, G = PAL["azul"], PAL["azulclaro"], PAL["turquesa"], PAL["marinho"], PAL["texto"], PAL["gelo"]
    blue = p["bg"] == "azul"
    fg, sub = ("#FFFFFF", "#FFFFFF") if blue else (A, X)
    head_top = (top + 150) if fmt == "9x16" else 170
    return f"""{FONTS}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{w}px;height:{h}px;overflow:hidden}}
body{{font-family:'Poppins',sans-serif;color:{sub};position:relative;-webkit-font-smoothing:antialiased;
 background:{f'radial-gradient(120% 75% at 80% 62%,{AC} 0%,{A} 42%,{M} 118%)' if blue else f'linear-gradient(180deg,#FFFFFF 0%,{G} 60%,{G} 100%)'}}}
.mark{{position:absolute;left:-40px;top:{int(h*.36)}px;font-weight:700;font-size:560px;line-height:1;letter-spacing:-24px;color:transparent;
 -webkit-text-stroke:5px {'rgba(255,255,255,.09)' if blue else 'rgba(10,120,209,.06)'}}}
.page{{position:absolute;left:{MARGIN}px;right:{MARGIN}px;top:{head_top}px;bottom:{bot + 160 if fmt == '9x16' else 160}px;display:flex;flex-direction:column}}
.logo{{position:absolute;right:{MARGIN}px;top:{top}px;background:{'#FFFFFF' if blue else f'linear-gradient(160deg,{A} 0%,{T} 100%)'};
 border-radius:{'0 0 30px 30px' if fmt == '4x5' else '30px'};padding:26px 28px 22px}}
.logo img{{width:200px;display:block}}
.kicker{{font-weight:500;font-size:{MIN_PX}px;letter-spacing:1.6px;text-transform:uppercase;color:{'#FFFFFF' if blue else T};max-width:620px}}
h1{{font-weight:600;font-size:{prm['T']}px;line-height:1.1;letter-spacing:-1px;color:{fg};margin-top:14px}}
h1 .hl{{color:{AC if not blue else '#FFFFFF'};{'opacity:1' if not blue else ''}}}
{'h1 .hl{color:#FFFFFF;border-bottom:6px solid ' + T + '}' if blue else ''}
.stat{{display:flex;align-items:flex-end;gap:24px;margin-top:10px}}
.stat .n{{font-weight:700;font-size:{prm['N']}px;line-height:.8;letter-spacing:-8px;color:{'#FFFFFF' if blue else T}}}
.stat h1{{margin:0 0 6px}}
.prodwrap{{flex:1;min-height:0;display:flex;align-items:center;justify-content:center;position:relative;margin-top:18px}}
.prodwrap img{{max-width:100%;max-height:min({prm['P']}px,100%);object-fit:contain;position:relative;z-index:2;
 filter:drop-shadow(0 26px 30px rgba(15,56,94,{'.45' if blue else '.22'}))}}
.podium{{position:absolute;left:50%;transform:translateX(-50%);bottom:4%;width:88%;height:22%;border-radius:50%;z-index:1;
 background:radial-gradient(closest-side,{'rgba(255,255,255,.30)' if blue else '#FFFFFF'} 0%,{'rgba(255,255,255,.10)' if blue else 'rgba(238,244,241,.9)'} 60%,rgba(238,244,241,0) 100%)}}
.namebox{{align-self:flex-start;display:inline-flex;flex-direction:column;gap:2px;background:{M if blue else A};color:#FFFFFF;border-radius:28px;
 padding:16px 28px;margin-top:-30px;position:relative;z-index:3}}
.namebox span{{font-weight:500;font-size:{MIN_PX}px;color:#FFFFFF;opacity:.92}} .namebox b{{font-weight:600;font-size:{prm['B']}px;line-height:1.15}}
.checks{{display:flex;flex-direction:column;gap:14px;margin-top:26px}}
.checks div{{display:flex;align-items:center;gap:16px;font-weight:400;font-size:{prm['B']}px;color:{sub}}}
.ck{{width:40px;height:40px;flex:none;border-radius:50%;background:{AC};display:flex;align-items:center;justify-content:center}}
.ck svg{{width:26px;height:26px}}
.foot{{position:absolute;left:{MARGIN}px;right:{MARGIN}px;bottom:{bot + 60 if fmt == '9x16' else 60}px;display:flex;align-items:center;justify-content:space-between}}
.slogan{{font-weight:400;font-size:{MIN_PX}px;color:{sub}}} .slogan b{{font-weight:600}}
.cta{{display:inline-flex;align-items:center;gap:10px;background:{'#FFFFFF' if blue else A};color:{A if blue else '#FFFFFF'};font-weight:600;
 font-size:{prm['B']}px;padding:18px 28px 18px 34px;border-radius:50px;white-space:nowrap}}
.cta svg{{width:{prm['B']}px;height:{prm['B']}px}}
.pills{{position:absolute;left:{MARGIN}px;right:0;bottom:{bot + 20 if fmt == '9x16' else 26}px;height:22px;display:flex;gap:12px}}
.pills i{{display:block;height:22px;border-radius:11px}}
.pills .d{{width:22px;background:{T}}} .pills .p{{width:60px;background:{AC}}} .pills .b{{flex:1;background:{'#FFFFFF' if blue else A};border-radius:11px 0 0 11px}}
"""


QA_JS = r"""
<script>
document.fonts.ready.then(()=>{setTimeout(()=>{
 const W=+document.body.dataset.w,H=+document.body.dataset.h, S=JSON.parse(document.body.dataset.safe), M=+document.body.dataset.margin;
 const R=e=>{const r=e.getBoundingClientRect();return {x:r.left,y:r.top,r:r.right,b:r.bottom}};
 const hit=(a,b)=>a.x<b.r-1&&b.x<a.r-1&&a.y<b.b-1&&b.y<a.b-1;
 const out={erros:[],avisos:[]};
 if(!document.fonts.check("600 40px Poppins")) out.erros.push("fonte Poppins nao carregou");
 // textos
 const txt=[...document.querySelectorAll('body *:not(script):not(style)')].filter(e=>[...e.childNodes].some(n=>n.nodeType==3&&n.textContent.trim()));
 const sizes=new Set();
 txt.forEach(e=>{const cs=getComputedStyle(e),fs=parseFloat(cs.fontSize),fw=+cs.fontWeight,big=e.closest('.n')||e.closest('.mark');
   if(e.closest('.mark'))return;
   if(!big){sizes.add(fs); if(fs<26-0.5) out.erros.push('texto menor que 26 px: "'+e.textContent.trim().slice(0,30)+'" ('+fs+')');
     if(fw>600) out.erros.push('peso acima de 600: "'+e.textContent.trim().slice(0,30)+'"');}
   const r=R(e); if(r.x<M-1||r.r>W-M+1) out.erros.push('texto fora da margem: "'+e.textContent.trim().slice(0,30)+'"');
   if(r.y<S[0]||r.b>H-S[1]) out.erros.push('texto na area proibida: "'+e.textContent.trim().slice(0,30)+'"');
 });
 if(sizes.size>3) out.erros.push('mais de 3 tamanhos de texto: '+[...sizes].join(', '));
 document.querySelectorAll('h1,.checks,.namebox,.foot,.kicker,.stat').forEach(e=>{if(e.scrollWidth>e.clientWidth+1) out.erros.push('texto estourando em .'+(e.className||e.tagName))});
 // palavras (fora do checklist e da marca d'agua)
 const clone=document.body.cloneNode(true); clone.querySelectorAll('.checks,.mark,script,style').forEach(e=>e.remove());
 const words=clone.textContent.replace(/[›»]/g,' ').split(/\s+/).filter(w=>/[\wÀ-ú0-9]/.test(w));
 out.palavras=words.length; if(words.length>20) out.erros.push('mais de 20 palavras na arte: '+words.length);
 out.texto=document.body.innerText.replace(/\s+/g,' ').trim();
 // blocos: sobreposicao e area segura
 const blk={logo:'.logo',cabeca:'.head',produto:'.prodwrap img',nome:'.namebox',checklist:'.checks',rodape:'.foot',pilulas:'.pills'};
 const rb={}; for(const k in blk){const e=document.querySelector(blk[k]); if(e) rb[k]=R(e);}
 const ok_pair=new Set(['produto|nome']);
 const ks=Object.keys(rb); for(let i=0;i<ks.length;i++)for(let j=i+1;j<ks.length;j++){const a=ks[i],b=ks[j];
   if(!ok_pair.has(a+'|'+b)&&!ok_pair.has(b+'|'+a)&&hit(rb[a],rb[b])) out.erros.push('sobreposicao: '+a+' x '+b);}
 for(const k of ['logo','cabeca','produto','nome','checklist','rodape']) if(rb[k]&&(rb[k].y<S[0]-1||rb[k].b>H-S[1]+1)) out.erros.push('fora da area segura: '+k);
 // foto: nao pode ser ampliada; tamanho minimo de presenca
 const im=document.querySelector('.prodwrap img'); const dpr=devicePixelRatio;
 out.foto={natural:im.naturalWidth+'x'+im.naturalHeight, na_tela:Math.round(im.width)+'x'+Math.round(im.height),
   ampliacao:+(im.width*dpr/im.naturalWidth).toFixed(2), area:+((im.width*im.height)/(W*(H-S[0]-S[1]))).toFixed(3)};
 if(out.foto.ampliacao>1.0) out.erros.push('foto ampliada '+out.foto.ampliacao+'x (perde nitidez)');
 if(out.foto.area<0.11) // presença mínima: ajuste ao formato do produto (vertical ~0,11; horizontal ~0,13)
 out.erros.push('produto pequeno demais ('+Math.round(out.foto.area*100)+'% da area util)');
 // logo
 const lg=document.querySelector('.logo img'); if(lg.width<190) out.erros.push('logo menor que 190 px');
 // cores
 const bad=new Set(); const pal=JSON.parse(document.body.dataset.pal);
 const chk=s=>{(s.match(/rgba?\([^)]*\)/g)||[]).forEach(c=>{const v=c.match(/[\d.]+/g).map(Number); if(v.length>3&&v[3]===0)return;
   const k=v.slice(0,3).join(','); if(!pal.includes(k)) bad.add(k);});};
 document.querySelectorAll('body,body *').forEach(e=>{if(e.closest('svg')&&e.tagName!=='svg')return;const cs=getComputedStyle(e);
   [cs.color,cs.backgroundColor,cs.backgroundImage,cs.borderTopColor,cs.borderBottomColor].forEach(chk);});
 if(bad.size) out.erros.push('cor fora da paleta: '+[...bad].join(' | '));
 out.blocos=rb;
 document.body.dataset.qa=JSON.stringify(out);
},300)});
</script>"""


def html(code, fmt, prm):
    p = PIECES[code]
    w, h = FMT[fmt]
    if "stat" in p:
        n, t = p["stat"]
        head = f'<div class="kicker">{p["kicker"]}</div><div class="stat"><span class="n">{n}</span><h1>{t}</h1></div>'
    else:
        head = f'<div class="kicker">{p["kicker"]}</div><h1>{p["title"]}</h1>'
    cat, nm = p["prod"]
    checks = "".join(f"<div>{CK}{c}</div>" for c in p["checks"])
    logo = "logo.png" if p["bg"] == "azul" else "logo_branca.png"
    pal = [",".join(map(str, c)) for c in ALLOWED]
    return f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><style>{css(fmt, p, prm)}</style></head>
<body data-w="{w}" data-h="{h}" data-safe='{json.dumps(list(SAFE[fmt]))}' data-margin="{MARGIN}" data-pal='{json.dumps(pal)}'>
<div class="mark">{MARCA_DAGUA}</div>
<div class="page"><div class="head">{head}</div>
<div class="prodwrap"><div class="podium"></div><img src="{prm.get('IMG', p['img'])}" style="{('width:%.2fpx;height:%.2fpx' % (prm['IMGSZ'][0] / SCALE, prm['IMGSZ'][1] / SCALE)) if 'IMGSZ' in prm else ''}" alt="{cat} {nm}"></div>
<div class="namebox"><span>{cat}</span><b>{nm}</b></div>
<div class="checks">{checks}</div></div>
<div class="foot"><div class="slogan">{SLOGAN}</div><div class="cta">{CTA} {ARROW}</div></div>
<div class="pills"><i class="d"></i><i class="p"></i><i class="b"></i></div>
<div class="logo"><img src="{logo}" alt="{MARCA}"></div>
{QA_JS}</body></html>"""


def edge(args):
    return subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files",
                           f"--force-device-scale-factor={SCALE}", "--virtual-time-budget=10000"] + args,
                          capture_output=True, text=True, encoding="utf-8", errors="ignore")


def lap(a):
    a = a.astype(float)
    return -4 * a[1:-1, 1:-1] + a[:-2, 1:-1] + a[2:, 1:-1] + a[1:-1, :-2] + a[1:-1, 2:]


def image_checks(png, fmt, qa, p):
    """Checagens na imagem final: tamanho exato e nitidez do equipamento (so pixels do produto) comparada
    com a foto original reduzida ao mesmo tamanho com Lanczos (o melhor resultado possivel)."""
    from PIL import ImageFilter
    err = []
    w, h = FMT[fmt]
    im = Image.open(png).convert("RGB")
    if im.size != (w * SCALE, h * SCALE):
        err.append(f"tamanho errado {im.size}")
    r = qa["blocos"]["produto"]
    box = [round(v * SCALE) for v in (r["x"], r["y"], r["r"], r["b"])]
    size = (box[2] - box[0], box[3] - box[1])
    ref = Image.open(HERE / p["img"]).convert("RGBA").resize(size, Image.LANCZOS)
    mask = np.asarray(ref.getchannel("A").filter(ImageFilter.MinFilter(9))) > 250
    m = mask[1:-1, 1:-1]
    lv = lap(np.asarray(im.crop(box).convert("L")))[m].var()
    lr = lap(np.asarray(ref.convert("L")))[m].var()
    nit = float(lv / lr) if lr else 0
    qa["foto"]["nitidez_vs_original"] = round(nit, 2)
    if nit < 0.85:
        err.append(f"foto menos nitida que a original ({nit:.2f} < 0,85)")
    return err


AUTO_FIX = [("estourando", "T"), ("sobreposicao", "P"), ("fora da area segura", "P"), ("texto na area proibida", "P"), ("pequeno demais", "G")]


def run(code, fmt, log):
    prm = dict(T=68 if fmt == "4x5" else 72, B=31, N=220 if fmt == "4x5" else 240, P=600 if fmt == "4x5" else 760)
    p = PIECES[code]
    name = f"{p['prod'][1].replace(' ', '-')}_{p['tema']}_{fmt}"
    for rodada in range(1, 9):
        prm.pop("IMG", None); prm.pop("IMGSZ", None)
        f = HERE / f"{name}.html"; f.write_text(html(code, fmt, prm), encoding="utf-8")
        w, h = FMT[fmt]
        png = ALTA / f"{name}.png"
        edge([f"--screenshot={png}", f"--window-size={w},{h}", f.as_uri()])
        d = edge([f"--window-size={w},{h}", "--dump-dom", f.as_uri()]).stdout
        m = re.search(r"data-qa='([^']*)'", d) or re.search(r'data-qa="([^"]*)"', d)
        if not m:
            log.append(f"| {name} | {rodada} | REPROVADA | verificador nao respondeu |"); return name, False
        qa = json.loads(m.group(1).replace("&quot;", '"').replace("&amp;", "&"))
        txt = qa["texto"].lower()
        erros = qa["erros"] + [f"termo proibido: {t}" for t in FORBIDDEN if re.search(t, txt)] + image_checks(png, fmt, qa, p)
        info = f"palavras {qa['palavras']} · foto {qa['foto']['na_tela']} de {qa['foto']['natural']} (ampliação {qa['foto']['ampliacao']}x, nitidez {qa['foto']['nitidez_vs_original']})"
        dw, dh = (round(qa["blocos"]["produto"][k2] * SCALE) - round(qa["blocos"]["produto"][k1] * SCALE) for k1, k2 in (("x", "r"), ("y", "b")))
        exact = f"_r_{name}.png"
        if prm.get("IMG") != exact or prm.get("IMGSZ") != (dw, dh):
            # 1 pixel da foto = 1 pixel da peca: reduz com Lanczos e renderiza de novo (nao conta como rodada)
            src = Image.open(HERE / p["img"]).convert("RGBA")
            dh2 = round(src.height * dw / src.width)
            src.resize((dw, dh2), Image.LANCZOS).save(HERE / exact)
            prm["IMG"], prm["IMGSZ"] = exact, (dw, dh)
            f.write_text(html(code, fmt, prm), encoding="utf-8")
            edge([f"--screenshot={png}", f"--window-size={w},{h}", f.as_uri()])
            erros = [e for e in erros if "nitida" not in e and "ampliada" not in e] + image_checks(png, fmt, qa, p)
            info = f"palavras {qa['palavras']} · foto {dw}x{dh} px reduzida de {qa['foto']['natural']} (nitidez {qa['foto']['nitidez_vs_original']})"
        if not erros:
            Image.open(png).resize((w, h), Image.LANCZOS).save(OUT / f"{name}.png", optimize=True)
            log.append(f"| {name} | {rodada} | APROVADA | {info} |"); return name, True
        fix = {k for frag, k in AUTO_FIX for e in erros if frag in e}
        log.append(f"| {name} | {rodada} | refazer | {'; '.join(erros)} · ajuste: {', '.join(sorted(fix)) or 'nenhum automático'} |")
        if not fix:
            return name, False
        if "T" in fix: prm["T"] -= 4; prm["N"] -= 12
        if "P" in fix: prm["P"] = int(prm["P"] * .94)
        elif "G" in fix: prm["P"] = int(prm["P"] * 1.08); prm["T"] -= 2
        if prm["T"] < 54 or prm["P"] < 300:
            log.append(f"| {name} | {rodada} | REPROVADA | limite de ajuste atingido |"); return name, False
    return name, False


def main():
    ALTA.mkdir(exist_ok=True)
    only = [a.upper() for a in sys.argv[1:]]
    log, res = ["| Peça | Rodada | Resultado | Detalhe |", "|---|---|---|---|"], []
    for code in PIECES:
        if only and code not in only:
            continue
        for fmt in FMT:
            name, ok = run(code, fmt, log); res.append((name, ok)); print(name, "OK" if ok else "FALHOU")
    (OUT / "QA.md").write_text("# Verificação automática dos estáticos\n\nRegras do design system v1 transformadas em testes. "
                               "Uma linha por rodada; a peça só sai na pasta quando passa em tudo.\n\n" + "\n".join(log) + "\n",
                               encoding="utf-8")
    pngs = [OUT / f"{n}.png" for n, ok in res if ok]
    if pngs:
        th = 600
        ims = [Image.open(x).convert("RGB") for x in pngs]
        ims = [i.resize((round(i.width * th / i.height), th), Image.LANCZOS) for i in ims]
        cols = 10
        sheet = Image.new("RGB", (sum(i.width for i in ims[:cols]) + 10 * cols, (th + 10) * ((len(ims) + cols - 1) // cols)), "white")
        x = y = 0
        for k, i in enumerate(ims):
            if k and k % cols == 0: x = 0; y += th + 10
            sheet.paste(i, (x, y)); x += i.width + 10
        sheet.save(OUT / "_contato.jpg", quality=88)
    print(f"{sum(ok for _, ok in res)}/{len(res)} aprovadas")


if __name__ == "__main__":
    main()
