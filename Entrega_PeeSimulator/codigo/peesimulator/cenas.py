"""Telas do jogo: menu, fase, fim de jogo e vitória."""

import random

import pygame

from . import recursos, historico, desenho, textos, tutorial, esposa
from .arte import tracar
from .personagem import Personagem
from .fases import FASES
from .xixi import SimulacaoXixi
from .interface import PRETO, Botao, desenhar_centralizado

VIDAS_INICIAIS = 3
PACIENCIA = 30  # segundos
PULAR_APOS = 0.3  # segundos de beijo antes de um clique poder pulá-lo
TECLAS_CONFIRMAR = (pygame.K_SPACE, pygame.K_RETURN, pygame.K_KP_ENTER)


class Cena:
    def __init__(self, aplicativo):
        self.app = aplicativo
        aplicativo.audio.parar_tudo()

    def botoes(self):
        """Botões clicáveis neste momento."""
        return ()

    def tratar_evento(self, evento):
        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            for botao in self.botoes():
                botao.press(evento.pos)
        elif evento.type == pygame.MOUSEBUTTONUP and evento.button == 1:
            for botao in self.botoes():
                botao.release(evento.pos)

    def update(self, dt):
        pass

    def draw(self, destino):
        for botao in self.botoes():
            botao.draw(destino, self.app.mouse)


class CenaMenu(Cena):
    def __init__(self, aplicativo):
        super().__init__(aplicativo)
        self.tutorial = False
        self._tela_tutorial = None
        self._botao_jogar = Botao(
            (392, 895, 240, 86), self._mostrar_tutorial, textos.JOGAR, 70, PRETO, PRETO
        )
        self._botao_comecar = Botao(
            (92, 938, 840, 86), lambda: aplicativo.trocar_cena(CenaNome(aplicativo)), textos.COMECAR, 70
        )
        self._botao_historico = Botao((30, 910, 330, 60), lambda: aplicativo.trocar_cena(CenaHistorico(aplicativo)), textos.HISTORICO, 50, PRETO, PRETO)
        self._botao_sair = Botao((664, 910, 330, 60), self._sair, textos.SAIR, 50, PRETO, PRETO)

    def _sair(self):
        self.app.rodando = False

    def _mostrar_tutorial(self):
        self._tela_tutorial = tutorial.montar(VIDAS_INICIAIS)
        self.tutorial = True

    def botoes(self):
        if self.tutorial:
            return (self._botao_comecar,)
        return (self._botao_jogar, self._botao_historico, self._botao_sair)

    def draw(self, destino):
        if self.tutorial:
            destino.blit(self._tela_tutorial, (0, 0))
        else:
            destino.fill((145, 145, 145))
            destino.blit(recursos.imagem("Night"), (0, 0))
            destino.blit(recursos.imagem("Logo"), (32, 20))
        super().draw(destino)


