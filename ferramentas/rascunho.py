#!/usr/bin/env python3
"""Rascunho para gerador de vídeo pago: acerte câmera, ordem e tempo de graça, antes de gastar crédito.

  rascunho.py batidas.json --saida rascunho/

Cria, por cena, um MP4 leve sem som e sem legenda e as imagens de começo, meio e fim. Cria também PEDIDOS.md,
com um pedido por cena para colar no gerador que você já usa. O kit não chama nenhum serviço pago.
"""
import argparse, copy, json, re, shutil, subprocess, tempfile
from pathlib import Path
from comum import duracao, ler, nome_blood, no_motor, pare
import montar as M


def texto_direto(codigo):
    """Nome da chamada que escreve na tela sem passar por linha(...), ou None. Comentário e texto entre aspas não contam."""
    limpo = re.sub(r'"(?:\\.|[^"\\])*"|//[^\n]*|/\*.*?\*/', " ", codigo, flags=re.S)
    m = re.search(r"\b(type_line|draw_text\w*|animated_text\w*|draw_masked_rise|draw_slot_roll)\s*\(", limpo)
    return m[1] if m else None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mapa"); ap.add_argument("--saida", default="rascunho")
    ap.add_argument("--estilo", default="descreva aqui o estilo final (ex.: anime de TV, traço limpo, luz de neon)")
    a = ap.parse_args()
    d = ler(a.mapa); base = Path(a.mapa).resolve().parent
    out = Path(a.saida).resolve(); out.mkdir(parents=True, exist_ok=True)
    # Mesmo filme, com outro nome, sem som e sem legenda: texto queimado atrapalha o gerador.
    r = copy.deepcopy(d); r["nome"] = d["nome"] + "-rascunho"; r["legenda"] = False; r["narracao"] = ""
    r["sem_texto"] = True                          # vale também para as cenas que você editou
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for s in {o["svg"] for c in d["cenas"] for o in c["objetos"]}:
            (tmp / s).parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(base / s, tmp / s)
        (tmp / "cenas").mkdir()
        velho, novo = f"namespace bloodshot.{nome_blood(d['nome'])}\n", f"namespace bloodshot.{nome_blood(r['nome'])}\n"
        for c in d["cenas"]:                       # leva junto as cenas que você editou
            f = base / "cenas" / f"cena_{c['id']}.blood"
            if M.editada(f):
                solto = texto_direto(f.read_text(encoding="utf-8"))
                if solto:
                    pare(f"{f.name} escreve texto direto com {solto}. Troque por linha(...), que o rascunho sabe desligar")
                (tmp / "cenas" / f.name).write_text(f.read_text(encoding="utf-8").replace(velho, novo), encoding="utf-8")
        (tmp / "batidas.json").write_text(json.dumps(r, ensure_ascii=False), encoding="utf-8")
        _, nome, _, _ = M.montar(tmp / "batidas.json")
    cod, o, e = no_motor(["./scripts/bloodshot", "verify", nome])
    if "CLEAN" not in o + e:
        pare((o + e)[-800:])
    filme = out / "filme-sem-texto.mp4"
    no_motor([f"./target/{nome}", "--render", filme, "--size", "960x540", "--scale", "1"])
    if not filme.exists():
        pare("o render do rascunho falhou")
    linhas = ["# Pedidos por cena", "", "Anexe o MP4 da cena como referência de movimento e a imagem do começo como primeiro quadro.",
              "Gere UMA cena, veja, e só então gere as outras.", ""]
    for c in d["cenas"]:
        i, dur = c["id"], c["fim"] - c["ini"]
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(c["ini"]), "-i", str(filme), "-t", f"{dur:.3f}", "-an", "-crf", "18",
                        str(out / f"{i}.mp4")], check=True)
        real = duracao(out / f"{i}.mp4")
        for q, t in (("comeco", min(0.7, real / 3)), ("meio", real / 2), ("fim", max(0, real - 0.15))):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", str(out / f"{i}.mp4"), "-frames:v", "1",
                            str(out / f"{i}-{q}.png")], check=True)
        coisas = ", ".join(x["nome"] for x in c["objetos"])
        linhas += [f"## {i} · {dur:.1f} s", "", "```text",
                   f"Refaça esta cena no estilo: {a.estilo}.",
                   "Mantenha igual ao vídeo de referência: a posição de cada coisa, a direção do movimento, a câmera e o tempo.",
                   f"Na cena aparecem: {coisas}. Não acrescente personagem, objeto nem texto.",
                   f"O que está sendo contado: {c['fala']}", f"Duração: {dur:.1f} segundos.", "```", ""]
    (out / "PEDIDOS.md").write_text("\n".join(linhas), encoding="utf-8")
    print(f"{len(d['cenas'])} cenas em {out}. Abra PEDIDOS.md.")


if __name__ == "__main__":
    main()
