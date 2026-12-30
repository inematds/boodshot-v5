"""Peças usadas por todas as ferramentas do kit. Só biblioteca padrão do Python (3.10+) e ffmpeg."""
import json, os, re, subprocess, sys
from pathlib import Path

LARG, ALT = 960.0, 540.0          # o Bloodshot mede a tela em pontos: 960x540 vira 1920x1080
PADRAO = Path.home() / ".local/share/filme-3d-em-codigo"


def pare(msg):
    print("ERRO: " + msg, file=sys.stderr)
    raise SystemExit(2)


def pasta_motor():
    """Pasta do instalador (a que tem ambiente.sh) ou um clone do Bloodshot, pela variável MOTOR."""
    p = Path(os.environ.get("MOTOR", PADRAO)).expanduser().resolve()
    if (p / "bloodshot/scripts/bloodshot").exists():
        return p, p / "bloodshot"
    if (p / "scripts/bloodshot").exists():
        return None, p
    pare(f"não achei o Bloodshot em {p}. Rode ferramentas/instalar.sh ou aponte a pasta com MOTOR=/caminho")


def no_motor(cmd, timeout=900):
    """Roda um comando dentro da pasta do Bloodshot, com o ambiente ligado. Devolve (código, saída, erro)."""
    raiz, blood = pasta_motor()
    if raiz and (raiz / "ambiente.sh").exists():
        cmd = ["bash", "-c", 'set +u; . "$0" && exec "$@"', str(raiz / "ambiente.sh"), *map(str, cmd)]
    r = subprocess.run(list(map(str, cmd)), cwd=blood, capture_output=True, text=True, timeout=timeout)
    return r.returncode, r.stdout, r.stderr


def nome_blood(nome):
    n = re.sub(r"[^a-z0-9]+", "_", nome.lower()).strip("_")
    return n if n and n[0].isalpha() else "filme_" + n


def ler(caminho):
    p = Path(caminho)
    if not p.exists():
        pare(f"arquivo não existe: {p}")
    return json.loads(p.read_text(encoding="utf-8"))


def duracao(arquivo):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(arquivo)],
                       capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        pare(f"não consegui medir a duração de {arquivo}")
