"""Gera os cenários e os alvos no mesmo traço do casal.

    python tools/gerar_cenarios.py

Sobrescreve as imagens em assets/img. As superfícies e os alvos precisam
coincidir com as colisões de peesimulator/fases.py: confira com
tools/gerar_gabaritos.py depois de mudar um desenho.
"""

import math
import os
import random
import sys
from pathlib import Path

os.environ["SDL_VIDEODRIVER"] = "dummy"
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import pygame  # noqa: E402
from pygame.math import Vector2  # noqa: E402

from gerar_arte import BLACK, IMG, WHITE, Pen, ellipse  # noqa: E402

SCENE = 1024


def rect(left, top, right, bottom):
    return ((left, top), (right, top), (right, bottom), (left, bottom))


def heart(cx, cy, size, steps=36):
    points = []
    for index in range(steps):
        t = math.tau * index / steps
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t)
              - math.cos(4 * t))
        points.append((cx + x * size / 16, cy + y * size / 16))
    return points


# --- banheiro de casa -----------------------------------------------------

WALL = (172, 214, 232)
WALL_GROUT = (214, 238, 247)
BAND = (66, 158, 164)
TILE_LIGHT = (243, 238, 226)
TILE_DARK = (190, 218, 214)
FLOOR_GROUT = (140, 160, 160)
PINK = (236, 110, 152)
PINK_LIGHT = (250, 182, 204)
GOLD = (232, 186, 60)
WOOD = (150, 100, 60)
SILVER = (196, 206, 214)
MIRROR = (214, 240, 250)
DUCK = (255, 214, 50)
BEAK = (244, 130, 40)
SHIRT_GREEN = (46, 158, 108)
SHIRT_STRIPE = (214, 240, 222)
DRESS = (222, 62, 112)
DRESS_DOT = (255, 190, 212)

HORIZON = 626  # onde a parede encontra o piso
VANISHING = (512, 194)  # ponto de fuga dos rejuntes


def _floor(pen):
    rows = (HORIZON, 642, 668, 710, 786, 905, 1100)

    def column(index, y):
        bottom = 512 + (index + 0.5) * 190
        return VANISHING[0] + (bottom - VANISHING[0]) * (y - VANISHING[1]) / (
            SCENE - VANISHING[1]
        )

    for row, (top, low) in enumerate(zip(rows, rows[1:])):
        for index in range(-13, 13):
            quad = (
                (column(index, top), top), (column(index + 1, top), top),
                (column(index + 1, low), low), (column(index, low), low),
            )
            pen.shape(quad, TILE_LIGHT if (index + row) % 2 else TILE_DARK, 0)
    for y in rows[1:]:
        pen.line(((-10, y), (SCENE + 10, y)), 3, FLOOR_GROUT)
    for index in range(-13, 14):
        pen.line(
            ((column(index, HORIZON), HORIZON), (column(index, 1100), 1100)),
            3, FLOOR_GROUT,
        )


