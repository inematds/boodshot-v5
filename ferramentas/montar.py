#!/usr/bin/env python3
"""Transforma o mapa de batidas em um filme do Bloodshot, com UM ARQUIVO POR CENA.

  montar.py batidas.json                 escreve o filme e confere se compila
  montar.py batidas.json --fotos folha.jpg      folha de imagens, em segundos
  montar.py batidas.json --render video.mp4
  montar.py batidas.json --refazer c03   volta a cena c03 ao código gerado

Os arquivos cena_XX.blood são seus: depois que você ou a sua IA editam um, o montador não mexe mais nele.
Os desenhos são SVG comuns (sem degradê, sem texto, sem filtro).
"""
import argparse, hashlib, json, re, shutil, subprocess, tempfile
from pathlib import Path
import batidas as B
from comum import LARG, ALT, ler, nome_blood, no_motor, pare, pasta_motor

DE = {"cresce": 0, "esquerda": 1, "direita": 2, "cima": 3, "baixo": 4, "aparece": 5, "pronto": 6}
SVG_PROIBIDO = re.compile(r"<(text|image|filter|linearGradient|radialGradient|style|script|foreignObject)\b", re.I)
SELO = "/// Gerado por montar.py. Pode editar: cena editada nunca é sobrescrita. selo="

MAIN = '''/// {titulo}
/// Gerado por montar.py a partir do mapa de batidas. Não edite: mude o mapa ou as cenas.
namespace bloodshot.{ns}

/// Largura real de cada texto, medida uma vez com a fonte que vai para a tela.
pub struct Medida {{ pub texto: str, pub corpo: f32, pub w: f32 }}

/// Cada objeto do mapa: "cena/nome", o número dele (para esconder na conferência) e o desenho que usa.
pub struct Item {{ pub chave: str, pub n: u64, pub arte: u64 }}

pub struct Filme {{ pub arte: Vec<bloodshot.SvgDocument>, pub oculta: u64, pub medidas: Vec<Medida>, pub itens: Vec<Item> }}

impl bloodshot.Painter for Filme {{
    fn draw(f: Filme, sample: bloodshot.Sample, mut stage: bloodshot.Stage, mut v: ui.View<bloodshot.PreviewMsg>) {{
        let ns = sample.t_ns
        let raiz = v.style(ui.Style {{ bg: .Some(ui.Color.srgb(0u8, 0u8, 0u8, 1.0)) }})
        v.stack("root", ui.Box {{ style: raiz, w: ui.Sizing.Fill, h: ui.Sizing.Fill }}) {{ mut v =>
{despacho}
{legendas}
        }}
    }}
}}

priv fn medida(texto: str, corpo: f32) -> Medida needs {{ bloodshot.TextHost }} {{
    Medida {{ texto: texto.clone(), corpo, w: bloodshot.exact_advance(texto, corpo, ui.FACE_SEMIBOLD) }}
}}

priv fn filme(oculta: u64) -> bloodshot.Scene<Filme> needs {{ bloodshot.TextHost }} fails {{ bloodshot.Error }} {{
    let seq = bloodshot.Seq.new()
{batidas}
    seq.seek({fim}u64)
    bloodshot.Scene<Filme> {{
        title: "{titulo}", duration_ns: {fim}u64, tl: seq.compile_timeline()?
        spec: bloodshot.CanvasSpec {{ fps: bloodshot.Fps({fps}u32), ..bloodshot.CanvasSpec.hd1080p60() }}
        rig: Filme {{
            arte: [{artes}], oculta
            medidas: [{medidas}]
            itens: [{itens}]
        }}
        audio: [{audio}]
        cuts: [{cortes}]
    }}
}}

priv fn rodar(args: Vec<str>) -> u8 needs {{
    std.sys.Fs, std.sys.Process, std.sys.Env, std.sys.Stdio, std.sys.Clock,
    ui.WindowHost, bloodshot.Host, bloodshot.TextHost
}} {{
    let p = try {{ bloodshot.FilmParams.parse(args)? }} catch {{ u => return cli.report(u) }}
    try {{
        p.apply_cli_overrides()?
        let oculta = p.integer(bloodshot.IntParam {{ name: "oculta", initial: 0, min: 0, max: 9999, help: "Esconde um objeto pelo numero (0 = nenhum)" }})?.to_u64()
        let .Some(opts) = p.finish()? else {{ return 0u8 }}
        bloodshot.run_scene_cli(filme(oculta)?, opts)
    }} catch {{
        e => {{ std.sys.Stdio.eprintln("{titulo}: ${{e.detail}}"); 1u8 }}
    }}
}}

pub fn main() -> u8 {{
    provide {{ bloodshot.FilmHost }} {{
        rodar(std.os.args())
    }}
}}
'''

