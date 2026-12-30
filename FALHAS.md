# Falhas (mais recente no topo)

| data | o que quebrou | menor correção | tipo |
|---|---|---|---|
| 2026-12-30 | Cena editada guardava o número do objeto: mexer no mapa trocaria os desenhos sem aviso (achado por sessão nova) | cada `peca` usa a chave `"cena/nome"`; objeto que saiu do mapa vira erro | prompt |
| 2026-12-30 | 1.295 formas sumiram por passar do limite do motor, e a mensagem não dizia o que fazer | limite escrito na skill e explicação no `montar.py` | prompt |
| 2026-12-30 | Neve rala saiu como `SUMIU` | o mínimo passou de porcentagem para 60 pontos mudados | prompt |
| 2026-12-30 | Voz saía em -20 LUFS | limitador nos picos em vez de baixar tudo | prompt |
| 2026-12-30 | Voz sintética inventou três palavras no meio da narração | a transcrição mostrou; trecho cortado, e a skill manda ouvir o vídeo pronto | infra |
| 2026-12-30 | Caixa da legenda mais curta que o texto | medir com a fonte real (`exact_advance`), não com a estimativa | prompt |
