---
name: video-sem-aparecer
description: Transforma uma narração em vídeo animado sem ninguém aparecer, com cada cena escrita em código no Bloodshot. Use quando a pessoa pedir "vídeo sem aparecer", "vídeo narrado animado", "canal sem rosto", "anima esta narração", "faz um vídeo explicativo no Bloodshot", ou quando ela quiser um rascunho em código antes de pagar um gerador de vídeo.
---

# Vídeo sem aparecer

Você conduz, a pessoa aprova. Uma pergunta por vez, em linguagem simples. Nada é instalado, pago ou publicado sem o sim dela.
A pasta do kit é a que contém `ferramentas/`. Guarde o caminho: `export KIT=/caminho/do/kit`.

## 1. O que você precisa receber

1. **A narração**, em áudio. O Bloodshot não fala: a voz é gravada pela pessoa ou feita em outro programa.
2. **O roteiro** em `.txt`: o texto do que foi falado. Se a pessoa só tem o áudio, há dois jeitos: ela escreve ou dita o texto; ou, com o sim dela, você instala um transcritor local e gratuito (`python3 -m venv voz && voz/bin/pip install openai-whisper`, baixa alguns GB) e roda `voz/bin/whisper narracao.wav --language pt --model small --word_timestamps True --output_format json`. O `narracao.json` que sai já serve de legenda com tempo por palavra.
3. **A legenda com tempo**, se houver: `.srt` ou `.vtt` (tempo por trecho; o kit divide entre as palavras) ou `.json` do Whisper com tempo por palavra (o mais preciso). Sem legenda, o kit estima os tempos pelas pausas da voz. Só instale um transcritor local se a pessoa quiser e disser sim.
4. **O estilo**: três palavras e duas ou três cores. Não copie personagem, logotipo nem o traço de um canal conhecido.

Motor: se `ferramentas/montar.py` disser que não achou o Bloodshot, peça o sim e rode `ferramentas/instalar.sh` (Linux, cerca de 2,5 GB).
No Mac com chip Apple, siga a instalação oficial a partir do código e aponte a pasta com `export MOTOR=/caminho/do/bloodshot`.

## 2. Mapa de batidas

```bash
mkdir -p meu-video/arte && cp narracao.wav meu-video/     # copie também roteiro.txt e a legenda, os que existirem
cd meu-video
# escolha UMA das quatro linhas:
python3 $KIT/ferramentas/batidas.py --audio narracao.wav --texto roteiro.txt --nome meu-video                    # sem legenda
python3 $KIT/ferramentas/batidas.py legenda.srt --audio narracao.wav --texto roteiro.txt --nome meu-video        # com legenda e texto
python3 $KIT/ferramentas/batidas.py legenda.srt --audio narracao.wav --nome meu-video                            # com legenda, sem texto
python3 $KIT/ferramentas/batidas.py narracao.json --audio narracao.wav --nome meu-video                         # transcrito pelo Whisper
```

Sem legenda, avise a pessoa de que os tempos são uma estimativa e confira na folha de imagens se cada objeto entra na hora certa.

Isso cria `batidas.json`, com uma cena por ideia da fala. Preencha em cada cena:

- `fundo`: duas cores, de cima para baixo;
- `texto`: título curto no alto, opcional (a legenda já sai sozinha);
- `rotulos`: etiquetas com fundo escuro, opcionais: `{"texto": "gelo", "x": 640, "y": 90, "corpo": 22, "entra": "gelo"}`. O `x` é o centro. Texto só fica alinhado se estiver no mapa;
- `objetos`: do fundo para a frente. O último da lista fica por cima.

```json
{"nome": "foguete", "svg": "arte/foguete.svg", "x": 120, "y": 200, "w": 180,
 "entra": "foguete", "de": "esquerda", "flutua": 5,
 "anda": {"x": 400, "y": -80, "de": "foguete", "ate": 3.5}}
```

| Campo | O que é |
|---|---|
| `x`, `y`, `w` | lugar e largura, em pontos. A tela tem 960 x 540, em qualquer resolução |
| `entra`, `sai` | segundos dentro da cena, ou a palavra da fala em que acontece. Palavra repetida: `"água#2"` é a segunda vez |
| `de` | `cresce`, `esquerda`, `direita`, `cima`, `baixo`, `aparece` ou `pronto` (já está lá quando a cena abre) |
| `anda` | quanto o objeto caminha e quando. Sem `"linear": true`, ele sai rápido e chega devagar: quase todo o caminho acontece na primeira metade |
| `gira`, `flutua`, `opaco` | graus por segundo, altura do balanço, transparência de 0 a 1 |

Regras que evitam vídeo fraco:

