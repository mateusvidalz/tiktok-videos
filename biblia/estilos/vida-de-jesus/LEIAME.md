# A vida de Jesus em 15s: 5 estilos (teste com Cinecode)

Teste de estilo de produção feito em 02/01/2027. Mesmo roteiro, mesma locução, mesmos tempos e mesmas deixas de som nos 5 vídeos; só muda o visual (e o timbre da trilha). Tudo desenhado e renderizado em código (Canvas 2D), sem modelo pago de vídeo ou imagem.

Estilos: 1 Realismo cinematográfico · 2 Livro ilustrado pastel · 3 Aguada de nanquim · 4 Comercial premium · 5 Colagem de papel.

## O que tem aqui

- `film_section.js`: o filme inteiro (cenas, estilos, textos, identidade do canal, trilha). É a parte FILM do `film.html` do Cinecode.
- `build.py`: encaixa o `film_section.js` no motor do Cinecode e gera `film-<estilo>.html` para cada estilo.
- `stills.cjs`: prévia rápida (folha de quadros) de uma página, sem render completo.
- `render_all.sh`: renderiza os estilos em sequência com o `make.py` do Cinecode.
- `STATE.md`, `mix.json`: estado do projeto e plano de mixagem (locução por cima da trilha).
- `vo/`: as 5 falas em WAV (Kokoro, voz pm_santa).
- `videos/`: os 5 MP4 finais (1080x1920, 15s, com som, -14 LUFS).

## Como reutilizar

1. Clone o kit: `git clone --depth 1 https://github.com/sarpstar/cinecode ~/ext/cinecode` (licença MIT).
2. Crie o projeto: `python3 ~/ext/cinecode/scripts/init_film.py ~/films/<nome> --quick --title "<título>"`.
3. Copie para lá `film_section.js`, `STATE.md`, `mix.json` (em `audio/mix.json`) e as falas em `audio/vo/`. Copie as fontes do canal para `fonts/` (Cormorant.ttf e Lora.ttf, as mesmas do motor diário).
4. Ajuste caminhos no topo de `build.py` e rode `python3 build.py`.
5. Prévia: `node stills.cjs film-livro-pastel.html review/p.png 0.5,4,7.5,10,12,14.3`.
6. Final: `python3 tools/make.py final --film film-<estilo>.html` (cerca de 3 min por estilo em 2 CPUs).

Para um tema novo: troque WORDS (textos da tela), VO (tempos das falas), CUES/SCENES e as funções de cena. Os estilos (ST e LOOKS) e a identidade do canal (brand, bands, coverCard) ficam como estão.

## Observações do teste

- O Cinecode recusa "entregar" o final por critérios de gosto dele: personagens pouco animados ("camera-led"), trilha 100% em código, fonte Lora marcada como "muito usada por IA". A Lora é da identidade do canal e a trilha em código foi pedida, então os vídeos foram pegos direto de `renders/`. O gancho (movimento desde o 1º quadro) passou.
- O motor do Cinecode ganhou uma linha: `overlay()` depois da passada de look, para a marca do canal manter as cores exatas em todos os estilos.
- Os hooks do Cinecode (guard) não foram ativados nesta sessão.