def bathroom():
    pen = Pen(0, 0, SCENE, SCENE, 2)
    pen.surface.fill(WALL)
    for x in range(20, SCENE, 88):
        pen.line(((x, -10), (x, HORIZON)), 4, WALL_GROUT)
    for y in range(8, HORIZON, 88):
        pen.line(((-10, y), (SCENE + 10, y)), 4, WALL_GROUT)

    # Faixa decorada com corações.
    pen.shape(rect(-10, 530, SCENE + 10, 584), BAND, 6)
    for x in range(40, SCENE, 92):
        pen.shape(heart(x, 556, 15), PINK_LIGHT, 4)

    # Rodapé e piso.
    _floor(pen)
    pen.shape(rect(-10, 606, SCENE + 10, HORIZON), WHITE, 7)

    # Espelho oval.
    pen.shape(ellipse(548, 262, 116, 146), GOLD, 9)
    pen.shape(ellipse(548, 262, 94, 124), MIRROR, 6)
    pen.line(((492, 250), (548, 176)), 13, WHITE)
    pen.line(((506, 292), (530, 260)), 8, WHITE)

    # Prateleira com o patinho e as duas escovas.
    pen.shape(rect(432, 442, 668, 460), WOOD, 6)
    pen.shape(ellipse(486, 424, 33, 19), DUCK, 6)
    pen.dot((508, 398), 19, DUCK, 6)
    pen.shape(((523, 394), (545, 399), (524, 408)), BEAK, 5)
    pen.dot((513, 393), 4, BLACK, 0)
    pen.line(((476, 424), (490, 431), (504, 422)), 5)
    pen.limb(((600, 412), (584, 366)), 7, SHIRT_GREEN, 4)
    pen.limb(((622, 412), (642, 366)), 7, PINK, 4)
    pen.shape(((586, 398), (638, 398), (632, 442), (592, 442)), (170, 150, 220), 6)

    # Toalhas do casal (curtas, para o vaso da fase 3 não passar por cima).
    pen.limb(((728, 218), (984, 218)), 10, SILVER, 5)
    his = ((750, 212), (842, 212), (846, 364), (746, 364))
    pen.shape(his, SHIRT_GREEN, 0)
    for y in (304, 332):
        pen.line(((752, y), (840, y)), 12, SHIRT_STRIPE)
    pen.line(his + (his[0],), 7)
    hers = ((872, 212), (962, 212), (968, 352), (866, 352))
    pen.shape(hers, DRESS, 7)
    for spot in ((894, 238), (938, 252), (906, 280), (944, 306), (886, 318), (922, 330)):
        pen.dot(spot, 7, DRESS_DOT, 0)

    # Tapete, sob os pés do marido.
    pen.shape(ellipse(292, 794, 215, 52), PINK, 7)
    pen.shape(ellipse(292, 794, 170, 36), PINK_LIGHT, 4)
    pen.shape(heart(292, 794, 20), PINK, 4)
    pen.save(IMG / "Bathroom.png", 2)


def toilet():
    """Mesmo contorno do vaso original (674x800), que define a colisão."""
    ceramic, shade = (250, 251, 252), (210, 224, 232)
    seat, seat_light = (66, 170, 176), (156, 218, 220)
    edge = 24
    pen = Pen(0, 0, 674, 800, 3)

    # Cano atrás da bacia.
    pen.shape(
        ((446, 452), (570, 440), (564, 500), (532, 540), (486, 562), (430, 566),
         (438, 516), (478, 506), (503, 480), (508, 456)),
        SILVER, edge,
    )
    # Caixa de descarga e botão.
    pen.shape(
        ((482, 44), (612, 40), (630, 52), (648, 100), (646, 180), (630, 222),
         (622, 390), (610, 420), (578, 436), (540, 442), (446, 442), (480, 90)),
        ceramic, edge,
    )
    pen.line(((606, 220), (598, 386), (566, 410)), 18, shade)
    pen.shape(((546, 94), (580, 92), (586, 102), (582, 136), (548, 140), (542, 128)),
              GOLD, 16)
    # Tampa levantada.
    pen.shape(
        ((420, 42), (444, 18), (466, 20), (484, 40), (492, 86), (490, 250),
         (478, 320), (466, 362), (450, 374), (434, 362), (416, 300), (408, 256),
         (408, 96)),
        seat, edge,
    )
    pen.line(((438, 80), (436, 240), (448, 310)), 15, seat_light)
    # Bacia.
    pen.shape(
        ((48, 450), (462, 450), (450, 500), (432, 548), (396, 574), (372, 608),
         (366, 650), (364, 740), (354, 766), (326, 774), (268, 780), (176, 780),
         (130, 772), (114, 758), (122, 746), (156, 728), (180, 706), (188, 684),
         (184, 660), (168, 636), (108, 610), (72, 580), (54, 546), (46, 500)),
        ceramic, edge,
    )
    pen.line(((424, 500), (404, 540), (356, 590), (336, 650), (332, 742)), 22, shade)
    pen.line(((88, 510), (100, 548), (136, 578)), 18, WHITE)
    # Assento.
    pen.shape(
        ((20, 420), (30, 400), (58, 388), (96, 380), (142, 380), (322, 384),
         (362, 390), (448, 388), (472, 400), (482, 422), (472, 448), (450, 462),
         (420, 466), (102, 466), (50, 462), (24, 448), (18, 434)),
        seat, edge,
    )
    pen.line(((60, 410), (130, 404), (300, 408)), 15, seat_light)
    pen.save(IMG / "Toilet.png", 3)