PALCO = '''namespace bloodshot.{ns}

/// Onde e quando um desenho aparece. Medidas em pontos (tela de 960 x 540) e segundos dentro da cena.
@derive(Copy)
struct Peca {{
    x: f32
    y: f32
    w: f32
    h: f32
    entra: f32 = 0.0
    sai: f32 = -1.0
    /// 0 cresce, 1 vem da esquerda, 2 da direita, 3 de cima, 4 de baixo, 5 só aparece, 6 já está lá quando a cena abre
    de: u8 = 0u8
    /// Caminho extra percorrido entre `anda_de` e `anda_ate`
    dx: f32 = 0.0
    dy: f32 = 0.0
    anda_de: f32 = 0.0
    anda_ate: f32 = 1.0
    linear: bool = false
    /// Graus por segundo
    gira: f32 = 0.0
    /// Altura do balanço, em pontos
    flutua: f32 = 0.0
    opaco: f32 = 1.0
}}

fn suave(u: f32) -> f32 {{ bloodshot.ease_at(bloodshot.Ease.Bezier {{ x1: 0.22, y1: 0.0, x2: 0.12, y2: 1.0 }}, ui.clamp01(u)) }}

fn cor(r: u8, g: u8, b: u8) -> ui.Color {{ ui.Color.srgb(r, g, b, 1.0) }}

/// Sobe em 0,24 s e desce em 0,24 s dentro de [a, b): legenda sem estalo.
fn janela(ns: u64, a: u64, b: u64) -> f32 {{ ui.clamp01(std.num.min<f32>(bloodshot.secs(ns - a), bloodshot.secs(b - ns)) / 0.24) }}

/// Fundo em degradê, de cima para baixo.
fn fundo(mut v: ui.View<bloodshot.PreviewMsg>, mut stage: bloodshot.Stage, a: ui.Color, b: ui.Color) {{
    stage.layer_begin(v, bloodshot.gpu.LayerTransform {{}})
    stage.fill_quad_gradient([ui.canvas.Pt.new(0.0, 0.0), ui.canvas.Pt.new(960.0, 0.0), ui.canvas.Pt.new(960.0, 540.0), ui.canvas.Pt.new(0.0, 540.0)], [a, a, b, b])
    stage.layer_end(v)
}}

fn acha(f: Filme, chave: str) -> (u64, u64) {{
    for i in f.itens {{ if i.chave == chave {{ return (i.n, i.arte) }} }}
    (0, 0)
}}

/// Para desenho feito à mão dentro da cena: põe a etiqueta e diz se é para desenhar agora.
///     if mostra(f, mut stage, "c01/onda", ui.Rect.new(x, y, w, h)) {{ ...desenhe... }}
fn mostra(f: Filme, mut stage: bloodshot.Stage, chave: str, rect: ui.Rect) -> bool {{
    let (n, _) = acha(f, chave)
    stage.tag(chave, rect)
    n == 0 || f.oculta != n
}}

/// Desenha um objeto do mapa. `chave` é "cena/nome": mudar a ordem do mapa não troca os desenhos.
fn peca(f: Filme, mut v: ui.View<bloodshot.PreviewMsg>, mut stage: bloodshot.Stage, chave: str, t: f32, p: Peca) {{
    let (n, arte) = acha(f, chave)
    if n == 0 {{ stage.record_dropped(1); return }}
    if t < p.entra || f.oculta == n {{ return }}
    let k: f32 = if p.de == 6u8 {{ 1.0 }} else {{ suave((t - p.entra) / 0.55) }}
    let some = if p.sai > 0.0 {{ 1.0 - ui.clamp01((t - p.sai) / 0.3) }} else {{ 1.0 }}
    if some <= 0.001 {{ return }}
    let u = ui.clamp01((t - p.anda_de) / std.num.max<f32>(p.anda_ate - p.anda_de, 0.001))
    let anda = if p.linear {{ u }} else {{ suave(u) }}
    // O desenho nasce inteiro dentro da tela; a camada leva para o lugar certo.
    let cabe = std.num.min<f32>(1.0, std.num.min<f32>(940.0 / p.w, 520.0 / p.h))
    let w = p.w * cabe
    let h = p.h * cabe
    let falta = 1.0 - k
    let vem_x: f32 = if p.de == 1u8 {{ -140.0 * falta }} else if p.de == 2u8 {{ 140.0 * falta }} else {{ 0.0 }}
    let vem_y: f32 = if p.de == 3u8 {{ -110.0 * falta }} else if p.de == 4u8 {{ 110.0 * falta }} else {{ 0.0 }}
    let nasce: f32 = if p.de == 0u8 {{ 0.6 + 0.4 * k }} else {{ 1.0 }}
    let balanco = p.flutua * std.f32.sin(1.7 * t + n.to_f32())
    let rect = ui.Rect.new(0.0, 0.0, w, h)
    stage.layer_begin(v, bloodshot.gpu.LayerTransform {{
        tx: p.x + p.w * 0.5 - w * 0.5 + vem_x + p.dx * anda
        ty: p.y + p.h * 0.5 - h * 0.5 + vem_y + p.dy * anda + balanco
        sx: nasce / cabe
        sy: nasce / cabe
        anchor_x: w * 0.5
        anchor_y: h * 0.5
        rotate_deg: p.gira * (t - p.entra)
        opacity: k * some * p.opaco
    }})
    stage.tag(chave, rect)
    try {{ bloodshot.draw_svg(mut v, mut stage, f.arte[arte], bloodshot.SvgStyle {{ key: "obj$n", rect }})? }} catch {{ _ => stage.record_dropped(1) }}
    stage.layer_end(v)
}}

/// Uma linha de texto centralizada em `cx`, com fundo opcional.
fn linha(f: Filme, mut v: ui.View<bloodshot.PreviewMsg>, mut stage: bloodshot.Stage, key: str, texto: str, cx: f32, y: f32, corpo: f32, tinta: ui.Color, caixa: f32, alfa: f32) {{
    if alfa <= 0.001 || {mudo} {{ return }}
    let st = bloodshot.TypeStyle.new(corpo, ui.FACE_SEMIBOLD, tinta)
    let w = st.width(texto)
    for m in f.medidas {{ if m.corpo == corpo && m.texto == texto {{ w = m.w }} }}
    stage.layer_begin(v, bloodshot.gpu.LayerTransform {{ opacity: alfa }})
    if caixa > 0.0 {{
        let r = ui.Rect.new(cx - w * 0.5 - 16.0, y - 6.0, w + 32.0, corpo * 1.25 + 12.0)
        let _ = bloodshot.draw_panel(mut v, "${{key}}_cx", r, bloodshot.PanelSpec {{ radius: 10.0, fill: ui.Color.srgb(8u8, 10u8, 16u8, caixa) }})
    }}
    stage.type_line(mut v, key, texto, bloodshot.StyledTextSpec {{ x: cx - w * 0.5, y, style: st }})
    stage.layer_end(v)
}}
'''


