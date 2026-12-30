# Vídeo Sem Aparecer

[![Vídeo Sem Aparecer](guia/assets/banner.jpg)](https://inematds.github.io/boodshot-v5/guia/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## O que é

**Vídeo Sem Aparecer** é um kit grátis para quem quer fazer vídeo animado e não quer mostrar o rosto. Você entrega a sua narração. A sua IA divide a fala em cenas, desenha cada objeto e escreve o filme em código, no Bloodshot, um estúdio de filme novo e gratuito. O kit também confere se algum objeto sumiu do vídeo. Você precisa de um computador com Linux e do Claude Code ou do Codex. No Mac com chip Apple deve funcionar, mas não testamos.

## 📖 Guia de uso

Guia completo: **https://inematds.github.io/boodshot-v5/guia/** · Construir do zero: **[PLAYBOOK.md](PLAYBOOK.md)**

## Peça para a sua IA

Abra o Claude Code ou o Codex numa pasta com a sua narração e cole:

```text
Quero fazer um vídeo animado, sem aparecer, a partir da minha narração. Use o kit https://github.com/inematds/boodshot-v5.
Primeiro leia o README e a skill em skill/video-sem-aparecer/SKILL.md e me explique, em linguagem simples, o que o kit faz e o que ele não promete. Não instale nada antes do meu sim.
Depois me pergunte qual é o arquivo da narração, se tenho o texto dela, se tenho legenda com tempo e que estilo eu quero, uma pergunta por vez.
Antes de desenhar, me mostre a tabela das cenas. Antes do vídeo final, me mostre a folha de imagens. Só faça o vídeo inteiro depois do meu sim.
```

## Quanto custa

O guia, o kit e o Bloodshot são grátis. O vídeo sai do seu computador, sem cobrança por vídeo. Você precisa já ter uma assinatura do Claude Code ou do Codex: a conversa gasta o limite de uso do seu plano. Confira o preço no site oficial. A narração você grava ou faz em outro programa. Gerador de vídeo pago é opcional, e o kit não chama nenhum.

## O que vem no kit

Este kit serve para você transformar uma narração em vídeo animado sem aparecer. Para isso, você recebe:

- **[Skill de condução](skill/video-sem-aparecer/SKILL.md)**: o roteiro que a sua IA segue, da narração ao vídeo pronto.
- **[Mapa de batidas](ferramentas/batidas.py)**: divide a fala em cenas e faz cada objeto entrar na palavra certa.
- **[Montador](ferramentas/montar.py)**: junta mapa e desenhos em um filme com um arquivo por cena, e não mexe na cena que você editou.
- **[Conferência](ferramentas/conferir.py)**: gera cada imagem com e sem cada objeto e acusa o que sumiu.
- **[Rascunho para gerador pago](ferramentas/rascunho.py)**: separa cada cena em um vídeo sem texto, com o pedido pronto para colar.
- **[Comparador](ferramentas/comparar.py)**: põe dois vídeos lado a lado e mede duração, tempo parado e cortes.
- **[Instalador para Linux](ferramentas/instalar.sh)**: põe o Bloodshot numa pasta só, sem senha de administrador.
- **[Exemplo completo](exemplos/ceu-azul)**: "por que o céu é azul", com voz, mapa, 20 desenhos e cenas ([vídeo](prova/ceu-azul.mp4), 23 s).
- **[Playbook](PLAYBOOK.md)** e **[testes](testes/test_kit.py)**: como montar tudo do zero e conferir.

## O teste: com e sem o Bloodshot

Demos o mesmo pedido e a mesma narração, "por que o gelo boia", a duas sessões novas do Claude Code. Uma usou este kit. A outra fez do jeito que quis, sem o Bloodshot. [Veja os dois lado a lado](prova/gelo-lado-a-lado.mp4).

| | Sem o Bloodshot | Com o Bloodshot e o kit |
|---|---|---|
| Como fez | página web gravada como vídeo | cenas em código no Bloodshot |
| Tempo de trabalho da IA | cerca de 20 min | cerca de 24 min |
| Vídeos inteiros gerados até ficar bom | 4 | 3 |
| Erros que travaram | 0 | 3 |

Os dois ficaram prontos para mostrar. Na nossa opinião, o sem Bloodshot ficou um pouco mais bonito: letra melhor e rostinhos nos objetos. O que o Bloodshot e o kit trouxeram foi a organização: um arquivo por cena e a conferência que acusa objeto sumido. Foi um tema só, uma vez de cada jeito, e corrigimos 14 pontos do kit depois. Não vale como regra. Dados: [prova/teste-gelo.json](prova/teste-gelo.json).

## As ferramentas em volta do Blood

Conferido nas páginas de cada projeto em 30/12/2026. Os números são dos autores, menos onde está escrito que testamos.

| Projeto | Para que serve | O que saber antes |
|---|---|---|
| [Blood](https://github.com/anomalyco/blood) | linguagem de programação da equipe do OpenCode, pensada para a IA escrever e conferir rápido | muito nova; vai mudar sem manter o que já existe |
| [Bloodshot](https://github.com/anomalyco/bloodshot) | estúdio de filme em código: 2D, 3D, física, edição e som | testado aqui; sem botões; Windows experimental; não faz voz |
| [Blood Browser](https://github.com/context-dot-dev/blood-browser) | navegador sem tela, de 26 MB, para a IA ler páginas e tirar fotos delas | testado aqui em uma página; 3,8 vezes mais rápido que o Chromium ao ler 933 páginas leves, segundo os autores; em site pesado a vantagem cai |
| [Retina](https://github.com/BenGFly/retina) | gera imagem 3D realista na placa de vídeo | o próprio autor avisa que não substitui o motor do Blender; pede placa com ray tracing |
| [llama.blood](https://github.com/Heman10x-NGU/llama.blood) | roda modelos de IA no seu computador, com vários agentes dividindo o mesmo texto | Mac com chip Apple ou placa NVIDIA em Linux e Windows comuns; não testamos |
| Geradores de vídeo pagos (Higgsfield, Kling e outros) | dão acabamento de cinema ou de anime a uma cena pronta; não são feitos em Blood | cobram crédito por tentativa; não testamos com este kit |

---

## Instalação técnica

Pré-requisitos no Linux: `git`, `curl`, `unzip`, `ffmpeg`, Python 3.10 ou mais novo e conda, mamba ou micromamba. Testado em Linux arm64. Em Linux x86_64 o instalador usa os pacotes equivalentes, mas não foi testado. No Mac com chip Apple, instale o Bloodshot a partir do código, como manda a [página oficial](https://github.com/anomalyco/bloodshot/blob/dev/docs/setup.md), e aponte a pasta com `export MOTOR=/caminho/do/bloodshot`; também não testado por nós.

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

Para usar a skill no Claude Code: `mkdir -p ~/.claude/skills && cp -r "$KIT/skill/video-sem-aparecer" ~/.claude/skills/`. A pasta do Bloodshot é a mesma do kit [Bloodshot na Prática](https://github.com/inematds/boodshot): quem já instalou um não instala de novo. Para desinstalar, apague a pasta do instalador.

A legenda com tempo pode vir do seu editor (`.srt`), do YouTube (`.vtt`) ou do Whisper com tempo por palavra (`.json`, o mais preciso). Sem legenda, bastam o áudio e o texto: `batidas.py --audio narracao.wav --texto roteiro.txt` estima os tempos pelas pausas. Medido em duas narrações: erro mediano de 0,2 s por palavra e máximo de 2,4 s.

O `ffmpeg` lê e grava áudio e vídeo. O conda baixa o compilador e as bibliotecas do Bloodshot sem mexer no seu sistema.

## O processo, do início ao fim

1. 🧠 Você entrega a narração, o roteiro e o estilo.
2. ⚙️ `batidas.py` divide a fala em cenas.
3. 🤖 A IA preenche os objetos de cada cena e mostra a tabela; 🧠 você aprova.
4. 🤖 A IA desenha um SVG por objeto.
5. ⚙️ `montar.py --fotos` monta o filme e gera a folha de imagens; ⚙️ `conferir.py` acusa objeto sumido.
6. 🧠 Você diz o que mudar, até aprovar.
7. ⚙️ `montar.py --render` gera o vídeo; 🧠 você vê e ouve antes de publicar.
8. Opcional: ⚙️ `rascunho.py` prepara cada cena para um gerador de vídeo pago.

## Problemas conhecidos

- **`dropped` ou `gpu_cap` na verificação**: a cena passou de 4.096 triângulos ou 64 camadas por quadro. Simplifique o desenho que mais se repete.
- **Mensagens `MESA: error` e `TU: error` no Linux**: apareceram aqui, e a imagem saiu normal.
- **Bloodshot e Blood mudam rápido**: o instalador fixa a versão testada. Para outra, use `BLOODSHOT_REF=<commit>`.

Licença [MIT](LICENSE). Avisos de terceiros em [AVISOS.md](AVISOS.md). O que não testamos está em [LIMITES.md](LIMITES.md).