# --- acampamento do casal -------------------------------------------------

SKY_TOP, SKY_LOW = (26, 28, 66), (96, 68, 122)
PINE = (36, 50, 82)
DIRT, DIRT_DARK = (150, 96, 58), (112, 70, 44)
STONE, STONE_LIGHT = (178, 160, 150), (222, 210, 200)
GRASS, GRASS_LOW, GRASS_DARK = (88, 176, 84), (70, 150, 76), (46, 108, 58)
MOONLIGHT = (255, 238, 170)
LEAF, LEAF_DARK = (62, 190, 66), (36, 132, 50)
TENT, TENT_DARK = (240, 136, 46), (190, 92, 30)

# Contornos copiados do cenário original, que as colisões acompanham.
CLIFF = (
    (-20, 500), (496, 455), (487, 520), (486, 690), (495, 780), (508, 865),
    (520, 905), (520, 1050), (-20, 1050),
)
UPPER_GRASS = (
    (-20, 364), (95, 364), (130, 378), (210, 378), (235, 372), (275, 373),
    (330, 381), (430, 381), (475, 371), (510, 371), (542, 377), (561, 392),
    (558, 412), (545, 426), (500, 452), (465, 467), (420, 472), (385, 487),
    (370, 522), (340, 531), (300, 520), (240, 495), (215, 509), (170, 497),
    (150, 520), (110, 515), (90, 524), (-20, 524),
)
LOWER_GRASS = (
    (160, 1050), (160, 986), (176, 975), (286, 975), (302, 950), (322, 940),
    (350, 940), (340, 915), (356, 890), (440, 875), (476, 884), (492, 900),
    (522, 884), (546, 870), (576, 865), (616, 880), (690, 886), (730, 870),
    (750, 877), (782, 873), (866, 880), (1050, 880), (1050, 1050),
)


def flower(pen, x, y, color, size=7):
    for angle in range(0, 360, 72):
        petal = Vector2(size, 0).rotate(angle)
        pen.dot((x + petal.x, y + petal.y), size * 0.8, color, 3)
    pen.dot((x, y), size * 0.7, GOLD, 3)


def tuft(pen, x, y):
    for dx, dy in ((-14, -18), (0, -26), (15, -17)):
        pen.line(((x, y), (x + dx, y + dy)), 6, GRASS_DARK)


def sparkle(pen, x, y, size, color):
    small = size * 0.25
    pen.shape(
        ((x, y - size), (x + small, y - small), (x + size, y),
         (x + small, y + small), (x, y + size), (x - small, y + small),
         (x - size, y), (x - small, y - small)),
        color, 0,
    )


def gradient(pen, top, low):
    scale = pen.factor
    for y in range(SCENE):
        color = pygame.Color(*top).lerp(low, y / SCENE)
        pygame.draw.rect(pen.surface, color, (0, y * scale, SCENE * scale, scale))


