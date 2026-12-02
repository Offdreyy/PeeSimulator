"""Gera os desenhos do casal, o logo, o ícone e o som do tapa.

    python tools/gerar_arte.py

Sobrescreve assets/img/{Wife,WifeArm,CharUpper,CharBottom,Logo,icon}.png, as
versões Happy de Wife, WifeArm e CharUpper, e assets/sfx/{Tapa,Beijo}.wav.
"""

import math
import os
import random
import struct
import sys
import wave
from pathlib import Path

os.environ["SDL_VIDEODRIVER"] = "dummy"
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import pygame  # noqa: E402
from pygame.math import Vector2  # noqa: E402

from peesimulator import esposa, recursos  # noqa: E402
from peesimulator.arte import tracar  # noqa: E402
from peesimulator.personagem import Personagem  # noqa: E402

IMG = ROOT / "assets" / "img"
SFX = ROOT / "assets" / "sfx"
SUPER = 4  # desenha 4x maior e reduz, para suavizar as bordas

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
HAIR = (110, 62, 30)
DRESS = (222, 62, 112)
DRESS_DOT = (255, 190, 212)
ROLLER = (120, 205, 235)
LIPS = (200, 30, 40)
BLUSH = (255, 150, 160)
SLIPPER = (45, 120, 215)
STRAP = (255, 214, 40)
YELLOW = (229, 190, 22)
PUDDLE = (255, 240, 170)
NAVY = (26, 26, 40)
SHIRT = (46, 158, 108)
STRIPE = (214, 240, 222)
JEANS = (62, 92, 150)
JEANS_SHADE = (44, 66, 112)
LEATHER = (128, 80, 42)
HAIR_DARK = (52, 38, 32)
HAIR_SHINE = (112, 88, 74)
LINE = 9  # espessura do contorno, em coordenadas do jogo