class CenaFase(Cena):
    def __init__(self, aplicativo, indice):
        super().__init__(aplicativo)
        self.index = indice
        self.fase = FASES[indice]
        self.character = Personagem(self.fase.posicao_inicial)
        self.character.capacete = self.fase.tema.capacete
        self.simulacao = SimulacaoXixi(self.fase)
        self.patience = PACIENCIA
        self.venceu = False
        self.mensagem = None  # texto da tela de vitória/derrota, quando visível
        self.visita = None  # cena com a esposa: beijo (vitória) ou chinelada
        self._relogio = 0.0
        # Fundo e sombra são fixos na fase: transforma uma vez só.
        self._fundo = desenho.orientada(self.fase, self.fase.tema.fundo)
        self._sombra = desenho.orientada(self.fase, "Night")
        self._botao_vai = Botao(desenho.RETANGULO_BOTAO_VAI, self.alternar_xixi)
        self._botao_proximo = Botao((106, 928, 812, 71), self._continuar, textos.TENTAR_DE_NOVO)
        aplicativo.audio.pre_carregar_com_tom("PeeOut", self.fase.tema.som_acerto)
        aplicativo.audio.musica(self.fase.tema.music)

    def botoes(self):
        if self.mensagem:
            return (self._botao_proximo,)
        return () if self.visita else (self._botao_vai,)

    @property
    def encerrada(self):
        """Verdadeiro quando a tentativa já terminou (vitória ou derrota)."""
        return self.mensagem is not None or self.visita is not None

    def alternar_xixi(self):
        if self.encerrada:
            return
        if self.simulacao.urinando:
            self.simulacao.parar()
            self.character.ativo = True
        else:
            self.character.ativo = False
            self.simulacao.iniciar(
                self.character.position, self.character.angle, self.character.force
            )

    def tratar_evento(self, evento):
        confirmar = evento.type == pygame.KEYDOWN and evento.key in TECLAS_CONFIRMAR
        clique = evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1
        if (confirmar or clique) and self.venceu and not self.mensagem:
            # O beijo pode ser pulado, mas não pelo clique que acabou de vencer.
            if self.visita.time >= PULAR_APOS:
                self.visita.pular()
                self._elogiar()
            return
        if confirmar:
            self.alternar_xixi()
            return
        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            if not self.encerrada:
                self.character.press(evento.pos)
        elif evento.type == pygame.MOUSEBUTTONUP and evento.button == 1:
            self.character.release()
        super().tratar_evento(evento)

    def update(self, dt):
        self.character.update(self.app.mouse)
        lancou, acertos = self.simulacao.update(dt)
        if lancou:
            self.app.audio.tocar("pee", "PeeOut", tom_aleatorio=True)
        if acertos:
            self.app.audio.tocar("hit", self.fase.tema.som_acerto, tom_aleatorio=True)
            if not self.encerrada and self.simulacao.completo:
                self._vencer()

        if self.visita:
            self._atualizar_visita(dt)
            return

        # A paciência dela só acaba enquanto não está saindo xixi.
        self._relogio += dt
        # [6.1 while] contador de paciência: desconta 1 segundo por vez
        while self._relogio >= 1.0 - 1e-9:
            self._relogio -= 1.0
            if not self.simulacao.escorrendo and not self.encerrada:
                self.patience -= 1
                if self.patience <= 0:
                    self._perder()

    def _chamar_esposa(self, cena):
        self.simulacao.parar()
        self.character.release()
        self.character.ativo = False
        self.visita = cena(self.character, self.fase.lado_esposa)

    def _vencer(self):
        self.venceu = True
        self._chamar_esposa(esposa.Beijo)

    def _perder(self):
        self._chamar_esposa(esposa.Chinelada)

    def _atualizar_visita(self, dt):
        if self.mensagem:
            return
        contato = self.visita.update(dt)  # o instante do beijo ou do chinelo
        if self.venceu:
            if contato:
                self.app.audio.tocar("ui", "Beijo")
            if self.visita.terminou:
                self._elogiar()
            return
        if contato:
            self.app.vidas -= 1
            self.app.audio.tocar("hit", "Tapa")
        if not self.visita.terminou:
            return
        if self.app.vidas > 0:
            self.mensagem = random.choice(textos.FASE_PERDIDA)
            self.app.audio.tocar("ui", "BassDrop")
        else:
            self.app.trocar_cena(CenaFimDeJogo(self.app, self.index + 1))
            self.app.audio.tocar("ui", "BassDrop")

    def _elogiar(self):
        """Mostra uma frase de vitória, diferente da anterior."""
        opcoes = [p for p in textos.FASE_VENCIDA if p != self.app.ultimo_elogio]
        self.app.ultimo_elogio = random.choice(opcoes)
        capitulo = textos.PROXIMO_CAPITULO.get(self.index + 1)
        self.mensagem = "\n\n".join(filter(None, (self.app.ultimo_elogio, capitulo)))
        self._botao_proximo.texto = textos.PROXIMA_FASE
        self.app.audio.tocar("ui", "Win")

    # [6.1 Condicionais if/elif/else] repete a fase, vai para a próxima ou encerra o jogo
    def _continuar(self):
        if not self.venceu:
            self.app.trocar_cena(CenaFase(self.app, self.index))
        elif self.index + 1 < len(FASES):
            self.app.trocar_cena(CenaFase(self.app, self.index + 1))
        else:
            self.app.trocar_cena(CenaVitoria(self.app))

    def draw(self, destino):
        desenho.desenhar_mundo(
            destino, self.fase, self.character, self._fundo, self._sombra,
            self.simulacao.gotas, self.app.imagem_gota, self.visita,
        )
        desenho.desenhar_painel(
            destino, self.fase, self.app.vidas,
            self.patience / PACIENCIA, self.simulacao.urinando,
        )
        if self.visita:
            self.visita.desenhar_efeitos(destino)
            deslocamento = self.visita.tremer()
            if deslocamento != (0, 0) and not self.mensagem:
                quadro = destino.copy()
                destino.fill(PRETO)
                destino.blit(quadro, deslocamento)
        if self.mensagem:
            veu = pygame.Surface(destino.get_size(), pygame.SRCALPHA)
            veu.fill((0, 0, 0, 215))
            destino.blit(veu, (0, 0))
            desenhar_centralizado(destino, self.mensagem, (512, 512), 40)
            self._botao_proximo.draw(destino, self.app.mouse)


