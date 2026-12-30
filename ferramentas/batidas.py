#!/usr/bin/env python3
"""Mapa de batidas: transforma a legenda da narração na lista de cenas do vídeo.

  batidas.py narracao.srt --audio narracao.wav --nome ceu-azul --saida batidas.json
  batidas.py palavras.json --audio narracao.wav --texto roteiro.txt      usa as SUAS palavras com os tempos da voz
  batidas.py --conferir batidas.json

A legenda pode ser .srt, .vtt ou o .json do Whisper com tempo por palavra (o melhor).
Cada cena cobre uma ideia da fala. Depois a sua IA preenche "objetos" em cada cena.
"""
import argparse, difflib, json, re
from pathlib import Path
from comum import LARG, ALT, duracao, ler, pare

MIN_CENA, MAX_CENA = 2.0, 9.0


def seg(t):
    p = t.replace(",", ".").split(":")
    return sum(float(x) * 60 ** i for i, x in enumerate(reversed(p)))


def palavras(caminho):
    """Lista de [palavra, início, fim]. Sem tempo por palavra, divide o tempo da frase pelas letras."""
    p = Path(caminho)
    txt = p.read_text(encoding="utf-8-sig")
    out = []
    if p.suffix == ".json":
        d = json.loads(txt)
        segs = d.get("segments", d) if isinstance(d, dict) else d
        for s in segs:
            ws = s.get("words")
            if ws:
                out += [[(w.get("word") or w.get("text") or "").strip(), float(w["start"]), float(w["end"])] for w in ws]
            elif "word" in s:
                out.append([s["word"].strip(), float(s["start"]), float(s["end"])])
            else:
                out += divide(s["text"], float(s["start"]), float(s["end"]))
    else:
        for bloco in re.split(r"\n\s*\n", txt.replace("\r", "")):
            m = re.search(r"([\d:.,]+)\s*-->\s*([\d:.,]+)[^\n]*\n(.+)", bloco, re.S)
            if m:
                out += divide(re.sub(r"<[^>]+>", "", m[3]), seg(m[1]), seg(m[2]))
    out = [w for w in out if w[0]]
    if not out:
        pare(f"não achei fala em {caminho}")
    return out


def divide(texto, a, b):
    ps = texto.split()
    total = sum(len(p) + 1 for p in ps) or 1
    out, t = [], a
    for p in ps:
        d = (b - a) * (len(p) + 1) / total
        out.append([p, round(t, 3), round(t + d, 3)])
        t += d
    return out


def com_roteiro(ws, texto):
    """Troca o que o Whisper ouviu pelo que está no roteiro, mantendo o tempo de cada palavra."""
    limpa = lambda x: re.sub(r"[^\w]", "", x.lower())
    certo = texto.split()
    out = []
    for op, a0, a1, b0, b1 in difflib.SequenceMatcher(None, [limpa(w[0]) for w in ws], [limpa(w) for w in certo],
                                                      autojunk=False).get_opcodes():
        if op == "equal" or (op == "replace" and a1 - a0 == b1 - b0):
            out += [[certo[b0 + i], ws[a0 + i][1], ws[a0 + i][2]] for i in range(b1 - b0)]
        elif op == "replace":
            out += divide(" ".join(certo[b0:b1]), ws[a0][1], ws[a1 - 1][2])
        elif op == "insert":                       # palavra do roteiro que não foi ouvida: gruda no vizinho
            t = out[-1][2] if out else (ws[0][1] if ws else 0.0)
            out += [[w, t, t] for w in certo[b0:b1]]
        else:
            print("AVISO: a voz diz, mas o roteiro não tem: " + " ".join(w[0] for w in ws[a0:a1]))
    return out


def frases(ws):
    out, atual = [], []
    for w in ws:
        atual.append(w)
        if re.search(r"[.!?…]$", w[0]):
            out.append(atual); atual = []
    if atual:
        out.append(atual)
    return out


def agrupa(fs):
    """Junta frase curta com a seguinte; cena longa vira duas na vírgula mais perto do meio."""
    cenas = []
    for f in fs:
        if cenas and cenas[-1][-1][2] - cenas[-1][0][1] < MIN_CENA:
            cenas[-1] = cenas[-1] + f
        else:
            cenas.append(list(f))
    if len(cenas) > 1 and cenas[-1][-1][2] - cenas[-1][0][1] < MIN_CENA:
        fim = cenas.pop(); cenas[-1] += fim
    out = []
    for c in cenas:
        if c[-1][2] - c[0][1] > MAX_CENA:
            meio = (c[0][1] + c[-1][2]) / 2
            cortes = [i for i, w in enumerate(c[:-1]) if re.search(r"[,;:.!?]$", w[0])]
            if cortes:
                k = min(cortes, key=lambda i: abs(c[i][2] - meio)) + 1
                out += [c[:k], c[k:]]
                continue
        out.append(c)
    return out