def n(x):
    s = f"{float(x):.4f}".rstrip("0")
    return s + "0" if s.endswith(".") else s


def ns(t):
    return round(t * 1000) * 1_000_000


def txt(s):
    return s.replace("\\", "\\\\").replace('"', '\\"').replace("$", "\\$").replace("\n", " ")


def cor(h):
    h = h.lstrip("#")
    if not re.fullmatch(r"[0-9a-fA-F]{6}", h):
        pare(f"cor inválida: #{h} (use #rrggbb)")
    return "cor({}u8, {}u8, {}u8)".format(*(int(h[i:i + 2], 16) for i in (0, 2, 4)))


def le_svg(p):
    s = p.read_text(encoding="utf-8")
    ruim = SVG_PROIBIDO.search(s)
    if ruim:
        pare(f"{p.name}: o Bloodshot não lê <{ruim[1]}>. Use só formas e cores lisas")
    s = re.sub(r"<\?xml.*?\?>|<!--.*?-->|<!DOCTYPE.*?>", "", s, flags=re.S)
    m = re.search(r"viewBox\s*=\s*[\"']([^\"']+)", s)
    if not m:
        pare(f"{p.name}: falta viewBox")
    vb = [float(x) for x in re.split(r"[\s,]+", m[1].strip())]
    return re.sub(r"\s+", " ", s.replace('"', "'")).strip(), vb[3] / vb[2]


