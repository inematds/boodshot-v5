# Video Sin Aparecer

[![Video Sin Aparecer](guia/assets/banner-es.jpg)](https://inematds.github.io/boodshot-v5/guia/es/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## Qué es

**Video Sin Aparecer** es un kit gratis para quien quiere hacer videos animados y no quiere mostrar la cara. Tú entregas tu narración. Tu IA divide el texto hablado en escenas, dibuja cada objeto y escribe la película en código, en Bloodshot, un estudio de cine nuevo y gratuito. El kit también revisa si algún objeto desapareció del video. Necesitas una computadora con Linux y Claude Code o Codex. En Mac con chip Apple debería funcionar, pero no lo probamos.

## 📖 Guía de uso

Guía completa: **https://inematds.github.io/boodshot-v5/guia/es/** · Construir desde cero: **[PLAYBOOK.es.md](PLAYBOOK.es.md)**

## Pídeselo a tu IA

Abre Claude Code o Codex en una carpeta con tu narración y pega:

```text
Quiero hacer un video animado, sin aparecer, a partir de mi narración. Usa el kit https://github.com/inematds/boodshot-v5.
Primero lee el README y la skill en skill/video-sem-aparecer/SKILL.md y explícame, en lenguaje sencillo, qué hace el kit y qué no promete. No instales nada antes de que yo diga que sí.
Después pregúntame cuál es el archivo de la narración, si tengo su texto, si tengo subtítulos con tiempos y qué estilo quiero, una pregunta a la vez.
Antes de dibujar, muéstrame la tabla de las escenas. Antes del video final, muéstrame la hoja de imágenes. Haz el video completo solo después de que yo diga que sí.
```

## Cuánto cuesta

La guía, el kit y Bloodshot son gratis. El video sale de tu computadora, sin cobro por video. Necesitas tener ya una suscripción a Claude Code o Codex: la conversación consume el límite de uso de tu plan. Consulta el precio en el sitio oficial. La narración la grabas o la haces en otro programa. Un generador de video de pago es opcional, y el kit no llama a ninguno.

## Qué incluye el kit

Este kit sirve para que transformes una narración en un video animado sin aparecer. Para eso, recibes:

- **[Skill de conducción](skill/video-sem-aparecer/SKILL.md)**: el guion que sigue tu IA, desde la narración hasta el video terminado.
- **[Mapa de tiempos](ferramentas/batidas.py)**: divide el texto hablado en escenas y hace que cada objeto entre en la palabra correcta.
- **[Montador](ferramentas/montar.py)**: une el mapa y los dibujos en una película con un archivo por escena, y no toca la escena que editaste.
- **[Verificación](ferramentas/conferir.py)**: genera cada imagen con y sin cada objeto y señala lo que desapareció.
- **[Borrador para generador de pago](ferramentas/rascunho.py)**: separa cada escena en un video sin texto, con el pedido listo para pegar.
- **[Comparador](ferramentas/comparar.py)**: pone dos videos lado a lado y mide duración, tiempo detenido y cortes.
- **[Instalador para Linux](ferramentas/instalar.sh)**: instala Bloodshot en una sola carpeta, sin contraseña de administrador.
- **[Ejemplo completo](exemplos/ceu-azul)**: "por qué el cielo es azul", con voz, mapa, 20 dibujos y escenas ([video](prova/ceu-azul.mp4), 23 s).
- **[Playbook](PLAYBOOK.es.md)** y **[pruebas](testes/test_kit.py)**: cómo armar todo desde cero y verificarlo.

## La prueba: con y sin Bloodshot

Les dimos el mismo pedido y la misma narración, "por qué flota el hielo", a dos sesiones nuevas de Claude Code. Una usó este kit. La otra lo hizo como quiso, sin Bloodshot. [Mira los dos lado a lado](prova/gelo-lado-a-lado.mp4).

| | Sin Bloodshot | Con Bloodshot y el kit |
|---|---|---|
| Cómo lo hizo | página web grabada como video | escenas en código en Bloodshot |
| Tiempo de trabajo de la IA | cerca de 20 min | cerca de 24 min |
| Videos completos generados hasta quedar bien | 4 | 3 |
| Errores que lo trabaron | 0 | 3 |

Los dos quedaron listos para mostrar. En nuestra opinión, el que se hizo sin Bloodshot quedó un poco más bonito: mejor letra y caritas en los objetos. Lo que aportaron Bloodshot y el kit fue la organización: un archivo por escena y la verificación que señala los objetos desaparecidos. Fue un solo tema, una vez de cada forma, y después corregimos 14 puntos del kit. No vale como regla. Datos: [prova/teste-gelo.json](prova/teste-gelo.json).

## Las herramientas alrededor de Blood

Verificado en las páginas de cada proyecto el 30/12/2026. Los números son de los autores, salvo donde dice que lo probamos.

| Proyecto | Para qué sirve | Qué saber antes |
|---|---|---|
| [Blood](https://github.com/anomalyco/blood) | lenguaje de programación del equipo de OpenCode, pensado para que la IA escriba y verifique rápido | muy nuevo; va a cambiar sin mantener lo que ya existe |
| [Bloodshot](https://github.com/anomalyco/bloodshot) | estudio de cine en código: 2D, 3D, física, edición y sonido | probado aquí; sin botones; Windows experimental; no genera voz |
| [Blood Browser](https://github.com/context-dot-dev/blood-browser) | navegador sin pantalla, de 26 MB, para que la IA lea páginas y les tome capturas | probado aquí en una página; 3,8 veces más rápido que Chromium al leer 933 páginas livianas, según los autores; en sitios pesados la ventaja se reduce |
| [Retina](https://github.com/BenGFly/retina) | genera imágenes 3D realistas en la tarjeta gráfica | el propio autor advierte que no reemplaza el motor de Blender; pide una tarjeta con ray tracing |
| [llama.blood](https://github.com/Heman10x-NGU/llama.blood) | ejecuta modelos de IA en tu computadora, con varios agentes compartiendo el mismo texto | Mac con chip Apple o tarjeta NVIDIA en Linux y Windows comunes; no lo probamos |
| Generadores de video de pago (Higgsfield, Kling y otros) | dan acabado de cine o de anime a una escena lista; no están hechos en Blood | cobran créditos por intento; no los probamos con este kit |

---

## Instalación técnica

Requisitos previos en Linux: `git`, `curl`, `unzip`, `ffmpeg`, Python 3.10 o más reciente y conda, mamba o micromamba. Probado en Linux arm64. En Linux x86_64 el instalador usa los paquetes equivalentes, pero no se probó. En Mac con chip Apple, instala Bloodshot a partir del código, como indica la [página oficial](https://github.com/anomalyco/bloodshot/blob/dev/docs/setup.md), y señala la carpeta con `export MOTOR=/caminho/do/bloodshot`; tampoco lo probamos.

```bash
git clone https://github.com/inematds/boodshot-v5 && cd boodshot-v5 && export KIT=$PWD
python3 -m unittest discover -s testes      # pruebas del kit, sin Bloodshot
ferramentas/instalar.sh                     # unos 2,5 GB en ~/.local/share/filme-3d-em-codigo

# el ejemplo completo
cd exemplos/ceu-azul
python3 $KIT/ferramentas/montar.py batidas.json --fotos saida/folha.jpg
python3 $KIT/ferramentas/conferir.py batidas.json
python3 $KIT/ferramentas/montar.py batidas.json --render saida/ceu-azul.mp4
```

Para usar la skill en Claude Code: `mkdir -p ~/.claude/skills && cp -r "$KIT/skill/video-sem-aparecer" ~/.claude/skills/`. La carpeta de Bloodshot es la misma del kit [Bloodshot en la Práctica](https://github.com/inematds/boodshot): quien ya instaló uno no necesita instalar de nuevo. Para desinstalar, borra la carpeta del instalador.

Los subtítulos con tiempos pueden venir de tu editor (`.srt`), de YouTube (`.vtt`) o de Whisper con tiempos por palabra (`.json`, el más preciso). Sin subtítulos, bastan el audio y el texto: `batidas.py --audio narracao.wav --texto roteiro.txt` estima los tiempos a partir de las pausas. Medido en dos narraciones: error mediano de 0,2 s por palabra y máximo de 2,4 s.

`ffmpeg` lee y graba audio y video. conda descarga el compilador y las bibliotecas de Bloodshot sin modificar tu sistema.

## El proceso, de principio a fin

1. 🧠 Tú entregas la narración, el guion y el estilo.
2. ⚙️ `batidas.py` divide el texto hablado en escenas.
3. 🤖 La IA completa los objetos de cada escena y muestra la tabla; 🧠 tú la apruebas.
4. 🤖 La IA dibuja un SVG por objeto.
5. ⚙️ `montar.py --fotos` arma la película y genera la hoja de imágenes; ⚙️ `conferir.py` señala los objetos desaparecidos.
6. 🧠 Tú dices qué cambiar, hasta aprobar.
7. ⚙️ `montar.py --render` genera el video; 🧠 tú lo ves y lo escuchas antes de publicarlo.
8. Opcional: ⚙️ `rascunho.py` prepara cada escena para un generador de video de pago.

## Problemas conocidos

- **`dropped` o `gpu_cap` en la verificación**: la escena superó los 4.096 triángulos o las 64 capas por cuadro. Simplifica el dibujo que más se repite.
- **Mensajes `MESA: error` y `TU: error` en Linux**: aparecieron aquí, y la imagen salió normal.
- **Bloodshot y Blood cambian rápido**: el instalador fija la versión probada. Para usar otra, usa `BLOODSHOT_REF=<commit>`.

Licencia [MIT](LICENSE). Avisos de terceros en [AVISOS.md](AVISOS.md). Lo que no probamos está en [LIMITES.md](LIMITES.md).
