# Playbook: de la carpeta vacía al video narrado en código

**Lo que vas a construir:** un flujo que recibe una narración y devuelve un video animado, con una escena por cada idea del discurso y una verificación que detecta objetos desaparecidos.

```text
narración → subtítulos con tiempos → mapa de beats → dibujos SVG → película en código → verificación → video
```

**Antes de empezar:** Linux, `git`, `curl`, `unzip`, `ffmpeg`, Python 3.10+, conda (o mamba/micromamba) y 2,5 GB libres. Todo gratis. Probado en Linux arm64 el 30/12/2026.

## El árbol de carpetas

```text
boodshot-v5/
  skill/video-sem-aparecer/SKILL.md   guion que sigue la IA
  ferramentas/instalar.sh             instala Bloodshot sin permisos de administrador
  ferramentas/batidas.py              subtítulos de la narración → mapa de escenas
  ferramentas/montar.py               mapa + dibujos → película, un archivo por escena
  ferramentas/conferir.py             detecta objetos que desaparecieron del video
  ferramentas/rascunho.py             borrador por escena para generadores de video de pago
  ferramentas/comparar.py             dos videos lado a lado, con mediciones
  ferramentas/comum.py                piezas que usan todas
  exemplos/ceu-azul/                  ejemplo completo: voz, mapa, dibujos y escenas
  testes/test_kit.py                  pruebas del kit
```

## Paso 1. Descargar y verificar el kit (⚙️)

```bash
git clone https://github.com/inematds/boodshot-v5 && cd boodshot-v5
export KIT=$PWD
python3 -m unittest discover -s testes
```

Verifica: la última línea es `OK (skipped=1)`. La prueba omitida necesita Bloodshot.

## Paso 2. Instalar Bloodshot (⚙️)

```bash
ferramentas/instalar.sh
```

Verifica: aparece `CLEAN` y después `Pronto`. Si ya instalaste el kit [Bloodshot en la Práctica](https://github.com/inematds/boodshot), sáltate este paso: la carpeta es la misma.

## Paso 3. Hacer el video de ejemplo (⚙️)

```bash
cd $KIT/exemplos/ceu-azul
python3 $KIT/ferramentas/montar.py batidas.json --render saida/ceu-azul.mp4
python3 $KIT/ferramentas/conferir.py batidas.json
```

Verifica: `CLEAN`, la línea `rendered:` y `RESULTADO: todos os objetos aparecem`. El video dura 23 segundos.

## Paso 4. Ver cómo la verificación detecta un error (🧠)

Abre `cenas/cena_c01.blood`, borra la línea que tiene `"c01/prisma"` y vuelve a ejecutar los dos comandos del paso 3.

Verifica: `prisma … SUMIU: não está no código da cena`. Para restaurarlo: `python3 $KIT/ferramentas/montar.py batidas.json --refazer c01`.

## Paso 5. Hacer tu video con la IA (🤖)

Instala la skill (`mkdir -p ~/.claude/skills && cp -r "$KIT/skill/video-sem-aparecer" ~/.claude/skills/`), abre Claude Code en la carpeta de tu narración y pega:

```text
Usa la skill video-sem-aparecer. El kit está en [carpeta del kit]. La narración es narracao.wav y el guion es roteiro.txt.
Muéstrame la tabla de escenas antes de dibujar, y la hoja de imágenes antes del video final.
```

Si todavía no tienes los subtítulos con tiempos, el kit estima los tiempos a partir del audio y el texto: `batidas.py --audio narracao.wav --texto roteiro.txt`. Es más preciso exportar el `.srt` desde tu editor.

## Paso 6. Verificar un cambio (⚙️)

```bash
python3 $KIT/ferramentas/comparar.py antes.mp4 depois.mp4 --nomes "Antes" "Después" --saida saida/lado.mp4
```

Verifica: `saida/lado.mp4`, `saida/lado.jpg` y la tabla con duración, tiempo sin movimiento y cortes.

## Cómo construirlo desde cero, sin descargar

Pídeselo a tu IA, una pieza a la vez, y avanza solo cuando la prueba de la pieza funcione:

1. **Mapa:** "Escribe un programa que lea subtítulos con tiempos por palabra y los divida en escenas, una por frase, sin huecos entre ellas."
2. **Escenario:** "Escribe en Bloodshot una función que dibuje un SVG en una capa propia, con `Stage.tag` para el nombre y un parámetro `oculta` que esconda el objeto según su número."
3. **Montador:** "Genera un archivo `.blood` por escena a partir del mapa y nunca sobrescribas una escena que yo haya editado."
4. **Verificación:** "Para cada objeto, renderiza el mismo fotograma con él y sin él. Si la imagen no cambia, repórtalo. Demuéstralo con tres defectos introducidos a propósito: línea borrada, objeto tapado y objeto fuera de la pantalla."
