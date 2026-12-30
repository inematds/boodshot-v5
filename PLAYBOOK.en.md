# Playbook: from an empty folder to a narrated video built with code

**What you will build:** a pipeline that takes a narration and returns an animated video, with one scene for each idea in the speech and a check that flags missing objects.

```text
narration → timed captions → beat map → SVG drawings → film in code → check → video
```

**Before you start:** Linux, `git`, `curl`, `unzip`, `ffmpeg`, Python 3.10+, conda (or mamba/micromamba) and 2.5 GB free. All free of charge. Tested on Linux arm64 on 30/12/2026.

## The folder tree

```text
boodshot-v5/
  skill/video-sem-aparecer/SKILL.md   script the AI follows
  ferramentas/instalar.sh             installs Bloodshot without administrator rights
  ferramentas/batidas.py              narration captions → scene map
  ferramentas/montar.py               map + drawings → film, one file per scene
  ferramentas/conferir.py             flags objects that disappeared from the video
  ferramentas/rascunho.py             per-scene draft for a paid video generator
  ferramentas/comparar.py             two videos side by side, with measurements
  ferramentas/comum.py                parts used by all of them
  exemplos/ceu-azul/                  complete example: voice, map, drawings and scenes
  testes/test_kit.py                  kit tests
```

## Step 1. Download and check the kit (⚙️)

```bash
git clone https://github.com/inematds/boodshot-v5 && cd boodshot-v5
export KIT=$PWD
python3 -m unittest discover -s testes
```

Check: the last line is `OK (skipped=1)`. The skipped test needs Bloodshot.

## Step 2. Install Bloodshot (⚙️)

```bash
ferramentas/instalar.sh
```

Check: `CLEAN` appears, followed by `Pronto`. If you have already installed the [Bloodshot in Practice](https://github.com/inematds/boodshot) kit, skip this step: the folder is the same.

## Step 3. Make the example video (⚙️)

```bash
cd $KIT/exemplos/ceu-azul
python3 $KIT/ferramentas/montar.py batidas.json --render saida/ceu-azul.mp4
python3 $KIT/ferramentas/conferir.py batidas.json
```

Check: `CLEAN`, the `rendered:` line and `RESULTADO: todos os objetos aparecem`. The video is 23 seconds long.

## Step 4. Watch the check catch an error (🧠)

Open `cenas/cena_c01.blood`, delete the line containing `"c01/prisma"`, and run the two commands from step 3 again.

Check: `prisma … SUMIU: não está no código da cena`. To restore it: `python3 $KIT/ferramentas/montar.py batidas.json --refazer c01`.

## Step 5. Make your own video with AI (🤖)

Install the skill (`mkdir -p ~/.claude/skills && cp -r "$KIT/skill/video-sem-aparecer" ~/.claude/skills/`), open Claude Code in your narration's folder and paste:

```text
Use the video-sem-aparecer skill. The kit is in [kit folder]. The narration is narracao.wav and the script is roteiro.txt.
Show me the scene table before drawing, and the image sheet before the final video.
```

If you don't have timed captions yet, the kit estimates the timing from the audio and the text: `batidas.py --audio narracao.wav --texto roteiro.txt`. Exporting the `.srt` from your editor is more accurate.

## Step 6. Check a change (⚙️)

```bash
python3 $KIT/ferramentas/comparar.py antes.mp4 depois.mp4 --nomes "Before" "After" --saida saida/lado.mp4
```

Check: `saida/lado.mp4`, `saida/lado.jpg` and the table with duration, idle time and cuts.

## How to build it from scratch, without downloading

Ask your AI, one part at a time, and only move on when that part's test runs:

1. **Map:** "Write a program that reads captions with word-level timing and splits them into scenes, one per sentence, with no gaps between them."
2. **Stage:** "Write a function in Bloodshot that draws an SVG on its own layer, with `Stage.tag` for the name and an `oculta` parameter that hides the object by its number."
3. **Assembler:** "Generate one `.blood` file per scene from the map and never overwrite a scene I have edited."
4. **Check:** "For each object, render the same frame with it and without it. If the image doesn't change, flag it. Prove it with three planted defects: a deleted line, a covered object and an off-screen object."