def forest():
    pen = Pen(0, 0, SCENE, SCENE, 2)
    gradient(pen, SKY_TOP, SKY_LOW)

    chance = random.Random(5)
    for _ in range(80):
        spot = (chance.uniform(0, SCENE), chance.uniform(0, 780))
        pen.dot(spot, chance.uniform(1.2, 3), (240, 240, 255), 0)
    for x, y, size in ((120, 250, 14), (400, 120, 11), (905, 300, 15), (610, 560, 10)):
        sparkle(pen, x, y, size, WHITE)

    # Lua crescente (o fundo aparece espelhado em duas fases).
    outer = ellipse(700, 250, 62, 62, 30, 50, 310)
    inner = ellipse(738, 250, 46, 49, 30, 284, 76)
    pen.shape(outer + inner, MOONLIGHT, 7)

    # Pinheiros ao longe.
    for x, height in ((560, 190), (650, 270), (740, 200), (815, 310), (905, 230),
                      (985, 290), (455, 150), (60, 120)):
        base = 930
        for level, wide in enumerate((78, 62, 46)):
            top = base - height * (0.45 + 0.275 * level)
            bottom = base - height * 0.27 * level
            pen.shape(((x, top), (x + wide, bottom), (x - wide, bottom)), PINE, 0)

    # Barranco.
    pen.shape(CLIFF, DIRT, 9)
    for x, y, rx, ry in ((90, 610, 34, 20), (300, 590, 22, 14), (190, 730, 44, 26),
                         (400, 780, 30, 19), (80, 860, 26, 17), (350, 680, 16, 11),
                         (250, 900, 36, 22)):
        pen.shape(ellipse(x, y, rx, ry), STONE, 6)  # pedras
        pen.line(ellipse(x, y, rx * 0.6, ry * 0.55, 10, 200, 290), 5, STONE_LIGHT)
    for path in (((140, 525), (150, 575), (130, 625), (146, 660)),
                 ((372, 530), (360, 580), (384, 620)),
                 ((455, 470), (440, 540), (452, 600), (436, 640))):
        pen.line(path, 8, DIRT_DARK)

    # Gramados.
    pen.shape(UPPER_GRASS, GRASS, 9)
    for x, y in ((40, 450), (120, 405), (235, 470), (300, 410), (420, 440), (505, 410)):
        tuft(pen, x, y)
    for x, y, color in ((70, 400, PINK_LIGHT), (200, 430, WHITE), (350, 460, PINK),
                        (455, 405, WHITE)):
        flower(pen, x, y, color)
    pen.shape(LOWER_GRASS, GRASS_LOW, 9)
    for x, y in ((420, 935), (560, 960), (655, 925), (790, 990), (925, 935),
                 (300, 1000), (1000, 985), (510, 1005)):
        tuft(pen, x, y)
    for x, y, color in ((470, 970, WHITE), (700, 985, PINK_LIGHT), (880, 975, WHITE),
                        (990, 915, PINK), (600, 910, PINK_LIGHT)):
        flower(pen, x, y, color)

    # Vaga-lumes.
    for x, y in ((600, 430), (880, 520), (690, 700), (960, 720), (560, 790), (230, 270)):
        halo = pygame.Surface((52, 52), pygame.SRCALPHA)
        pygame.draw.circle(halo, (255, 240, 120, 60), (26, 26), 26)
        pen.surface.blit(halo, halo.get_rect(center=pen.at((x, y))))
        pen.dot((x, y), 4, (255, 245, 150), 0)
    pen.save(IMG / "Forest.png", 2)


def bush():
    """Moita redonda, do mesmo tamanho da original (530x408)."""
    pen = Pen(0, 0, 530, 408, 3)
    clumps = ((135, 245, 100), (265, 165, 128), (398, 238, 105), (188, 168, 88),
              (346, 156, 94), (104, 298, 70), (432, 300, 72), (265, 280, 112),
              (170, 308, 80), (368, 308, 84))
    for x, y, radius in clumps:  # primeiro o contorno de tudo, depois o miolo
        pen.dot((x, y), radius + 13, BLACK, 0)
    for x, y, radius in clumps:
        pen.dot((x, y), radius, LEAF, 0)
    for x, y in ((150, 190), (250, 100), (360, 200), (210, 290), (330, 300),
                 (110, 270), (420, 280), (290, 215), (200, 130), (355, 108)):
        pen.line(ellipse(x, y, 30, 22, 14, 20, 160), 9, LEAF_DARK)
    for x, y, color in ((128, 232, PINK_LIGHT), (258, 150, WHITE), (392, 205, PINK),
                        (286, 330, WHITE), (180, 335, PINK), (425, 325, PINK_LIGHT),
                        (225, 225, PINK)):
        flower(pen, x, y, color, 15)
    pen.save(IMG / "Bush.png", 3)


# Enfeites em pé. A imagem sai com o dobro do tamanho em que aparece no jogo.

def save_enlarged(pen, name, grow):
    """Salva o desenho ampliado `grow` vezes (traços inclusos)."""
    size = [round(side * grow / pen.factor) for side in pen.surface.get_size()]
    image = pygame.transform.smoothscale(pen.surface, size)
    pygame.image.save(image, str(IMG / f"{name}.png"))


