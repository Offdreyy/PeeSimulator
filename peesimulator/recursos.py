"""Carregamento de imagens, fontes e sons."""

import random
from functools import lru_cache
from pathlib import Path

import pygame
from pygame.math import Vector2

RAIZ = Path(__file__).resolve().parent.parent / "assets"


@lru_cache(maxsize=None)
def imagem(nome):
    return pygame.image.load(str(RAIZ / "img" / f"{nome}.png")).convert_alpha()


@lru_cache(maxsize=None)
def fonte(tamanho, negrito=False):
    fonte_texto = pygame.font.Font(str(RAIZ / "Ubuntu-R.ttf"), tamanho)
    fonte_texto.set_bold(negrito)
    return fonte_texto


@lru_cache(maxsize=64)
def _redimensionada(nome, largura, altura, inverter_x, inverter_y):
    superficie = pygame.transform.smoothscale(imagem(nome), (largura, altura))
    return pygame.transform.flip(superficie, inverter_x, inverter_y)


def desenhar_sprite(destino, nome, center, escala=(1.0, 1.0), graus=0.0, alfa=255):
    """Desenha a imagem centrada em `center`. Escala negativa espelha o eixo."""
    original = imagem(nome)
    largura = max(1, round(original.get_width() * abs(escala[0])))
    altura = max(1, round(original.get_height() * abs(escala[1])))
    superficie = _redimensionada(nome, largura, altura, escala[0] < 0, escala[1] < 0)
    if graus:
        # O pygame gira no sentido anti-horário, por isso o sinal invertido.
        superficie = pygame.transform.rotozoom(superficie, -graus, 1.0)
    if alfa != 255:
        superficie = superficie.copy()
        superficie.fill((255, 255, 255, alfa), special_flags=pygame.BLEND_RGBA_MULT)
    destino.blit(superficie, superficie.get_rect(center=Vector2(center)))


class Audio:
    """Música ambiente e três canais de efeitos.

    Tocar um efeito interrompe o que estava no mesmo canal. Sem dispositivo de
    áudio o jogo continua, em silêncio.
    """

    CANAIS = {"ui": 0, "pee": 1, "hit": 2}
    TONS = tuple(0.8 + 0.05 * passo for passo in range(9))

    def __init__(self):
        self.habilitado = pygame.mixer.get_init() is not None
        self._sons = {}
        self._variantes = {}
        if self.habilitado:
            pygame.mixer.set_reserved(len(self.CANAIS))

    def _som(self, nome):
        if nome not in self._sons:
            self._sons[nome] = pygame.mixer.Sound(str(RAIZ / "sfx" / f"{nome}.wav"))
        return self._sons[nome]

    def _com_tom(self, nome):
        """Versões do som reamostradas para tons diferentes."""
        if nome not in self._variantes:
            _, bits, channels = pygame.mixer.get_init()
            bytes_quadro = abs(bits) // 8 * channels
            bruto = self._som(nome).get_raw()
            quadros = [bruto[i : i + bytes_quadro] for i in range(0, len(bruto), bytes_quadro)]
            self._variantes[nome] = [
                pygame.mixer.Sound(
                    buffer=b"".join(
                        quadros[int(i * tom)] for i in range(int(len(quadros) / tom))
                    )
                )
                for tom in self.TONS
            ]
        return self._variantes[nome]

    def pre_carregar_com_tom(self, *nomes):
        if self.habilitado:
            for nome in nomes:
                self._com_tom(nome)

    def tocar(self, canal, nome, tom_aleatorio=False):
        if not self.habilitado:
            return
        som = random.choice(self._com_tom(nome)) if tom_aleatorio else self._som(nome)
        pygame.mixer.Channel(self.CANAIS[canal]).play(som)

    def musica(self, nome):
        if self.habilitado:
            pygame.mixer.music.load(str(RAIZ / "sfx" / f"{nome}.ogg"))
            pygame.mixer.music.play(-1)

    def parar_tudo(self):
        if self.habilitado:
            pygame.mixer.music.stop()
            pygame.mixer.stop()