class CenaFimDeJogo(Cena):
    def __init__(self, aplicativo, etapa=1):
        super().__init__(aplicativo)
        historico.gravar_partida(historico.nova_partida(aplicativo.jogador, False, etapa, 0))
        self._botao_reiniciar = Botao((162, 937, 700, 52), aplicativo.iniciar_jogo, textos.VOLTAR_FASE_1)

    def botoes(self):
        return (self._botao_reiniciar,)

    def draw(self, destino):
        destino.fill((40, 42, 62))
        desenhar_centralizado(destino, textos.FIM_DE_JOGO, (512, 190), 52)
        pygame.draw.ellipse(destino, (84, 88, 116), (110, 730, 804, 90))

        marido = Personagem((300, 610))
        marido.ativo = False
        marido.balanco = 28  # cabisbaixo
        marido.draw(destino)

        # Ela vai embora de mala na mão.
        esposa.draw(destino, (700, 610), 1, None)
        for cor, largura in ((PRETO, 33), ((255, 255, 255), 17)):
            tracar(destino, cor, ((712, 494), (752, 566), (770, 626)), largura)
        mala = pygame.Rect(728, 644, 124, 92)
        pygame.draw.rect(destino, PRETO, (762, 620, 56, 40), 10, border_radius=12)
        pygame.draw.rect(destino, (150, 92, 44), mala, border_radius=14)
        pygame.draw.rect(destino, PRETO, mala, 9, border_radius=14)
        for x in (752, 828):
            pygame.draw.line(destino, PRETO, (x, 648), (x, 732), 8)
        super().draw(destino)


class CenaVitoria(Cena):
    def __init__(self, aplicativo):
        super().__init__(aplicativo)
        historico.gravar_partida(historico.nova_partida(aplicativo.jogador, True, len(FASES), aplicativo.vidas))
        self._botao_reiniciar = Botao((106, 930, 812, 52), aplicativo.iniciar_jogo, textos.JOGAR_DE_NOVO)

    def botoes(self):
        return (self._botao_reiniciar,)

    def draw(self, destino):
        destino.fill(PRETO)
        desenhar_centralizado(destino, textos.VITORIA_FINAL, (512, 570), 40)
        escala = 0.717033
        recursos.desenhar_sprite(destino, "Yay", (198.879, 211.688), (escala, escala), -20.76)
        recursos.desenhar_sprite(destino, "Yay", (807.781, 214.779), (-escala, escala), 20.8)
        super().draw(destino)


class CenaHistorico(Cena):
    """Mostra as últimas partidas lidas do arquivo historico.txt."""

    def __init__(self, aplicativo):
        super().__init__(aplicativo)
        self.partidas = historico.ler_historico()
        self._voltar = Botao((312, 930, 400, 60), lambda: aplicativo.trocar_cena(CenaMenu(aplicativo)), textos.VOLTAR, 50)

    def botoes(self):
        return (self._voltar,)

    def draw(self, destino):
        destino.fill((23, 24, 35))
        desenhar_centralizado(destino, textos.TITULO_HISTORICO, (512, 80), 56)
        total, vitorias, melhor = historico.resumo(self.partidas)
        desenhar_centralizado(destino, textos.RESUMO_HISTORICO.format(total, vitorias, melhor), (512, 160), 34)
        if not self.partidas:
            desenhar_centralizado(destino, textos.HISTORICO_VAZIO, (512, 480), 40)
        else:
            recentes = self.partidas[-historico.MAX_EXIBIDAS:]
            # [6.1 for] desenha cada partida do histórico na tela
            for fileira, partida in enumerate(reversed(recentes)):
                linha = textos.LINHA_HISTORICO.format(**partida)
                desenhar_centralizado(destino, linha, (512, 250 + fileira * 62), 28)
        super().draw(destino)


class CenaNome(Cena):
    """Pede o nome do jogador (validado) antes da primeira partida."""

    def __init__(self, aplicativo):
        super().__init__(aplicativo)
        self.name = aplicativo.jogador
        self.error = None
        self._botao_ok = Botao((312, 760, 400, 70), self._confirmar, textos.CONFIRMAR_NOME, 56)

    def botoes(self):
        return (self._botao_ok,)

    def _confirmar(self):
        self.error = historico.validar_nome(self.name)
        if self.error is None:
            self.app.jogador = self.name.strip()
            self.app.iniciar_jogo()

    def tratar_evento(self, evento):
        if evento.type == pygame.KEYDOWN:
            if evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self._confirmar()
            elif evento.key == pygame.K_BACKSPACE:
                self.name = self.name[:-1]
                self.error = None
            elif evento.unicode and evento.unicode.isprintable():
                if len(self.name) < historico.NOME_MAX:
                    self.name += evento.unicode
                    # Avisa na hora se o caractere digitado não for permitido.
                    self.error = historico.validar_nome(self.name) if self.name.strip() else None
            return
        super().tratar_evento(evento)

    def draw(self, destino):
        destino.fill((23, 24, 35))
        desenhar_centralizado(destino, textos.TITULO_NOME, (512, 260), 60)
        caixa = pygame.Rect(262, 380, 500, 90)
        pygame.draw.rect(destino, (224, 224, 224), caixa, 4, border_radius=14)
        cursor = "|" if int(pygame.time.get_ticks() / 500) % 2 == 0 else " "
        desenhar_centralizado(destino, self.name + cursor, caixa.center, 56)
        desenhar_centralizado(destino, textos.DICA_NOME, (512, 520), 30, (160, 160, 175))
        if self.error:
            desenhar_centralizado(destino, self.error, (512, 620), 34, (255, 110, 110))
        super().draw(destino)