- Cada cena mostra o que a frase diz naquele instante. Se a imagem serviria para outra frase, troque.
- De 3 a 6 coisas que a pessoa vê por cena. Uma é a principal e ocupa pelo menos um quarto da tela. Uma coisa pode ser feita de vários objetos (copo com frente e fundo, peixe com cauda).
- Alguma coisa se mexe o tempo todo: um objeto andando, balançando ou entrando.
- Chão, céu e mar usam `"de": "pronto"`. Objeto pousado no chão tem de encostar no chão.
- Deixe livre a faixa de baixo, de y 460 a 510: é a legenda.

Mostre a lista de cenas em uma tabela (tempo, fala, o que aparece) e espere o sim antes de desenhar.

## 3. Desenhos

Um SVG por objeto, em `arte/`, com `viewBox`. Use só `path`, `circle`, `ellipse`, `rect` e `polygon`, com cores lisas e opacidade.
O Bloodshot não lê texto, degradê, filtro nem imagem dentro do SVG, e desenha os traços por cima dos preenchimentos do mesmo arquivo:
se um preenchimento precisa cobrir um traço, separe em dois objetos. Volume se faz com duas ou três formas de tons próximos.

**Limite do motor: 4.096 triângulos e 64 camadas por quadro.** Cada círculo gasta dezenas de triângulos. Desenho que se repete muito
(moléculas, estrelas, neve) usa polígono de 8 lados no lugar de círculo, ou vai inteiro em um SVG só. Passou do limite, a forma some e
o `montar.py` avisa.

## 4. Montar, olhar, conferir

```bash
python3 $KIT/ferramentas/batidas.py --conferir batidas.json
python3 $KIT/ferramentas/montar.py batidas.json --fotos saida/folha.jpg     # segundos: repita quantas vezes precisar
python3 $KIT/ferramentas/conferir.py batidas.json
python3 $KIT/ferramentas/montar.py batidas.json --render saida/video.mp4    # só depois do sim
```

1. `montar.py` tem de terminar em `CLEAN`.
2. Abra a folha e olhe: objeto cortado, no ar, um em cima do outro, cena vazia, a imagem contando o contrário da fala.
3. `conferir.py` gera cada imagem com e sem cada objeto. `SUMIU` é erro: conserte antes de mostrar. `OLHE` pede só uma olhada.
4. Mostre a folha à pessoa e pergunte o que ela mudaria. Repita até o sim. Só então faça o vídeo inteiro.
5. Veja o vídeo pronto e ouça o começo, o meio e o fim: voz sintética às vezes inventa palavra.

Mudou lugar, tamanho ou tempo: mude o mapa. Quer um movimento que o mapa não faz: edite `cenas/cena_cXX.blood`, na sua pasta.
O montador copia as cenas para dentro da pasta do Bloodshot e não mexe mais na que você editou (`--refazer cXX` volta ao gerado).
Numa cena editada, mudança no mapa não chega sozinha: ajuste os números à mão. Mantenha a chave `"cXX/nome"` em cada `peca(...)`.
Desenho feito à mão fica dentro de `if mostra(f, mut stage, "cXX/nome", ui.Rect.new(x, y, w, h)) { ... }`, com o mesmo nome no mapa;
sem isso o `conferir.py` acusa `SUMIU`. Antes de escrever Blood, leia na pasta do Bloodshot `skills/bloodshot/SKILL.md` e
`skills/bloodshot/references/graphics.md`: a linguagem é nova e você não a conhece de memória.

## 5. Se a pessoa for usar um gerador de vídeo pago

Primeiro feche o vídeo em código. Depois:

```bash
python3 $KIT/ferramentas/rascunho.py batidas.json --saida rascunho --estilo "o estilo que a pessoa quer"
```

Sai um MP4 sem texto por cena, com as imagens de começo, meio e fim, e `PEDIDOS.md` com o texto para colar. O kit não chama serviço
pago. Oriente a gerar uma cena só, olhar e depois decidir. O gerador pode mudar o que você travou: compare com o rascunho.

## 6. Comparar duas versões

`python3 $KIT/ferramentas/comparar.py a.mp4 b.mp4 --nomes "Antes" "Depois" --saida saida/lado.mp4`

## Limites para dizer à pessoa

- Blood e Bloodshot são muito novos e mudam sem aviso. O instalador fixa a versão que foi testada.
- O estúdio não tem botão nem linha do tempo. Tudo passa pela conversa.
- No Windows, o Bloodshot ainda é experimental.
- Para desenho 2D simples, a sua IA também faz sem o Bloodshot, em página web gravada como vídeo. No nosso teste os dois ficaram bons.
- O desenho sai no estilo recorte de papel. Para traço de anime ou rosto realista, use ilustração pronta ou um gerador.
