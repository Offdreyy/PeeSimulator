"""Gera previa/gabaritos.png: cada fase com as linhas de colisão por cima.

    python tools/gerar_gabaritos.py

Rosa: superfície sólida. Amarelo: parte sólida do alvo. Azul-claro: área em que
a gota conta como acerto. A arte nova precisa coincidir com essas linhas.
"""

import os
import sys
from pathlib import Path

os.environ["SDL_VIDEODRIVER"] = "dummy"
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import pygame  # noqa: E402

from peesimulator import desenho, recursos  # noqa: E402
from peesimulator.geometria import transformar  # noqa: E402
from peesimulator.fases import FASES  # noqa: E402

CELL, GAP = 500, 6


def guide(level):
    screen = pygame.Surface((1024, 1024))
    theme = level.tema
    screen.blit(desenho.orientada(level, theme.fundo), (0, 0))
    recursos.desenhar_sprite(
        screen, theme.alvo_imagem,
        transformar(theme.alvo_deslocamento, level.alvo, level.alvo_graus),
        (theme.alvo_escala, theme.alvo_escala), level.alvo_graus,
    )

    def world(point):
        return transformar(point, level.alvo, level.alvo_graus)

    pygame.draw.polygon(screen, (255, 40, 200), level.chao, 5)
    pygame.draw.polygon(
        screen, (255, 230, 0), [world(p) for p in theme.alvo_contorno], 4
    )
    cx, cy = theme.sensor_centro
    if theme.sensor_raio:
        pygame.draw.circle(screen, (0, 230, 255), world((cx, cy)), theme.sensor_raio, 4)
    else:
        hx, hy = theme.sensor_metade
        corners = ((-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy))
        pygame.draw.polygon(
            screen, (0, 230, 255), [world((cx + x, cy + y)) for x, y in corners], 4
        )
    pygame.draw.circle(screen, (255, 255, 255), level.posicao_inicial, 9)  # saída do jato
    return screen


def main():
    pygame.init()
    pygame.display.set_mode((1, 1))
    sheet = pygame.Surface((CELL * 3 + GAP * 2,) * 2)
    sheet.fill((255, 255, 255))
    for index, level in enumerate(FASES):
        cell = pygame.transform.smoothscale(guide(level), (CELL, CELL))
        label = recursos.fonte(32, negrito=True).render(
            f"Fase {index + 1}", True, (255, 255, 255), (0, 0, 0)
        )
        cell.blit(label, label.get_rect(midtop=(CELL // 2, 8)))
        sheet.blit(cell, ((index % 3) * (CELL + GAP), (index // 3) * (CELL + GAP)))
    (ROOT / "previa").mkdir(exist_ok=True)
    pygame.image.save(sheet, str(ROOT / "previa" / "gabaritos.png"))
    print("OK")


if __name__ == "__main__":
    main()