class Pen:
    """Desenha em coordenadas do jogo numa superfície ampliada."""

    def __init__(self, left, top, width, height, factor):
        self.origin = Vector2(left, top)
        self.factor = factor
        self.surface = pygame.Surface(
            (width * factor, height * factor), pygame.SRCALPHA
        )

    def at(self, point):
        return (Vector2(point) - self.origin) * self.factor

    def line(self, points, width=LINE, color=BLACK):
        tracar(self.surface, color, [self.at(p) for p in points], width * self.factor)

    def shape(self, points, fill, width=LINE):
        pygame.draw.polygon(self.surface, fill, [self.at(p) for p in points])
        if width:
            self.line(list(points) + [points[0]], width)

    def dot(self, center, radius, fill, width=LINE):
        if width:
            pygame.draw.circle(
                self.surface, BLACK, self.at(center), (radius + width / 2) * self.factor
            )
            radius -= width / 2
        pygame.draw.circle(self.surface, fill, self.at(center), radius * self.factor)

    def limb(self, points, thickness=17, color=WHITE, edge=LINE):
        """Braço ou perna: traço grosso com contorno."""
        self.line(points, thickness + 2 * edge - 2)
        self.line(points, thickness, color)

    def save(self, path, shrink):
        size = (self.surface.get_width() // shrink, self.surface.get_height() // shrink)
        pygame.image.save(pygame.transform.smoothscale(self.surface, size), str(path))


def ellipse(cx, cy, rx, ry, steps=48, start=0, end=360):
    return [
        (cx + rx * math.cos(a), cy + ry * math.sin(a))
        for a in (
            math.radians(start + (end - start) * i / steps) for i in range(steps + 1)
        )
    ]


def wife_body(happy=False):
    # Imagem em escala 2x das coordenadas do jogo: caixa x -110..90, y -285..165.
    pen = Pen(-110, -285, 200, 450, 2 * SUPER)

    # Braço de trás, com a mão na cintura.
    pen.limb(((-14, -118), (-62, -78), (-24, -42)))

    # Pernas e sapatos.
    for x in (-20, 14):
        pen.limb(((x, 40), (x, 138)), 15)
        pen.shape(ellipse(x + 12, 142, 22, 10), DRESS)

    # Vestido.
    dress = ((-24, -142), (18, -142), (30, -108), (16, -52), (52, 58),
             (20, 70), (-18, 64), (-58, 60), (-26, -52), (-36, -108))
    pen.shape(dress, DRESS)
    for dot in ((-6, -112), (12, -84), (-18, -20), (14, 6), (-34, 34), (2, 44), (30, 40)):
        pen.dot(dot, 6, DRESS_DOT, 0)
    pen.line(((-25, -52), (16, -52)), 8)

    # Cabelo atrás da cabeça, com coque.
    pen.dot((-46, -222), 24, HAIR)
    pen.shape(ellipse(-12, -204, 45, 50), HAIR)

    # Rosto.
    pen.shape(ellipse(6, -194, 35, 44), WHITE)
    # Franja e topo.
    pen.shape(
        ((-34, -214), (-24, -240), (2, -250), (30, -240), (40, -222),
         (18, -229), (-6, -224), (-22, -204), (-30, -190)),
        HAIR,
    )
    # Bobes.
    for x, y in ((-22, -248), (4, -258), (30, -247)):
        pen.shape(ellipse(x, y, 15, 11), ROLLER, 7)

    if happy:  # olho fechado de contente, bochecha corada e biquinho
        pen.line(((6, -218), (19, -224), (33, -218)), 7)
        pen.line(((11, -199), (20, -206), (29, -199)), 7)
        pen.dot((8, -181), 9, BLUSH, 0)
        pen.shape(ellipse(36, -171, 10, 10), LIPS, 6)
    else:  # cara de brava
        pen.line(((6, -216), (33, -203)), 8)
        pen.dot((20, -196), 6, BLACK, 0)
        pen.shape(ellipse(24, -170, 12, 9), LIPS, 6)
    # Brinco.
    pen.dot((-14, -178), 9, STRAP, 6)
    pen.save(IMG / ("WifeHappy.png" if happy else "Wife.png"), SUPER)


def wife_arm(happy=False):
    # Ombro em (20, 50) numa caixa de 200 x 100; o braço aponta para a direita.
    pen = Pen(0, 0, 200, 100, 2 * SUPER)
    pen.limb(((20, 50), (58, 56), (92, 50)))
    if happy:  # mão aberta, sem o chinelo
        pen.limb(((94, 46), (106, 34)), 8, WHITE, 6)  # polegar
        pen.dot((98, 50), 17, WHITE)
        pen.save(IMG / "WifeArmHappy.png", SUPER)
        return
    sole = ((88, 36), (112, 24), (140, 28), (168, 22), (186, 32), (192, 50),
            (186, 68), (168, 78), (140, 72), (112, 76), (88, 64), (82, 50))
    pen.shape(sole, SLIPPER)
    pen.line(((172, 50), (132, 30)), 16)
    pen.line(((172, 50), (132, 70)), 16)
    pen.line(((172, 50), (132, 30)), 8, STRAP)
    pen.line(((172, 50), (132, 70)), 8, STRAP)
    pen.dot((172, 50), 6, STRAP, 5)
    pen.dot((93, 50), 15, WHITE)  # mão
    pen.save(IMG / "WifeArm.png", SUPER)


# --- marido ---------------------------------------------------------------

# As duas imagens mantêm o tamanho das originais (226x564 e 186x356), porque o
# jogo calcula a mira e a posição do tronco e das pernas a partir delas. As
# coordenadas abaixo são pixels da imagem, o dobro das do jogo.
EDGE = 2 * LINE


def husband_upper(happy=False):
    pen = Pen(0, 0, 226, 564, SUPER)

    pen.limb(((96, 188), (96, 244)), 26, WHITE, EDGE)  # pescoço

    # Camiseta listrada e, embaixo, o quadril da calça com o cinto.
    shirt = ((56, 242), (78, 232), (132, 232), (146, 254), (146, 360), (140, 420),
             (146, 468), (42, 474), (32, 400), (32, 300), (40, 262))
    pen.shape(shirt, SHIRT, 0)
    for height in (322, 372, 422):
        pen.line(((40, height + 4), (138, height - 4)), 20, STRIPE)
    pen.line(shirt + (shirt[0],), EDGE)  # contorno por cima das listras
    hips = ((42, 470), (146, 464), (150, 502), (132, 530), (88, 532), (52, 510))
    pen.shape(hips, JEANS, EDGE)
    pen.line(((44, 472), (144, 466)), 24, BLACK)
    pen.line(((46, 472), (142, 466)), 10, LEATHER)
    pen.line(((80, 238), (100, 264), (122, 238)), 14)  # gola

    # Braço: antebraço, manga curta e mão. Contente, ele deixa o braço solto.
    if happy:
        pen.limb(((78, 350), (78, 420), (92, 476)), 34, WHITE, EDGE)
        pen.limb(((74, 296), (78, 366)), 48, SHIRT, EDGE)
        pen.dot((94, 486), 28, WHITE, EDGE)
    else:
        pen.limb(((94, 340), (124, 424), (170, 498)), 34, WHITE, EDGE)
        pen.limb(((76, 296), (102, 362)), 48, SHIRT, EDGE)
        pen.dot((172, 506), 33, WHITE, EDGE)
        pen.line(((166, 494), (192, 504)), 10)

    # Cabeça.
    pen.shape(ellipse(98, 116, 68, 80), WHITE, EDGE)
    pen.shape(
        ((34, 142), (26, 92), (40, 54), (68, 32), (86, 36), (104, 18), (118, 30),
         (142, 20), (146, 38), (168, 52), (176, 80), (150, 70), (128, 80),
         (108, 70), (86, 80), (80, 112), (62, 122), (52, 150)),
        HAIR_DARK, EDGE - 4,
    )
    pen.line(((62, 56), (90, 44), (122, 46)), 8, HAIR_SHINE)
    pen.shape(ellipse(66, 140, 14, 21), WHITE, 11)  # orelha
    pen.line(ellipse(70, 141, 5, 9, 12, 70, 290), 6)

    # Óculos escuros e boca.
    pen.line(((82, 128), (112, 112), (168, 112)), 14)
    pen.shape(((112, 108), (170, 108), (166, 134), (146, 144), (124, 136)), BLACK, 12)
    pen.line(((132, 118), (150, 116)), 7, WHITE)
    if happy:  # sorriso e bochecha corada
        pen.dot((98, 160), 16, BLUSH, 0)
        pen.line(((110, 164), (124, 178), (144, 166)), 14)
        pen.save(IMG / "CharUpperHappy.png", SUPER)
    else:
        pen.line(((112, 170), (136, 167)), 16)
        pen.save(IMG / "CharUpper.png", SUPER)


def husband_legs():
    pen = Pen(0, 0, 186, 356, SUPER)
    pen.shape(((26, 25), (112, 25), (114, 266), (24, 266)), JEANS, EDGE)
    pen.line(((68, 62), (70, 244)), 8, JEANS_SHADE)
    shoe = ((24, 258), (112, 252), (138, 256), (160, 278), (170, 304), (168, 320),
            (146, 330), (60, 332), (26, 318))
    pen.shape(shoe, LEATHER, EDGE)
    pen.line(((30, 306), (164, 308)), 10)  # sola
    pen.line(((96, 266), (122, 284)), 8, STRIPE)  # cadarço
    pen.save(IMG / "CharBottom.png", SUPER)


# --- logo -----------------------------------------------------------------

_BOWL = ((0, 0), (0.65, 0), (0.93, 0.09), (1, 0.27), (0.9, 0.45), (0.62, 0.54), (0, 0.55))
_ROUND = tuple(
    (0.5 + 0.5 * math.cos(math.tau * i / 28), 0.5 + 0.5 * math.sin(math.tau * i / 28))
    for i in range(29)
)
LETTERS = {  # (largura relativa à altura, traços)
    "P": (0.54, (((0, 1), (0, 0)), _BOWL)),
    "E": (0.48, (((1, 0), (0, 0), (0, 1), (1, 1)), ((0, 0.5), (0.8, 0.5)))),
    "S": (0.52, (((1, 0.13), (0.72, 0), (0.28, 0), (0, 0.15), (0.03, 0.36),
                  (0.3, 0.47), (0.72, 0.54), (0.98, 0.67), (1, 0.85), (0.72, 1),
                  (0.28, 1), (0, 0.87)),)),
    "I": (0.04, (((0.5, 0), (0.5, 1)),)),
    "M": (0.78, (((0, 1), (0.06, 0), (0.5, 0.62), (0.94, 0), (1, 1)),)),
    "U": (0.55, (((0, 0), (0, 0.7), (0.16, 0.93), (0.5, 1), (0.84, 0.93),
                  (1, 0.7), (1, 0)),)),
    "L": (0.45, (((0, 0), (0, 1), (1, 1)),)),
    "A": (0.66, (((0, 1), (0.5, 0), (1, 1)), ((0.2, 0.67), (0.8, 0.67)))),
    "T": (0.6, (((0, 0), (1, 0)), ((0.5, 0), (0.5, 1)))),
    "O": (0.62, (_ROUND,)),
    "R": (0.52, (((0, 1), (0, 0)), _BOWL, ((0.4, 0.55), (1, 1)))),
}


def word(pen, text, center_x, top, height, fill_width, color):
    """Letras gordinhas, com contorno preto, brilho e um leve balanço."""
    outline = fill_width + 20
    gap = outline - 5
    width = sum(LETTERS[c][0] * height for c in text) + gap * (len(text) - 1)
    left = center_x - width / 2
    for index, char in enumerate(text):
        ratio, strokes = LETTERS[char]
        tilt = (-5, 4, -2, 5, -4, 3)[index % 6]
        lift = (0, -7, 3, -4, 5, -2)[index % 6]
        middle = Vector2(left + ratio * height / 2, top + height / 2 + lift)
        paths = [
            [
                middle + Vector2((x - 0.5) * ratio * height, (y - 0.5) * height).rotate(tilt)
                for x, y in points
            ]
            for points in strokes
        ]
        for path in paths:
            pen.line(path, outline)
        for path in paths:
            pen.line(path, fill_width, color)
        # Brilho: um risco branco no alto do primeiro traço.
        start, end = paths[0][0], paths[0][1]
        if end.y > start.y:
            start, end = end, start
        side = Vector2(-fill_width * 0.2, 0)
        pen.line(
            (start.lerp(end, 0.62) + side, start.lerp(end, 0.86) + side),
            fill_width * 0.26, WHITE,
        )
        left += ratio * height + gap


def title(pen):
    puddle = ((70, 306), (120, 284), (420, 276), (700, 282), (880, 276),
              (935, 306), (850, 326), (640, 320), (430, 334), (190, 324), (105, 332))
    pen.shape(puddle, PUDDLE, 12)
    word(pen, "PEE", 480, 28, 150, 34, YELLOW)
    word(pen, "SIMULATOR", 480, 212, 96, 23, NAVY)


def beating_scene(canvas):
    """O marido erra o vaso e leva uma chinelada."""
    husband = Personagem((470, 640))
    husband.ativo = False
    husband.balanco = 17
    floor = pygame.Surface(canvas.get_size(), pygame.SRCALPHA)
    pygame.draw.ellipse(floor, (0, 0, 0, 55), (180, 770, 660, 56))
    pygame.draw.ellipse(floor, PUDDLE, (586, 774, 122, 28))
    canvas.blit(floor, (0, 0))
    recursos.desenhar_sprite(canvas, "Toilet", (780, 662), (0.34, 0.34))

    # Jato escapando do vaso.
    start, drop = Vector2(528, 628), pygame.Surface((18, 18), pygame.SRCALPHA)
    pygame.draw.circle(drop, BLACK, (9, 9), 9)
    pygame.draw.circle(drop, (255, 232, 70), (9, 9), 6)
    for i in range(12):
        t = i / 11
        spot = start + (112 * t, -130 * t + 285 * t * t)
        canvas.blit(drop, drop.get_rect(center=spot))
    for spot in ((606, 766), (676, 760), (706, 788), (576, 786)):
        canvas.blit(drop, drop.get_rect(center=spot))

    husband.draw(canvas)
    esposa.draw(canvas, (320, 640), 1, esposa.BRACO_BATIDA)
    head = husband.position + esposa.CABECA
    esposa.desenhar_tontura(canvas, head, 0.35)
    esposa.desenhar_impacto(canvas, head + (150, -62), 1.0)


def logo():
    art = pygame.Surface((960, 850), pygame.SRCALPHA)
    pen = Pen(0, 0, 960, 345, SUPER)
    title(pen)
    art.blit(pygame.transform.smoothscale(pen.surface, (960, 345)), (0, 0))
    scene = pygame.Surface(art.get_size(), pygame.SRCALPHA)
    beating_scene(scene)
    art.blit(scene, (0, 20))
    pygame.image.save(art, str(IMG / "Logo.png"))
    return scene


def icon(scene):
    """Recorte quadrado com as duas cabeças e o golpe."""
    back = pygame.Surface((400, 400), pygame.SRCALPHA)
    pygame.draw.circle(back, (90, 140, 190), (200, 200), 198)
    pygame.draw.circle(back, BLACK, (200, 200), 198, 12)
    crop = scene.subsurface((250, 300, 350, 350)).copy()
    crop = pygame.transform.smoothscale(crop, (400, 400))
    mask = pygame.Surface((400, 400), pygame.SRCALPHA)
    pygame.draw.circle(mask, WHITE, (200, 200), 192)
    crop.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    back.blit(crop, (0, 0))
    pygame.image.save(pygame.transform.smoothscale(back, (256, 256)), str(IMG / "icon.png"))


def slap_sound():
    """Estalo: ruído curto somado a uma pancada grave."""
    rate = 44100
    noise = random.Random(7)
    frames = bytearray()
    last = 0.0
    for i in range(int(rate * 0.28)):
        t = i / rate
        white = noise.uniform(-1, 1)
        crack = (white - last * 0.6) * math.exp(-t * 38)
        thump = math.sin(math.tau * (140 - 150 * t) * t) * math.exp(-t * 17)
        last = white
        value = max(-1.0, min(1.0, 0.75 * crack + 0.65 * thump))
        frames += struct.pack("<h", int(value * 30000))
    with wave.open(str(SFX / "Tapa.wav"), "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(rate)
        out.writeframes(bytes(frames))


def kiss_sound():
    """Beijo: um chiado que sobe de tom e termina num estalo."""
    rate = 44100
    noise = random.Random(11)
    frames = bytearray()
    phase = 0.0
    for i in range(int(rate * 0.32)):
        t = i / rate
        value = 0.0
        if t < 0.15:  # sucção
            phase += math.tau * (500 + 1900 * (t / 0.15) ** 2) / rate
            envelope = math.sin(math.pi * t / 0.15) ** 0.5
            value = envelope * (0.35 * math.sin(phase) + 0.08 * noise.uniform(-1, 1))
        elif t >= 0.17:  # estalo
            late = t - 0.17
            value = math.exp(-late * 45) * (
                0.55 * noise.uniform(-1, 1) + 0.5 * math.sin(math.tau * 900 * late)
            )
        value = max(-1.0, min(1.0, value))
        frames += struct.pack("<h", int(value * 28000))
    with wave.open(str(SFX / "Beijo.wav"), "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(rate)
        out.writeframes(bytes(frames))


def main():
    pygame.init()
    pygame.display.set_mode((1, 1))
    for happy in (False, True):
        wife_body(happy)
        wife_arm(happy)
        husband_upper(happy)
    husband_legs()
    icon(logo())  # o logo usa os desenhos acima
    slap_sound()
    kiss_sound()
    print("Arte e som gerados em", ROOT / "assets")


if __name__ == "__main__":
    main()
