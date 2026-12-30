#!/usr/bin/env python3
"""Confere se cada objeto do mapa aparece MESMO no vídeo.

  conferir.py batidas.json [--saida conferencia.json]

Para cada objeto, gera a mesma imagem com ele e sem ele. Se as duas saem iguais, o objeto sumiu:
foi esquecido na cena, ficou atrás de outro, saiu da tela ou o motor desistiu de desenhar.
Também roda a verificação do próprio Bloodshot (estalos, texto cortado, som).
"""
import argparse, json, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import batidas as B
from comum import LARG, ALT, ler, nome_blood, no_motor

W, H = 960, 540
MUDA = 14            # diferença de cor (0 a 255) que conta como ponto mudado
MINIMO = 60          # menos de 60 pontos mudados, numa imagem de 960x540: sumiu
FRACO = 0.04         # abaixo de 4%: aparece pouco, olhe (desenho ralo, como setas, fica perto de 6%)


def pixels(png):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(png), "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-"],
                       capture_output=True)
    return r.stdout


def mudou(a, b):
    """Quantos pontos da tela mudam entre as duas imagens."""
    if len(a) != len(b) or not a:
        return 0
    if a == b:
        return 0
    n = 0
    for y in range(H):
        i = y * W * 3
        la, lb = a[i:i + W * 3], b[i:i + W * 3]
        if la != lb:
            for x in range(0, W * 3, 3):
                if max(abs(la[x] - lb[x]), abs(la[x + 1] - lb[x + 1]), abs(la[x + 2] - lb[x + 2])) > MUDA:
                    n += 1
    return n


def instantes(c, o):
    """Dois momentos em que o objeto devia estar bem visível: logo depois de entrar e perto do fim dele."""
    dur = c["fim"] - c["ini"]
    entra = B.tempo_de(c, o.get("entra", 0))
    sai = B.tempo_de(c, o["sai"]) if o.get("sai") is not None else dur
    a = min(entra + 0.6, (entra + sai) / 2)
    b = max(a, sai - 0.15)
    return [a, (a + b) / 2, b]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mapa"); ap.add_argument("--saida")
    a = ap.parse_args()
    d = ler(a.mapa); nome = nome_blood(d["nome"]); fps = int(d.get("fps", 30))
    ultimo = int(d["cenas"][-1]["fim"] * fps) - 1

    cod, out, err = no_motor(["./scripts/bloodshot", "verify", nome])
    motor = next((l for l in (out + err).splitlines() if l.startswith(("CLEAN", "FAILED"))), "não compilou")
    if motor == "não compilou":
        print((out + err)[-1500:]); raise SystemExit(1)

    itens, num = [], 0
    for c in d["cenas"]:
        for o in c["objetos"]:
            num += 1
            qs = sorted({min(ultimo, int((c["ini"] + t) * fps)) for t in instantes(c, o)})
            itens.append({"n": num, "cena": c["id"], "objeto": o["nome"], "quadros": qs})

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)

        def imagens(oculta, quadros):
            pasta = tmp / str(oculta)
            no_motor([f"./target/{nome}", "--size", f"{W}x{H}", "--scale", "1", "--stills", pasta,
                      "--at", ",".join(f"f{q}" for q in quadros), "--set", f"oculta={oculta}"])
            return {q: pixels(pasta / f"f{q}.png") for q in quadros}

        def etiquetas(q):
            _, out, _ = no_motor([f"./target/{nome}", "--dump-layout", f"f{q}", "--json"])
            try:
                return q, {t["name"]: t["view_rect"] for t in json.loads(out)["tags"]}
            except ValueError:
                return q, {}

        todos = sorted({q for i in itens for q in i["quadros"]})
        base = imagens(0, todos)
        with ThreadPoolExecutor(4) as fila:
            tags = dict(fila.map(etiquetas, todos))
            sem = list(fila.map(lambda i: imagens(i["n"], i["quadros"]), itens))
        for i, s in zip(itens, sem):
            pontos, tinta, na_tela, achou = 0, 0.0, 0.0, False
            for q in i["quadros"]:
                r = tags[q].get(i["cena"] + "/" + i["objeto"])
                if not r or r["w"] * r["h"] <= 0:
                    continue
                vw = max(0, min(LARG, r["x"] + r["w"]) - max(0, r["x"])); vh = max(0, min(ALT, r["y"] + r["h"]) - max(0, r["y"]))
                m = mudou(base[q], s[q])
                pontos, tinta, achou = max(pontos, m), max(tinta, m / max(vw * vh, 1)), True
                na_tela = max(na_tela, vw * vh / (r["w"] * r["h"]))
            i["tinta"], i["na_tela"] = round(tinta, 3), round(na_tela, 2)
            i["situacao"] = ("SUMIU: não está no código da cena" if not achou else
                             "SUMIU: está no código, mas não muda a imagem" if pontos < MINIMO else
                             "OLHE: aparece pouco" if tinta < FRACO else
                             "OLHE: boa parte fora da tela" if na_tela < 0.5 else "ok")
    for i in itens:
        print(f'{i["cena"]}  {i["objeto"]:<22} {i["tinta"]*100:5.0f}% de tinta  {i["na_tela"]*100:4.0f}% na tela  {i["situacao"]}')
    sumiram = [i for i in itens if i["situacao"].startswith("SUMIU")]
    limpo = motor.startswith("CLEAN")
    print(f"\nBloodshot: {motor}")
    print("RESULTADO: " + (f"{len(sumiram)} objeto(s) sumido(s)" if sumiram else "todos os objetos aparecem")
          + ("" if limpo else " · o Bloodshot achou defeitos"))
    if a.saida:
        Path(a.saida).write_text(json.dumps({"motor": motor, "itens": itens}, ensure_ascii=False, indent=1), encoding="utf-8")
    raise SystemExit(1 if sumiram or not limpo else 0)


if __name__ == "__main__":
    main()