def tent():
    pen = Pen(0, 0, 380, 290, 4)
    pen.line(((190, 30), (20, 272)), 6, (230, 222, 200))
    pen.line(((190, 30), (360, 272)), 6, (230, 222, 200))
    pen.line(((190, 52), (190, 12)), 10, BLACK)
    pen.shape(((190, 40), (332, 272), (48, 272)), TENT, 12)
    pen.shape(((190, 40), (332, 272), (262, 272)), TENT_DARK, 10)
    pen.shape(((172, 100), (232, 272), (112, 272)), (70, 36, 40), 10)
    pen.shape(((172, 100), (134, 272), (112, 272)), GOLD, 8)
    pen.shape(heart(236, 148, 17), PINK, 6)
    save_enlarged(pen, "Tent", 1.95)


def campfire():
    pen = Pen(0, 0, 200, 220, 4)
    pen.shape(((100, 18), (128, 62), (150, 90), (160, 130), (146, 165), (100, 180),
               (56, 166), (40, 132), (52, 92), (70, 112), (74, 68)),
              (244, 122, 32), 10)
    pen.shape(((102, 78), (124, 112), (130, 144), (116, 166), (86, 166), (72, 142),
               (82, 112), (92, 128)), (255, 212, 60), 0)
    pen.limb(((34, 160), (166, 198)), 22, WOOD, 9)
    pen.limb(((166, 160), (34, 198)), 22, WOOD, 9)
    for x in (30, 66, 134, 170):
        pen.shape(ellipse(x, 202, 22, 14), (150, 150, 168), 8)
    save_enlarged(pen, "Campfire", 1.8)


def backpack():
    pen = Pen(0, 0, 150, 170, 3)
    pen.line(ellipse(75, 40, 28, 28, 18, 180, 360), 12)
    pen.shape(((30, 44), (48, 32), (102, 32), (120, 44), (128, 152), (112, 160),
               (38, 160), (22, 152)), (210, 60, 62), 10)
    pen.shape(((40, 96), (110, 96), (114, 146), (36, 146)), (168, 40, 48), 8)
    pen.line(((54, 96), (96, 96)), 9, GOLD)
    pen.limb(((36, 26), (114, 26)), 22, (80, 150, 200), 8)  # saco de dormir
    pen.save(IMG / "Backpack.png", 3)


# --- lua de mel -----------------------------------------------------------

SPACE_TOP, SPACE_LOW = (12, 14, 44), (56, 40, 104)
MOON_ROCK, MOON_SHADE = (176, 168, 196), (134, 124, 160)
MOON_SHINE = (214, 208, 230)
OCEAN, LAND = (64, 140, 224), (88, 178, 96)
HULL, HULL_RED = (244, 244, 248), (224, 66, 84)

# Contorno do solo copiado do cenário original, que as colisões acompanham.
MOON_GROUND = (
    (-20, 615), (85, 596), (95, 560), (115, 537), (190, 528), (215, 530),
    (230, 550), (243, 578), (300, 574), (445, 568), (460, 545), (480, 540),
    (540, 540), (555, 550), (565, 568), (720, 568), (890, 575), (905, 555),
    (925, 538), (995, 538), (1015, 555), (1024, 580), (1044, 590), (1044, 1044),
    (-20, 1044),
)


