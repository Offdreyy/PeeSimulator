"""O personagem: o tronco define o ângulo e a seta define a força."""

from pygame.math import Vector2

from . import recursos
from .geometria import dentro_do_retangulo, transformar

ESCALA = 0.5
DESLOCAMENTO_PERNAS = (23.3763, 136.361)
DESLOCAMENTO_TORSO = (17.193, -236.597)

# Medidas no referencial do tronco (que gira em torno da posição do personagem).
CENTRO_TORSO = (5.05731, -124.509)
METADE_TORSO = (35.9475, 108.898)
ORIGEM_FORCA = Vector2(146.77, -0.543201)
SETA_ORIGEM = ORIGEM_FORCA + (-75.8783, -0.531799)
SETA_DESLOCAMENTO = (161.195, -0.325394)
SETA_MEIO = (161.183, 1.18079)
SETA_ALFA = 100

# Capacete e cilindro de oxigênio, no referencial do tronco.
CENTRO_CAPACETE = (3, -202)
CENTRO_TANQUE = (-46, -108)


class Personagem:
    def __init__(self, posicao):
        self.position = Vector2(posicao)
        self.angle = 0.0  # graus; 0 lança o jato para a direita
        self.escala_seta = ESCALA
        self.balanco = 0.0  # balanço do tronco nas cenas com a esposa
        self.virado = 1  # -1 desenha virado para a esquerda
        self.elevacao = 0.0  # altura do pulinho
        self.feliz = False
        self.capacete = False  # na Lua, é preciso levar oxigênio
        self.ativo = True  # falso enquanto o jato está ligado
        self.arrastando = None  # None, "angle" ou "force"
        self._forca_centro = ORIGEM_FORCA + (4.64679, 0.0)
        self._forca_metade = (89.2028, 30.0)

    @property
    def force(self):
        return self.escala_seta * 300

    def _mundo(self, local):
        return transformar(local, self.position, self.angle)

    def acertou_ponto(self, ponto):
        if dentro_do_retangulo(ponto, self._mundo(CENTRO_TORSO), METADE_TORSO, self.angle):
            return "angle"
        if dentro_do_retangulo(ponto, self._mundo(self._forca_centro), self._forca_metade, self.angle):
            return "force"
        return None

    def press(self, ponto):
        self.arrastando = self.acertou_ponto(ponto)

    def release(self):
        self.arrastando = None

    def update(self, mouse):
        if not self.ativo or self.arrastando is None:
            return
        mouse = Vector2(mouse)
        if self.arrastando == "angle":
            ate_mouse = mouse - self.position
            if ate_mouse.length_squared() > 0:
                # O tronco (eixo "para cima") passa a apontar para o mouse.
                self.angle = Vector2(1, 0).angle_to(ate_mouse) + 90
            return

        # A área clicável da força acompanha o tamanho da seta.
        meio = SETA_ORIGEM + (
            SETA_MEIO[0] * self.escala_seta,
            SETA_MEIO[1] * ESCALA,
        )
        self._forca_centro = meio
        self._forca_metade = (self._mundo(meio).distance_to(mouse), 30.0)
        self.escala_seta = self._mundo(SETA_ORIGEM).distance_to(mouse) / 330

    def draw(self, destino):
        base = self.position - Vector2(0, self.elevacao)
        escala = (ESCALA * self.virado, ESCALA)
        inclinacao_corpo = self.angle + self.balanco

        def presa(nome, local):  # peça presa ao tronco
            center = transformar((local[0] * self.virado, local[1]), base, inclinacao_corpo)
            recursos.desenhar_sprite(destino, nome, center, escala, inclinacao_corpo)

        if self.capacete:
            presa("Tank", CENTRO_TANQUE)
        pernas = base + (DESLOCAMENTO_PERNAS[0] * escala[0], DESLOCAMENTO_PERNAS[1] * escala[1])
        recursos.desenhar_sprite(destino, "CharBottom", pernas, escala)
        superior = "CharUpperHappy" if self.feliz else "CharUpper"
        presa(superior, (DESLOCAMENTO_TORSO[0] * ESCALA, DESLOCAMENTO_TORSO[1] * ESCALA))
        if self.capacete:
            presa("Helmet", CENTRO_CAPACETE)
        if self.ativo:
            center = SETA_ORIGEM + (
                SETA_DESLOCAMENTO[0] * self.escala_seta,
                SETA_DESLOCAMENTO[1] * ESCALA,
            )
            recursos.desenhar_sprite(
                destino, "Arrow", self._mundo(center),
                (self.escala_seta, ESCALA), self.angle, SETA_ALFA,
            )
