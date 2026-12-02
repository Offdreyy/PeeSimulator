# Pee Simulator

O marido precisa acertar todas as gotas no "vaso". Quando consegue, ganha um
beijo da esposa. Se a paciência dela acabar, ele leva uma chinelada e perde uma
vida. Sem vidas, ela pede divórcio.

Feito em Python, em português do Brasil, a partir de uma reescrita do jogo
Urinight (originalmente em Godot 3.2 e em inglês), usando
[pygame-ce](https://pyga.me) para tela e áudio e
[pymunk](https://www.pymunk.org) para a física.

## Como rodar

No PowerShell, dentro desta pasta:

```powershell
python -m venv .venv                                  # só na primeira vez
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

## Gerar o executável

```powershell
.\.venv\Scripts\python.exe -m pip install pyinstaller  # só na primeira vez
.\.venv\Scripts\python.exe build.py
```

O resultado é `dist\PeeSimulator.exe`, um arquivo único que roda no Windows de
64 bits sem Python instalado. Gere de novo sempre que mudar o código ou os
arquivos em `assets`. A pasta `build` é temporária e pode ser apagada.

## Controles

| Ação | Como |
|---|---|
| Mudar o ângulo | Arraste o tronco do personagem |
| Mudar a força | Arraste a seta |
| Ligar e desligar o jato | Botão VAI!/PARE!, Espaço ou Enter |

Para passar de fase, todas as gotas de um mesmo jato precisam acertar o alvo.
A cena do beijo pode ser pulada com um clique, Espaço ou Enter.
A paciência dela não diminui enquanto sai xixi; ela volta a diminuir com o jato
desligado ou 3 segundos depois da última gota.

| Fases | Cenário | "Vaso" |
|---|---|---|
| 1 a 3 | Banheiro de casa | Vaso sanitário |
| 4 a 6 | Acampamento do casal | Moita |
| 7 a 9 | Lua de mel | Cratera |

## Arte e som

O marido, a esposa, o logo, o ícone e os sons do tapa e do beijo são gerados por
`tools\gerar_arte.py`:

```powershell
.\.venv\Scripts\python.exe tools\gerar_arte.py
```

O script sobrescreve `CharUpper.png`, `CharBottom.png`, `Wife.png`,
`WifeArm.png` (e as versões `Happy` desses três desenhos, usadas no beijo),
`Logo.png`, `icon.png`, `Tapa.wav` e `Beijo.wav`. Se trocar algum deles por
um arquivo seu, não o rode de novo.

`CharUpper.png` (226 × 564) e `CharBottom.png` (186 × 356) precisam manter o
tamanho: a mira é calculada a partir dele.

Os cenários, os alvos, os enfeites e o capacete de astronauta são gerados por
`tools\gerar_cenarios.py`, que sobrescreve `Bathroom.png`, `Toilet.png`,
`Forest.png`, `Bush.png`, `Moon.png`, `Crater.png`, `Tent.png`, `Campfire.png`,
`Backpack.png`, `Rocket.png`, `Balloons.png`, `Helmet.png` e `Tank.png`. Se
mudar os alvos, rode depois o `gerar_arte.py`, porque o logo usa o vaso.

A colisão não vem das imagens: está em `urinight\levels.py`. Depois de mudar um
cenário ou alvo, confira o alinhamento com:

```powershell
.\.venv\Scripts\python.exe tools\gerar_gabaritos.py   # previa\gabaritos.png
```

## Organização

| Arquivo | Conteúdo |
|---|---|
| `main.py` | Ponto de entrada |
| `urinight/app.py` | Janela, laço principal e redimensionamento |
| `urinight/scenes.py` | Menu, fases, fim de jogo e vitória |
| `urinight/texts.py` | Todos os textos do jogo (é aqui que se corrige uma frase) |
| `urinight/wife.py` | A esposa e as cenas do beijo e da chinelada |
| `urinight/tutorial.py` | Tela de tutorial, com a miniatura e as setas |
| `urinight/render.py` | Desenho do cenário e das informações da fase |
| `urinight/art.py` | Botões VAI!/PARE!, barra de paciência e placas dos indicadores |
| `urinight/levels.py` | Dados das 9 fases: colisões, enfeites e posição dos indicadores |
| `urinight/character.py` | Controle de ângulo e força |
| `urinight/pee.py` | Física das gotas e detecção de acerto |
| `urinight/assets.py` | Imagens, fontes e sons |
| `urinight/ui.py` | Texto e botões |
| `urinight/geometry.py` | Rotação e colisão com retângulos |
| `tools/gerar_arte.py` | Gera o casal, o logo, o ícone e os sons novos |
| `tools/gerar_cenarios.py` | Gera os cenários, os alvos, os enfeites e o capacete |
| `tools/gerar_gabaritos.py` | Desenha as colisões sobre os cenários, para conferência |

## Créditos

Continuam sendo do Urinight original, e pertencem a quem o criou: a disposição
das fases, as músicas, a maioria dos efeitos sonoros e algumas imagens (seta de
força, gota, sombra, base dos botões redondos e polegares da tela de vitória).
O marido e os cenários foram redesenhados sobre os contornos e as proporções do
original. A fonte Ubuntu segue a Ubuntu Font Licence. Peça autorização antes de
distribuir esta versão.