LIGA = set("a o as os um uma e ou de do da dos das em no na nos nas por para pra pelo pela com sem que se ao à às ele ela the of to in and el la los las y en con".split())


def linhas_legenda(ws, maximo=44):
    """Quebra a fala em linhas curtas, com o tempo de cada uma, sem deixar "de", "e" ou "a" pendurado no fim."""
    out, atual = [], []
    for i, w in enumerate(ws):
        atual.append(w)
        prox = ws[i + 1][0] if i + 1 < len(ws) else ""
        largura = len(" ".join(x[0] for x in atual)) + len(prox) + 1
        if not prox or largura > maximo or re.search(r"[.!?]$", w[0]) or (re.search(r"[,;:]$", w[0]) and len(atual) > 3):
            sobra = []
            while prox and len(atual) > 2 and re.sub(r"\W", "", atual[-1][0].lower()) in LIGA:
                sobra.insert(0, atual.pop())
            out.append([" ".join(x[0] for x in atual), atual[0][1], atual[-1][2]]); atual = sobra
    for a, b in zip(out, out[1:]):
        a[2] = b[1] if b[1] - a[2] < 0.6 else a[2] + 0.25
    return out


def codigo_cena(c, num, arte_de, alturas, itens):
    dur = c["fim"] - c["ini"]
    corpo = [f"    fundo(mut v, mut stage, {cor(c['fundo'][0])}, {cor(c['fundo'][1])})"]
    for o in c["objetos"]:
        num[0] += 1
        o["_n"] = num[0]
        w = float(o["w"]); h = w * alturas[o["svg"]]
        entra = B.tempo_de(c, o.get("entra", 0))
        campos = [f"x: {n(o['x'])}", f"y: {n(o['y'])}", f"w: {n(w)}", f"h: {n(h)}", f"entra: {n(entra)}"]
        if o.get("sai") is not None:
            campos.append(f"sai: {n(B.tempo_de(c, o['sai']))}")
        if o.get("de", "cresce") not in DE:
            pare(f'{c["id"]}/{o["nome"]}: "de" tem que ser um destes: {", ".join(DE)}')
        campos.append(f"de: {DE[o.get('de', 'cresce')]}u8")
        if o.get("anda"):
            a = o["anda"]
            campos += [f"dx: {n(a.get('x', 0))}", f"dy: {n(a.get('y', 0))}",
                       f"anda_de: {n(B.tempo_de(c, a.get('de', entra)))}", f"anda_ate: {n(B.tempo_de(c, a.get('ate', dur)))}"]
            if a.get("linear"):
                campos.append("linear: true")
        for k in ("gira", "flutua", "opaco"):
            if k in o:
                campos.append(f"{k}: {n(o[k])}")
        itens.append(f'Item {{ chave: "{txt(c["id"] + "/" + o["nome"])}", n: {num[0]}, arte: {arte_de[o["svg"]]} }}')
        corpo.append(f'    peca(f, mut v, mut stage, "{txt(c["id"] + "/" + o["nome"])}", t, Peca {{ {", ".join(campos)} }})')
    for i, r in enumerate(c.get("rotulos", [])):
        a = B.tempo_de(c, r.get("entra", 0)); b = B.tempo_de(c, r["sai"]) if r.get("sai") is not None else dur + 1
        corpo.append(f'    linha(f, mut v, mut stage, "rot{i}", "{txt(r["texto"])}", {n(r["x"])}, {n(r["y"])}, {n(r.get("corpo", 22))}, '
                     f'cor(255u8, 255u8, 255u8), 0.78, suave((t - {n(a)}) / 0.4) * ui.clamp01(({n(b)} - t) / 0.24))')
    if c.get("texto"):
        corpo.append(f'    linha(f, mut v, mut stage, "titulo", "{txt(c["texto"])}", 480.0, 34.0, 40.0, cor(255u8, 255u8, 255u8), 0.0, suave((t - 0.15) / 0.5))')
    return (f"\n/// {c['id']}: {txt(c['fala'])}\n/// `t` são os segundos dentro da cena, que dura {dur:.2f} s.\n"
            f"fn cena_{c['id']}(f: Filme, mut v: ui.View<bloodshot.PreviewMsg>, mut stage: bloodshot.Stage, t: f32) {{\n"
            + "\n".join(corpo) + "\n}\n")


