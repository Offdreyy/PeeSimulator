"""Janela, laço principal e troca de telas."""

import sys

import pygame
from pygame.math import Vector2

from . import recursos
from .cenas import VIDAS_INICIAIS, CenaFase, CenaMenu

TAMANHO = 1024  # o jogo é desenhado numa tela quadrada e redimensionado para a janela
FPS = 60


class Aplicativo:
    def __init__(self):
        if sys.platform == "win32":
            import ctypes

            ctypes.windll.user32.SetProcessDPIAware()  # evita o zoom do Windows
        pygame.mixer.pre_init(44100, -16, 2, 512)
        pygame.init()
        pygame.display.set_caption("Pee Simulator")
        altura_area_trabalho = pygame.display.get_desktop_sizes()[0][1]
        lado = max(320, min(TAMANHO, altura_area_trabalho - 120))  # cabe na tela
        self.window = pygame.display.set_mode((lado, lado), pygame.RESIZABLE)
        pygame.display.set_icon(recursos.imagem("icon"))
        self.tela_jogo = pygame.Surface((TAMANHO, TAMANHO)).convert()
        self.relogio = pygame.time.Clock()
        self.audio = recursos.Audio()
        self.imagem_gota = self._criar_gota()
        self.jogador = ""  # nome digitado antes da primeira partida
        self.vidas = VIDAS_INICIAIS
        self.ultimo_elogio = None  # última frase de vitória mostrada
        self.mouse = Vector2(0, 0)  # posição do mouse em coordenadas do jogo
        self.rodando = True
        self._mao = False
        self.cena = CenaMenu(self)

    @staticmethod
    def _criar_gota():
        gota = pygame.transform.smoothscale(recursos.imagem("PeeDrop"), (20, 20))
        gota.fill((255, 255, 157, 242), special_flags=pygame.BLEND_RGBA_MULT)
        return gota

    def trocar_cena(self, cena):
        self.cena = cena

    def iniciar_jogo(self):
        self.vidas = VIDAS_INICIAIS
        self.trocar_cena(CenaFase(self, 0))

    def _area_visivel(self):
        """Área da janela ocupada pelo jogo, mantendo a proporção."""
        largura, altura = self.window.get_size()
        lado = max(1, min(largura, altura))
        return pygame.Rect((largura - lado) // 2, (altura - lado) // 2, lado, lado)

    def _para_jogo(self, posicao):
        area_visivel = self._area_visivel()
        return (Vector2(posicao) - area_visivel.topleft) * (TAMANHO / area_visivel.width)

    def step(self, dt, eventos):
        """Processa um quadro (separado de `run` para permitir testes)."""
        for evento in eventos:
            if evento.type == pygame.QUIT:
                self.rodando = False
                continue
            if evento.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP, pygame.MOUSEMOTION):
                self.mouse = self._para_jogo(evento.pos)
                evento = pygame.event.Event(evento.type, {**evento.dict, "pos": self.mouse})
            self.cena.tratar_evento(evento)
        self.cena.update(dt)
        self.cena.draw(self.tela_jogo)

    def _apresentar(self):
        area_visivel = self._area_visivel()
        self.window.fill((0, 0, 0))
        if area_visivel.width == TAMANHO:
            self.window.blit(self.tela_jogo, area_visivel)
        else:
            self.window.blit(pygame.transform.smoothscale(self.tela_jogo, area_visivel.size), area_visivel)
        pygame.display.flip()
        mao = any(b.rect.collidepoint(self.mouse) for b in self.cena.botoes())
        if mao != self._mao:
            self._mao = mao
            try:
                pygame.mouse.set_cursor(
                    pygame.SYSTEM_CURSOR_HAND if mao else pygame.SYSTEM_CURSOR_ARROW
                )
            except pygame.error:
                pass  # o cursor é só um detalhe; alguns ambientes não o oferecem

    def executar(self):
        # [6.1 while] laço principal: repete quadro a quadro até o jogador sair
        while self.rodando:
            self.relogio.tick(FPS)
            # Passo de tempo fixo: a física se comporta igual em qualquer máquina.
            self.step(1 / FPS, pygame.event.get())
            self._apresentar()
        pygame.quit()