def monta(ws, audio, nome, cauda=0.8):
    cs = agrupa(frases(ws))
    fim_total = (duracao(audio) if audio else ws[-1][2]) + cauda
    cenas, ini = [], 0.0
    for i, c in enumerate(cs):
        fim = fim_total if i == len(cs) - 1 else round((c[-1][2] + cs[i + 1][0][1]) / 2, 3)
        cenas.append({"id": f"c{i+1:02d}", "ini": round(ini, 3), "fim": round(fim, 3),
                      "fala": " ".join(w[0] for w in c), "fundo": ["#0b1d3a", "#1d4e89"],
                      "texto": "", "rotulos": [], "objetos": [], "palavras": c})
        ini = fim
    return {"nome": nome, "narracao": str(audio or ""), "fps": 30, "legenda": True, "cenas": cenas}


def tempo_de(cena, quando):
    """Segundos DENTRO da cena. Aceita número, a palavra falada ou "palavra#2" (a segunda vez que ela é dita)."""
    if isinstance(quando, (int, float)):
        return float(quando)
    limpa = lambda s: re.sub(r"[^\w]", "", s.lower())
    alvo, _, vez = str(quando).partition("#")
    achadas = [w for w in cena.get("palavras", []) if limpa(w[0]) == limpa(alvo)]
    i = int(vez) - 1 if vez.isdigit() else 0
    if 0 <= i < len(achadas):
        return round(max(0.0, achadas[i][1] - cena["ini"]), 3)
    pare(f'cena {cena["id"]}: a palavra "{quando}" não está na fala: {cena["fala"]}')


def conferir(d, base):
    """Devolve a lista de problemas do mapa, antes de gastar tempo compilando."""
    ruins, antes = [], 0.0
    vistos = set()
    for c in d["cenas"]:
        i = c["id"]
        if abs(c["ini"] - antes) > 0.002:
            ruins.append(f"{i}: começa em {c['ini']} s, mas a anterior terminou em {antes} s")
        antes = c["fim"]
        dur = c["fim"] - c["ini"]
        if dur < 1.0:
            ruins.append(f"{i}: só {dur:.1f} s de cena")
        if not c["objetos"]:
            ruins.append(f"{i}: nenhum objeto na cena")
        for o in c["objetos"]:
            n = f"{i}/{o.get('nome', '?')}"
            if n in vistos:
                ruins.append(f"{n}: nome repetido na mesma cena")
            vistos.add(n)
            for k in ("nome", "svg", "x", "y", "w"):
                if k not in o:
                    ruins.append(f"{n}: falta o campo {k}")
            if "svg" in o and not (base / o["svg"]).exists():
                ruins.append(f"{n}: o desenho {o['svg']} não existe")
            e = tempo_de(c, o.get("entra", 0))
            if not 0 <= e < dur - 0.3:
                ruins.append(f"{n}: entra em {e} s numa cena de {dur:.1f} s")
            anda = o.get("anda") or {}
            dentro = lambda x, y: x < LARG and y < ALT and x + o["w"] > 0
            if {"x", "y", "w"} <= o.keys() and not (dentro(o["x"], o["y"]) or
                                                    dentro(o["x"] + anda.get("x", 0), o["y"] + anda.get("y", 0))
                                                    or (o["x"] < 0 < o["x"] + anda.get("x", 0))):
                ruins.append(f"{n}: está fora da tela (a tela vai de 0 a 960 e de 0 a 540)")
    return ruins


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("legenda", nargs="?"); ap.add_argument("--audio"); ap.add_argument("--nome", default="meu-video")
    ap.add_argument("--saida", default="batidas.json"); ap.add_argument("--texto", help="roteiro em .txt"); ap.add_argument("--conferir", metavar="JSON")
    a = ap.parse_args()
    if a.conferir:
        d = ler(a.conferir)
        ruins = conferir(d, Path(a.conferir).resolve().parent)
        print("\n".join("- " + r for r in ruins) or f"MAPA OK: {len(d['cenas'])} cenas, {d['cenas'][-1]['fim']:.1f} s")
        raise SystemExit(1 if ruins else 0)
    if not a.legenda:
        ap.error("passe a legenda da narração ou --conferir")
    if Path(a.saida).exists():
        pare(f"{a.saida} já existe; apague ou use outro --saida para não perder o que foi preenchido")
    ws = palavras(a.legenda)
    if a.texto:
        ws = com_roteiro(ws, Path(a.texto).read_text(encoding="utf-8"))
    d = monta(ws, a.audio, a.nome)
    Path(a.saida).write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    for c in d["cenas"]:
        print(f'{c["id"]}  {c["ini"]:6.2f} a {c["fim"]:6.2f} s  {c["fala"]}')
    print(f"\nGravado em {a.saida}. Agora preencha os objetos de cada cena e rode --conferir.")


if __name__ == "__main__":
    main()
