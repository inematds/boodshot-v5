# Video Without Your Face

[![Video Without Your Face](guia/assets/banner-en.jpg)](https://inematds.github.io/boodshot-v5/guia/en/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## What it is

**Video Without Your Face** is a free kit for anyone who wants to make animated videos without showing their face. You provide your narration. Your AI splits the speech into scenes, draws each object and writes the film as code, in Bloodshot, a new and free film studio. The kit also checks whether any object has disappeared from the video. You need a Linux computer and Claude Code or Codex. It should work on a Mac with an Apple chip, but we haven't tested it.

## 📖 User guide

Full guide: **https://inematds.github.io/boodshot-v5/guia/en/** · Build from scratch: **[PLAYBOOK.en.md](PLAYBOOK.en.md)**

## Ask your AI

Open Claude Code or Codex in a folder with your narration and paste:

```text
I want to make an animated video, without appearing in it, from my narration. Use the kit https://github.com/inematds/boodshot-v5.
First read the README and the skill in skill/video-sem-aparecer/SKILL.md and explain to me, in plain language, what the kit does and what it doesn't promise. Don't install anything before I say yes.
Then ask me which file is the narration, whether I have its text, whether I have timed subtitles and what style I want, one question at a time.
Before drawing, show me the table of scenes. Before the final video, show me the image sheet. Only make the whole video after I say yes.
```

## How much it costs

The guide, the kit and Bloodshot are free. The video is produced on your computer, with no per-video charge. You need to already have a Claude Code or Codex subscription: the conversation uses up your plan's usage limit. Check the price on the official website. You record the narration or make it in another program. A paid video generator is optional, and the kit doesn't call any.

## What's in the kit

This kit is for turning a narration into an animated video without appearing in it. For that, you get:

- **[Guiding skill](skill/video-sem-aparecer/SKILL.md)**: the script your AI follows, from narration to finished video.
- **[Beat map](ferramentas/batidas.py)**: splits the speech into scenes and makes each object enter on the right word.
- **[Assembler](ferramentas/montar.py)**: joins the map and the drawings into a film with one file per scene, and leaves alone any scene you have edited.
- **[Check](ferramentas/conferir.py)**: generates each image with and without each object and flags whatever went missing.
- **[Draft for paid generators](ferramentas/rascunho.py)**: separates each scene into a video without text, with the prompt ready to paste.
- **[Comparer](ferramentas/comparar.py)**: puts two videos side by side and measures duration, still time and cuts.
- **[Linux installer](ferramentas/instalar.sh)**: puts Bloodshot in a single folder, without an administrator password.
- **[Complete example](exemplos/ceu-azul)**: "why the sky is blue", with voice, map, 20 drawings and scenes ([video](prova/ceu-azul.mp4), 23 s).
- **[Playbook](PLAYBOOK.en.md)** and **[tests](testes/test_kit.py)**: how to build everything from scratch and check it.

## The test: with and without Bloodshot

We gave the same request and the same narration, "why ice floats", to two new Claude Code sessions. One used this kit. The other did it however it wanted, without Bloodshot. [See the two side by side](prova/gelo-lado-a-lado.mp4).

| | Without Bloodshot | With Bloodshot and the kit |
|---|---|---|
| How it was done | web page recorded as video | scenes as code in Bloodshot |
| AI working time | about 20 min | about 24 min |
| Full videos generated until it was good | 4 | 3 |
| Blocking errors | 0 | 3 |

Both came out ready to show. In our opinion, the one without Bloodshot looked a bit nicer: better lettering and little faces on the objects. What Bloodshot and the kit brought was organization: one file per scene and the check that flags missing objects. It was a single topic, once each way, and we fixed 14 points in the kit afterwards. It doesn't count as a rule. Data: [prova/teste-gelo.json](prova/teste-gelo.json).

## The tools around Blood

Checked on each project's pages on December 30, 2026. The numbers are the authors', except where it says we tested.

| Project | What it's for | What to know first |
|---|---|---|
| [Blood](https://github.com/anomalyco/blood) | programming language from the OpenCode team, designed for AI to write and check quickly | very new; it will change without keeping what already exists |
| [Bloodshot](https://github.com/anomalyco/bloodshot) | film studio in code: 2D, 3D, physics, editing and sound | tested here; no buttons; Windows is experimental; doesn't make voice |
| [Blood Browser](https://github.com/context-dot-dev/blood-browser) | headless browser, 26 MB, for AI to read pages and take screenshots of them | tested here on one page; 3.8 times faster than Chromium when reading 933 lightweight pages, according to the authors; the advantage drops on heavy sites |
| [Retina](https://github.com/BenGFly/retina) | generates realistic 3D images on the graphics card | the author warns that it doesn't replace Blender's engine; requires a card with ray tracing |
| [llama.blood](https://github.com/Heman10x-NGU/llama.blood) | runs AI models on your computer, with several agents splitting the same text | Mac with an Apple chip or NVIDIA card on regular Linux and Windows; we haven't tested it |
| Paid video generators (Higgsfield, Kling and others) | give a finished scene a cinema or anime look; they are not made in Blood | they charge credits per attempt; we haven't tested them with this kit |

---

## Technical installation

Prerequisites on Linux: `git`, `curl`, `unzip`, `ffmpeg`, Python 3.10 or newer and conda, mamba or micromamba. Tested on Linux arm64. On Linux x86_64 the installer uses the equivalent packages, but this hasn't been tested. On a Mac with an Apple chip, install Bloodshot from source, as the [official page](https://github.com/anomalyco/bloodshot/blob/dev/docs/setup.md) instructs, and point to the folder with `export MOTOR=/caminho/do/bloodshot`; also not tested by us.

```bash
git clone https://github.com/inematds/boodshot-v5 && cd boodshot-v5 && export KIT=$PWD
python3 -m unittest discover -s testes      # testes do kit, sem o Bloodshot
ferramentas/instalar.sh                     # cerca de 2,5 GB em ~/.local/share/filme-3d-em-codigo

# o exemplo completo
cd exemplos/ceu-azul
python3 $KIT/ferramentas/montar.py batidas.json --fotos saida/folha.jpg
python3 $KIT/ferramentas/conferir.py batidas.json
python3 $KIT/ferramentas/montar.py batidas.json --render saida/ceu-azul.mp4
```

To use the skill in Claude Code: `mkdir -p ~/.claude/skills && cp -r "$KIT/skill/video-sem-aparecer" ~/.claude/skills/`. The Bloodshot folder is the same as the one in the [Bloodshot na Prática](https://github.com/inematds/boodshot) kit: if you've already installed one, you don't install it again. To uninstall, delete the installer's folder.

The timed subtitles can come from your editor (`.srt`), from YouTube (`.vtt`) or from Whisper with per-word timing (`.json`, the most accurate). Without subtitles, the audio and the text are enough: `batidas.py --audio narracao.wav --texto roteiro.txt` estimates the timings from the pauses. Measured on two narrations: median error of 0.2 s per word and maximum of 2.4 s.

`ffmpeg` reads and writes audio and video. conda downloads the compiler and Bloodshot's libraries without touching your system.

## The process, from start to finish

1. 🧠 You provide the narration, the script and the style.
2. ⚙️ `batidas.py` splits the speech into scenes.
3. 🤖 The AI fills in the objects for each scene and shows the table; 🧠 you approve.
4. 🤖 The AI draws one SVG per object.
5. ⚙️ `montar.py --fotos` assembles the film and generates the image sheet; ⚙️ `conferir.py` flags missing objects.
6. 🧠 You say what to change, until you approve.
7. ⚙️ `montar.py --render` generates the video; 🧠 you watch and listen before publishing.
8. Optional: ⚙️ `rascunho.py` prepares each scene for a paid video generator.

## Known issues

- **`dropped` or `gpu_cap` during the check**: the scene went over 4,096 triangles or 64 layers per frame. Simplify the drawing that repeats the most.
- **`MESA: error` and `TU: error` messages on Linux**: they showed up here, and the image came out normal.
- **Bloodshot and Blood change fast**: the installer pins the tested version. For another one, use `BLOODSHOT_REF=<commit>`.

[MIT](LICENSE) license. Third-party notices in [AVISOS.md](AVISOS.md). What we haven't tested is in [LIMITES.md](LIMITES.md).