def moon():
    pen = Pen(0, 0, SCENE, SCENE, 2)
    gradient(pen, SPACE_TOP, SPACE_LOW)

    chance = random.Random(9)
    for _ in range(130):
        spot = (chance.uniform(0, SCENE), chance.uniform(0, SCENE))
        pen.dot(spot, chance.uniform(1.0, 2.8), (236, 236, 255), 0)
    for x, y, size, color in (
        (420, 160, 14, WHITE), (910, 430, 16, PINK_LIGHT), (110, 360, 12, WHITE),
        (560, 470, 10, MOONLIGHT), (860, 220, 9, WHITE), (330, 330, 11, PINK_LIGHT),
    ):
        sparkle(pen, x, y, size, color)

    # A Terra ao fundo (o fundo aparece de cabeça para baixo na fase 8).
    def globe(points):
        return [(x - 230, y - 5) for x, y in points]

    pen.dot((470, 285), 92, OCEAN, 9)
    for land in (
        ((642, 250), (668, 222), (708, 226), (700, 252), (722, 268), (694, 290),
         (680, 330), (660, 308), (668, 282), (640, 274)),
        ((730, 306), (762, 296), (774, 320), (752, 350), (726, 338)),
        ((734, 224), (756, 232), (750, 248), (730, 240)),
    ):
        pen.shape(globe(land), LAND, 5)
    for cloud in (((628, 312), (660, 316), (690, 308)),
                  ((716, 262), (752, 268), (778, 258))):
        pen.line(globe(cloud), 9, WHITE)

    # Solo lunar, com as três crateras do horizonte.
    pen.shape(MOON_GROUND, MOON_ROCK, 9)
    for x, y, rx in ((155, 549, 38), (510, 556, 30), (958, 556, 34)):
        pen.shape(ellipse(x, y, rx, 10), MOON_SHADE, 6)
    for x, y, rx, ry in (
        (28, 716, 34, 17), (274, 648, 25, 17), (452, 686, 33, 19),
        (834, 704, 36, 19), (556, 838, 40, 20), (818, 874, 36, 20),
        (272, 936, 62, 21), (1018, 786, 24, 20), (690, 970, 44, 18),
    ):
        pen.shape(ellipse(x, y, rx, ry), MOON_SHADE, 6)
        pen.line(ellipse(x, y, rx * 0.7, ry * 0.55, 12, 25, 155), 5, MOON_SHINE)

    # Pegadas do casal, lado a lado.
    for index in range(3):
        x = 110 + index * 92
        for dy in (0, 26):
            pen.shape(ellipse(x + dy * 0.9, 770 + dy + (index % 2) * 8, 15, 8),
                      MOON_SHADE, 3)
    # Coração riscado na poeira e pétalas.
    outline = heart(700, 790, 46)
    pen.line([(x, 790 + (y - 790) * 0.6) for x, y in outline + outline[:1]], 7, PINK)
    for _ in range(14):
        x, y = chance.uniform(20, SCENE - 20), chance.uniform(610, 1000)
        angle = chance.uniform(0, 180)
        petal = [Vector2(x, y) + (Vector2(px, py) - (x, y)).rotate(angle)
                 for px, py in ellipse(x, y, 9, 5, 12)]
        pen.shape(petal, PINK if chance.random() < 0.5 else PINK_LIGHT, 2)
    pen.save(IMG / "Moon.png", 2)


def crater():
    """Mesmo contorno da cratera original (530x408), com a boca em coração."""
    pen = Pen(0, 0, 530, 408, 3)
    body = ((96, 102), (132, 84), (210, 74), (320, 76), (406, 90), (440, 120),
            (454, 196), (476, 262), (506, 304), (490, 334), (430, 348), (112, 348),
            (52, 336), (36, 306), (62, 262), (80, 180), (84, 126))
    pen.shape(body, MOON_ROCK, 18)
    pen.line(((120, 200), (104, 262), (82, 300)), 12, MOON_SHINE)
    for x, y, rx, ry in ((170, 270, 26, 17), (372, 244, 20, 14), (300, 308, 30, 15)):
        pen.shape(ellipse(x, y, rx, ry), MOON_SHADE, 8)
    # Boca: um coração achatado, visto de lado.
    shape = heart(265, 122, 150)
    flat = [(x, 122 + (y - 122) * 0.34) for x, y in shape]
    pen.shape(flat, (58, 34, 66), 0)
    pen.line(flat + flat[:1], 30, BLACK)
    pen.line(flat + flat[:1], 12, PINK)
    pen.save(IMG / "Crater.png", 3)


