#!/usr/bin/env bash
# Instala o Bloodshot no Linux (x86_64 ou arm64) SEM senha de administrador e sem mexer no sistema.
# Tudo fica numa pasta só: apagar a pasta desinstala.
#
#   scripts/instalar.sh [pasta]        padrão: ~/.local/share/filme-3d-em-codigo
#   source <pasta>/ambiente.sh         depois, em cada terminal: liga o ambiente e entra na pasta do Bloodshot
#
# Precisa de: git, curl, unzip e conda, mamba ou micromamba. Ocupa cerca de 2,5 GB em disco.
# No macOS com chip Apple não use isto: `brew install anomalyco/tap/bloodshot` resolve.
set -euo pipefail
BLOODSHOT_REF=${BLOODSHOT_REF:-96c4383426c12df3f2dc7ea21c915391206dfa78}   # versão testada em 29/12/2026
WGPU=v29.0.1.1
D=$(realpath -m "${1:-$HOME/.local/share/filme-3d-em-codigo}")

[ "$(uname -s)" = Linux ] || { echo "Este instalador é só para Linux. No Mac: brew install anomalyco/tap/bloodshot"; exit 2; }
case "$(uname -m)" in x86_64) ARQ=x86_64;; aarch64|arm64) ARQ=aarch64;; *) echo "Processador não suportado: $(uname -m)"; exit 2;; esac
for c in git curl unzip; do command -v "$c" >/dev/null || { echo "Falta o programa: $c"; exit 2; }; done
CONDA=""
for c in micromamba mamba conda "$HOME/miniconda3/bin/conda" "$HOME/miniforge3/bin/conda"; do
  command -v "$c" >/dev/null 2>&1 && { CONDA=$c; break; }
done
[ -n "$CONDA" ] || { echo "Falta conda, mamba ou micromamba. Instale o Miniforge: https://conda-forge.org/download/"; exit 2; }
mkdir -p "$D"; echo "Instalando em $D"

if [ ! -x "$D/env/bin/clang" ]; then
  echo "1/4 compilador, FFmpeg 8 e bibliotecas"
  "$CONDA" create -y -q -p "$D/env" --override-channels -c conda-forge \
    clang=20 clangxx=20 lld=20 'ffmpeg>=8.0' shaderc wayland libxcb libxkbcommon fontconfig freetype harfbuzz \
    fribidi icu libglu cairo libpng zlib pkg-config libvulkan-loader libvulkan-headers mesalib xorg-libx11 \
    libexif libgl-devel libegl-devel libopengl-devel fonts-conda-forge libjpeg-turbo > "$D/conda.log" 2>&1 \
    || { tail -15 "$D/conda.log"; exit 1; }
fi
if [ ! -f "$D/wgpu/lib/libwgpu_native.a" ]; then
  echo "2/4 wgpu-native $WGPU"
  curl -fsSL -o "$D/wgpu.zip" "https://github.com/gfx-rs/wgpu-native/releases/download/$WGPU/wgpu-linux-$ARQ-release.zip"
  mkdir -p "$D/wgpu"; unzip -q -o "$D/wgpu.zip" -d "$D/wgpu"
  # O Blood só enxerga cabeçalhos pela pasta do WGPU_HOME. Outra pasta de include faz a compilação parar
  # com "errno 11 (Resource temporarily unavailable): verify canvas.c". Por isso tudo entra aqui, como atalho.
  for s in . freetype2 harfbuzz fribidi cairo libpng16; do
    [ -d "$D/env/include/$s" ] && cp -rs --update=none "$D/env/include/$s/." "$D/wgpu/include/" 2>/dev/null \
      || cp -rsn "$D/env/include/$s/." "$D/wgpu/include/" 2>/dev/null || true
  done
  [ -e "$D/wgpu/include/fontconfig/fontconfig.h" ] || { echo "ERRO: os cabeçalhos não foram para $D/wgpu/include"; exit 1; }
fi
mkdir -p "$D/bin"
cat > "$D/bin/clang" <<F
#!/bin/sh
exec "$D/env/bin/clang" -L"$D/env/lib" -Wl,-rpath,"$D/env/lib" -Wno-unused-command-line-argument "\$@"
F
chmod +x "$D/bin/clang"
cat > "$D/ambiente.sh" <<F
# use com: source $D/ambiente.sh
export PATH="$D/bin:$D/env/bin:\$PATH" PKG_CONFIG_PATH="$D/env/lib/pkgconfig:$D/env/share/pkgconfig"
export WGPU_HOME="$D/wgpu" LD_LIBRARY_PATH="$D/env/lib" LIBRARY_PATH="$D/env/lib"
cd "$D/bloodshot"
F
if [ ! -d "$D/bloodshot/.git" ]; then
  echo "3/4 Bloodshot"
  git init -q "$D/bloodshot"
  git -C "$D/bloodshot" fetch -q --depth 1 https://github.com/anomalyco/bloodshot "$BLOODSHOT_REF"
  git -C "$D/bloodshot" -c advice.detachedHead=false checkout -q FETCH_HEAD
fi
echo "4/4 compilador Blood e teste"
# shellcheck disable=SC1091
( set +u; . "$D/ambiente.sh"; ./scripts/bloodshot setup 2>&1 | tail -2; ./scripts/bloodshot verify copper_relay 2>&1 | tail -1 ) | tee "$D/teste.log"
grep -q '^CLEAN' "$D/teste.log" || { echo "ERRO: o filme de teste não passou. Veja as mensagens acima."; exit 1; }
echo "Pronto. Para usar: source $D/ambiente.sh"