def selo(corpo):
    return hashlib.sha256(corpo.encode()).hexdigest()[:16]


def editada(p):
    """A cena foi mexida à mão se o corpo não bate com o selo da primeira linha."""
    if not p.exists():
        return False
    cab, _, corpo = p.read_text(encoding="utf-8").partition("\n")
    return not (cab.startswith(SELO) and cab[len(SELO):].strip() == selo(corpo))


def audio_pronto(origem, destino):
    """WAV 48 kHz estéreo perto de -16,5 LUFS; um limitador segura os picos em -2 dB."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(origem), "-af", "loudnorm=print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    try:
        m = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])
        ganho = -16.5 - float(m["input_i"])
    except ValueError:
        pare(f"não consegui ler o áudio {origem}")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(origem), "-af", f"volume={ganho:.2f}dB,alimiter=limit=0.794:attack=2:release=60:level=disabled", "-ar", "48000", "-ac", "2",
                    "-c:a", "pcm_s16le", str(destino)], check=True)


def montar(mapa, refazer=()):
    d = ler(mapa)
    base = Path(mapa).resolve().parent
    ruins = B.conferir(d, base)
    if ruins:
        pare("o mapa tem problemas:\n- " + "\n- ".join(ruins))
    _, blood = pasta_motor()
    nome = nome_blood(d["nome"])
    pasta = blood / "src/examples/studies" / nome
    guardado = base / "cenas"                      # cópia das cenas junto do mapa, para o seu git
    pasta.mkdir(parents=True, exist_ok=True); guardado.mkdir(exist_ok=True)

    svgs = list(dict.fromkeys(o["svg"] for c in d["cenas"] for o in c["objetos"]))
    arte_de = {s: i for i, s in enumerate(svgs)}
    alturas, consts = {}, []
    for s in svgs:
        corpo, alturas[s] = le_svg(base / s)
        consts.append(f'/// {s}\nconst ARTE_{arte_de[s]}: str = "{txt(corpo)}"')
    (pasta / "arte.blood").write_text(f"namespace bloodshot.{nome}\n\n" + "\n\n".join(consts) + "\n", encoding="utf-8")
    (pasta / "palco.blood").write_text(PALCO.format(ns=nome, mudo="true" if d.get("sem_texto") else "false"), encoding="utf-8")

    num, mantidas, esperados, itens = [0], [], set(), []
    for c in d["cenas"]:
        corpo = f"namespace bloodshot.{nome}\n" + codigo_cena(c, num, arte_de, alturas, itens)
        arq = f"cena_{c['id']}.blood"; esperados.add(arq)
        fonte = guardado / arq
        if editada(fonte) and c["id"] not in refazer:
            mantidas.append(c["id"])
        else:
            fonte.write_text(SELO + selo(corpo) + "\n" + corpo, encoding="utf-8")
        shutil.copyfile(fonte, pasta / arq)
    for velho in pasta.glob("cena_*.blood"):
        if velho.name not in esperados:
            velho.unlink()

    despacho = []
    for i, c in enumerate(d["cenas"]):
        quando = f"if ns < {ns(c['fim'])}u64 " if i < len(d["cenas"]) - 1 else ""
        abre = "            " + ("" if i == 0 else "} else ") + quando + "{"
        despacho.append(abre)
        despacho.append(f"                cena_{c['id']}(f, mut v, mut stage, bloodshot.secs(ns) - {n(c['ini'])})")
    despacho.append("            }")
    if len(d["cenas"]) == 1:
        despacho = [despacho[1]]
    leg, medir = [], [(c['texto'], 40.0) for c in d['cenas'] if c.get('texto')]
    medir += [(r['texto'], float(r.get('corpo', 22))) for c in d['cenas'] for r in c.get('rotulos', [])]
    if d.get("legenda", True):
        for i, (t, a, b) in enumerate(l for c in d["cenas"] for l in linhas_legenda(c["palavras"])):
            medir.append((t, 26.0))
            leg.append(f'            if ns >= {ns(a)}u64 && ns < {ns(b)}u64 {{ linha(f, mut v, mut stage, "leg{i}", "{txt(t)}", 480.0, 470.0, 26.0, cor(255u8, 255u8, 255u8), 0.72, janela(ns, {ns(a)}u64, {ns(b)}u64)) }}')
    audio = ""
    if d.get("narracao"):
        wav = blood / "target" / f"{nome}-narracao.wav"
        wav.parent.mkdir(exist_ok=True)
        audio_pronto(base / d["narracao"] if not Path(d["narracao"]).is_absolute() else d["narracao"], wav)
        audio = f'bloodshot.AudioClip.single("target/{wav.name}")'
    main_ = MAIN.format(
        ns=nome, titulo=txt(d["nome"]), despacho="\n".join(despacho), legendas="\n".join(leg), fps=int(d.get("fps", 30)),
        batidas="\n".join(f'        seq.seek({ns(c["ini"])}u64)\n        let _ = seq.beat("{c["id"]}")' for c in d["cenas"]),
        fim=ns(d["cenas"][-1]["fim"]), artes=", ".join(f"bloodshot.parse_svg(ARTE_{i})?" for i in range(len(svgs))),
        medidas=", ".join(f'medida("{txt(t)}", {n(k)})' for t, k in dict.fromkeys(medir)), itens=", ".join(itens), audio=audio, cortes=", ".join(f"{ns(c['ini'])}u64" for c in d["cenas"][1:]))
    (pasta / "main.blood").write_text(main_, encoding="utf-8")
    return d, nome, pasta, mantidas


def fotos(d, nome, saida):
    """Folha de imagens nos instantes que importam: 0,7 s depois de cada entrada e o fim de cada cena."""
    fps = int(d.get("fps", 30)); qs = set()
    for c in d["cenas"]:
        dur = c["fim"] - c["ini"]
        ts = {round(min(B.tempo_de(c, o.get("entra", 0)) + 0.7, dur - 0.1), 1) for o in c["objetos"]} | {dur - 0.1}
        qs |= {int((c["ini"] + t) * fps) for t in ts}
    lista = []
    for q in sorted(qs):                          # fotos a menos de 0,4 s uma da outra não dizem nada de novo
        if not lista or q - lista[-1] >= fps * 0.4:
            lista.append(q)
    with tempfile.TemporaryDirectory() as tmp:
        no_motor([f"./target/{nome}", "--size", "960x540", "--scale", "1", "--stills", tmp, "--at", ",".join(f"f{q}" for q in lista)])
        for i, q in enumerate(lista):
            (Path(tmp) / f"f{q}.png").rename(Path(tmp) / f"s{i:03d}.png")
        saida.parent.mkdir(parents=True, exist_ok=True)
        col = 4 if len(lista) > 6 else 3
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{tmp}/s%03d.png", "-vf", f"scale=640:-1,tile={col}x{-(-len(lista) // col)}",
                        "-frames:v", "1", str(saida)], check=True)
    print(f"Folha com {len(lista)} fotos: {saida}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mapa"); ap.add_argument("--render", metavar="MP4"); ap.add_argument("--refazer", nargs="*", default=[])
    ap.add_argument("--fotos", metavar="JPG", help="folha com uma foto logo depois de cada objeto entrar; leva segundos")
    a = ap.parse_args()
    d, nome, pasta, mantidas = montar(a.mapa, a.refazer)
    print(f"Filme {nome}: {len(d['cenas'])} cenas em {pasta}")
    if mantidas:
        print("Mantidas como você editou: " + ", ".join(mantidas))
    cod, out, err = no_motor(["./scripts/bloodshot", "verify", nome])
    linhas = [l for l in (out + err).splitlines() if not l.startswith(("MESA", "TU:", "ok:")) and l.strip()]
    print("\n".join(linhas[-25:]))
    if re.search(r"(dropped|gpu_cap)=[1-9]", out + err):
        print("O motor deixou de desenhar formas. Ou a cena passou do limite (4.096 triângulos ou 64 camadas por quadro: simplifique\n"
              "o desenho que mais se repete e troque círculos pequenos por polígonos), ou uma cena editada pede um objeto que saiu do mapa.")
    if cod or "CLEAN" not in out + err:
        raise SystemExit(1)
    if a.fotos:
        fotos(d, nome, Path(a.fotos).resolve())
    if a.render:
        saida = Path(a.render).resolve(); saida.parent.mkdir(parents=True, exist_ok=True)
        cod, out, err = no_motor([f"./target/{nome}", "--render", saida], timeout=3600)
        print("\n".join(l for l in (out + err).splitlines() if l.startswith("rendered") or "rror" in l and "MESA" not in l and "TU:" not in l))
        if cod or not saida.exists():
            raise SystemExit(1)


if __name__ == "__main__":
    main()