def rocket():
    """Foguete de recém-casados, com latinhas amarradas."""
    pen = Pen(0, 0, 420, 620, 4)
    string = (232, 226, 210)
    for end in ((356, 566), (388, 516), (318, 590)):
        pen.line(((214, 470), ((214 + end[0]) / 2, end[1] - 8), end), 5, string)
        x, y = end
        pen.shape(rect(x - 18, y - 6, x + 18, y + 24), SILVER, 7)
        pen.line(((x - 14, y + 8), (x + 14, y + 8)), 5, (140, 150, 164))
    # Aletas, corpo, bico e janela.
    pen.shape(((92, 360), (26, 470), (40, 520), (112, 470)), HULL_RED, 11)
    pen.shape(((236, 360), (302, 470), (288, 520), (216, 470)), HULL_RED, 11)
    pen.shape(((164, 20), (206, 66), (236, 130), (252, 220), (250, 330), (230, 440),
               (214, 478), (114, 478), (98, 440), (78, 330), (76, 220), (92, 130),
               (122, 66)), HULL, 12)
    pen.shape(((164, 20), (206, 66), (230, 116), (98, 116), (122, 66)), HULL_RED, 11)
    pen.shape(rect(122, 478, 206, 504), (130, 138, 156), 10)
    pen.dot((164, 202), 44, GOLD, 10)
    pen.dot((164, 202), 28, (150, 214, 244), 8)
    pen.line(((150, 196), (166, 182)), 8, WHITE)
    pen.shape(heart(164, 330, 42), PINK, 10)
    save_enlarged(pen, "Rocket", 1.45)


def balloons():
    pen = Pen(0, 0, 300, 420, 4)
    knot = (152, 392)
    bunch = ((92, 122, 60, PINK), (212, 108, 58, DRESS), (156, 206, 56, PINK_LIGHT))
    for x, y, size, _ in bunch:
        pen.line(((x, y + size * 0.9), knot), 5, (232, 226, 240))
    for x, y, size, color in bunch:
        pen.shape(heart(x, y, size), color, 10)
        pen.line(((x - size * 0.55, y - size * 0.15), (x - size * 0.3, y - size * 0.42)),
                 10, WHITE)
    pen.shape(ellipse(knot[0], knot[1], 16, 10), GOLD, 8)
    save_enlarged(pen, "Balloons", 1.45)


def helmet():
    """Capacete de vidro: a bolha fica no centro da imagem (raio 140)."""
    pen = Pen(0, 0, 340, 340, 3)
    bubble = ellipse(170, 170, 140, 140, 60)
    pen.shape(bubble, (186, 228, 255, 62), 0)
    pen.line(bubble, 15)
    pen.line(ellipse(170, 170, 112, 112, 20, 195, 250), 17, (255, 255, 255, 210))
    pen.line(ellipse(170, 170, 112, 112, 4, 262, 272), 13, (255, 255, 255, 210))
    # Gola que prende o vidro ao traje.
    pen.shape(
        ((92, 286), (122, 298), (170, 304), (218, 298), (248, 286), (240, 322),
         (210, 334), (130, 334), (100, 322)),
        HULL, 12,
    )
    pen.line(((120, 318), (220, 318)), 9, HULL_RED)
    pen.save(IMG / "Helmet.png", 3)


def oxygen_tank():
    """Cilindro nas costas, com a mangueira que sobe até o capacete."""
    pen = Pen(0, 0, 160, 300, 3)
    pen.limb(((60, 86), (62, 34), (96, 18), (150, 20)), 12, (120, 128, 148), 8)
    pen.shape(rect(44, 64, 78, 90), SILVER, 10)
    pen.shape(
        ((22, 106), (34, 90), (60, 84), (88, 90), (100, 106), (100, 266), (88, 284),
         (60, 290), (34, 284), (22, 266)),
        HULL, 12,
    )
    pen.shape(rect(22, 140, 100, 176), HULL_RED, 9)
    pen.line(((42, 196), (42, 256)), 11, MOON_SHINE)
    pen.save(IMG / "Tank.png", 3)


def main():
    pygame.init()
    pygame.display.set_mode((1, 1))
    bathroom()
    toilet()
    forest()
    bush()
    tent()
    campfire()
    backpack()
    moon()
    crater()
    rocket()
    balloons()
    helmet()
    oxygen_tank()
    print("Cenários gerados em", IMG)


if __name__ == "__main__":
    main()
