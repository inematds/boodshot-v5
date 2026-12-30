#!/usr/bin/env python3
"""Põe dois vídeos lado a lado e mede o que dá para medir sem opinião.

  comparar.py sem.mp4 com.mp4 --nomes "Sem Bloodshot" "Com Bloodshot" --saida lado.mp4

Grava também lado.json (duração, tempo parado, cortes, tamanho) e lado.jpg (folha com 6 momentos).
Qual ficou mais bonito quem decide é você: a ferramenta não dá nota.
"""
import argparse, json, re, subprocess
from pathlib import Path
from comum import duracao, pare


def ff(args):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-y", *map(str, args)], capture_output=True, text=True)
    if r.returncode:
        pare(r.stderr[-600:])
    return r.stderr


def mede(v):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,avg_frame_rate",
                        "-of", "json", str(v)], capture_output=True, text=True)
    s = json.loads(r.stdout)["streams"][0]
    a, b = s["avg_frame_rate"].split("/")
    som = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", str(v)],
                         capture_output=True, text=True).stdout.strip()
    log = ff(["-i", v, "-vf", "scale=480:-2,freezedetect=n=-55dB:d=0.7,select='gt(scene,0.3)',showinfo", "-an", "-f", "null", "-"])
    parado = sum(float(x) for x in re.findall(r"freeze_duration: ([\d.]+)", log))
    return {"arquivo": Path(v).name, "segundos": round(duracao(v), 2), "tamanho": f'{s["width"]}x{s["height"]}',
            "quadros_por_segundo": round(int(a) / max(int(b), 1), 2), "tem_som": bool(som),
            "segundos_parados": round(parado, 1), "cortes": len(re.findall(r"Parsed_showinfo.* n: *\d+", log)),
            "MB": round(Path(v).stat().st_size / 1e6, 1)}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("a"); ap.add_argument("b"); ap.add_argument("--nomes", nargs=2, default=["A", "B"])
    ap.add_argument("--saida", default="lado.mp4")
    x = ap.parse_args()
    out = Path(x.saida); out.parent.mkdir(parents=True, exist_ok=True)
    tag = [n.replace("\\", "").replace("'", "").replace(":", "\\:").replace("%", "") for n in x.nomes]
    lado = lambda i: (f"[{i}:v]fps=30,scale=960:540:force_original_aspect_ratio=decrease,pad=960:540:(ow-iw)/2:(oh-ih)/2,setsar=1,"
                      f"pad=960:620:0:80:0x0c0c10,drawtext=text='{tag[i]}':fontsize=38:fontcolor=0xFACC15:x=(w-text_w)/2:y=22[v{i}]")
    som = "0:a?" if mede(x.a)["tem_som"] else "1:a?"
    ff(["-i", x.a, "-i", x.b, "-filter_complex", f"{lado(0)};{lado(1)};[v0][v1]hstack=shortest=0[v]", "-map", "[v]", "-map", som,
        "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", out])
    ff(["-i", out, "-vf", f"fps=6/{duracao(out):.3f},scale=1280:-2,tile=2x3", "-frames:v", "1", out.with_suffix(".jpg")])
    dados = {x.nomes[0]: mede(x.a), x.nomes[1]: mede(x.b)}
    out.with_suffix(".json").write_text(json.dumps(dados, ensure_ascii=False, indent=1), encoding="utf-8")
    chaves = [k for k in dados[x.nomes[0]] if k != "arquivo"]
    print(f'{"":<22}{x.nomes[0]:>18}{x.nomes[1]:>18}')
    for k in chaves:
        print(f'{k.replace("_", " "):<22}{str(dados[x.nomes[0]][k]):>18}{str(dados[x.nomes[1]][k]):>18}')
    print(f"\nVídeo: {out} · folha: {out.with_suffix('.jpg')}")


if __name__ == "__main__":
    main()
