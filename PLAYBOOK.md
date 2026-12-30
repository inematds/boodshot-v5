# Playbook: da pasta vazia ao vídeo narrado em código

**O que você vai construir:** um caminho que recebe uma narração e devolve um vídeo animado, com uma cena por ideia da fala e uma conferência que acusa objeto sumido.

```text
narração → legenda com tempo → mapa de batidas → desenhos SVG → filme em código → conferência → vídeo
```

**Antes de começar:** Linux, `git`, `curl`, `unzip`, `ffmpeg`, Python 3.10+, conda (ou mamba/micromamba) e 2,5 GB livres. Tudo grátis. Testado em Linux arm64 em 30/12/2026.

## A árvore de pastas

```text
boodshot-v5/
  skill/video-sem-aparecer/SKILL.md   roteiro que a IA segue
  ferramentas/instalar.sh             instala o Bloodshot sem administrador
  ferramentas/batidas.py              legenda da narração → mapa de cenas
  ferramentas/montar.py               mapa + desenhos → filme, um arquivo por cena
  ferramentas/conferir.py             acusa objeto que sumiu do vídeo
  ferramentas/rascunho.py             rascunho por cena para gerador de vídeo pago
  ferramentas/comparar.py             dois vídeos lado a lado, com medidas
  ferramentas/comum.py                peças usadas por todas
  exemplos/ceu-azul/                  exemplo completo: voz, mapa, desenhos e cenas
  testes/test_kit.py                  testes do kit
```

## Passo 1. Baixar e conferir o kit (⚙️)

```bash
git clone https://github.com/inematds/boodshot-v5 && cd boodshot-v5
export KIT=$PWD
python3 -m unittest discover -s testes
```

Confere: a última linha é `OK (skipped=1)`. O teste pulado precisa do Bloodshot.

## Passo 2. Instalar o Bloodshot (⚙️)

```bash
ferramentas/instalar.sh
```

Confere: aparece `CLEAN` e depois `Pronto`. Se você já instalou o kit [Bloodshot na Prática](https://github.com/inematds/boodshot), pule: a pasta é a mesma.

## Passo 3. Fazer o vídeo de exemplo (⚙️)

```bash
cd $KIT/exemplos/ceu-azul
python3 $KIT/ferramentas/montar.py batidas.json --render saida/ceu-azul.mp4
python3 $KIT/ferramentas/conferir.py batidas.json
```

Confere: `CLEAN`, a linha `rendered:` e `RESULTADO: todos os objetos aparecem`. O vídeo tem 23 segundos.

## Passo 4. Ver a conferência pegar um erro (🧠)

Abra `cenas/cena_c01.blood`, apague a linha que tem `"c01/prisma"`, e rode de novo os dois comandos do passo 3.

Confere: `prisma … SUMIU: não está no código da cena`. Para voltar: `python3 $KIT/ferramentas/montar.py batidas.json --refazer c01`.

## Passo 5. Fazer o seu vídeo com a IA (🤖)

Instale a skill (`mkdir -p ~/.claude/skills && cp -r "$KIT/skill/video-sem-aparecer" ~/.claude/skills/`), abra o Claude Code na pasta da sua narração e cole:

```text
Use a skill video-sem-aparecer. O kit está em [pasta do kit]. A narração é narracao.wav e o roteiro é roteiro.txt.
Me mostre a tabela de cenas antes de desenhar, e a folha de imagens antes do vídeo final.
```

Se você ainda não tem a legenda com tempo, o kit estima os tempos com o áudio e o texto: `batidas.py --audio narracao.wav --texto roteiro.txt`. Mais preciso é exportar o `.srt` do seu editor.

## Passo 6. Conferir uma mudança (⚙️)

```bash
python3 $KIT/ferramentas/comparar.py antes.mp4 depois.mp4 --nomes "Antes" "Depois" --saida saida/lado.mp4
```

Confere: `saida/lado.mp4`, `saida/lado.jpg` e a tabela com duração, tempo parado e cortes.

## Como construir do zero, sem baixar

Peça à sua IA, uma peça por vez, e só passe adiante quando o teste da peça rodar:

1. **Mapa:** "Escreva um programa que leia uma legenda com tempo por palavra e divida em cenas, uma por frase, sem buraco entre elas."
2. **Palco:** "Escreva no Bloodshot uma função que desenhe um SVG numa camada própria, com `Stage.tag` para o nome e um parâmetro `oculta` que esconde o objeto pelo número."
3. **Montador:** "Gere um arquivo `.blood` por cena a partir do mapa e nunca sobrescreva uma cena que eu editei."
4. **Conferência:** "Para cada objeto, renderize o mesmo quadro com ele e sem ele. Se a imagem não mudar, acuse. Prove com três defeitos plantados: linha apagada, objeto coberto e objeto fora da tela."
