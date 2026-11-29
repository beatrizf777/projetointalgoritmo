"""Loop principal do jogo: inicialização, tratamento de eventos, atualização e desenho."""

import pygame

from src.config import (
    ALTURA, ARQUIVO_CONTEUDOS, ARQUIVO_RANKING, ARQUIVO_RECORDE, BTN_HUMANO, BTN_IA,
    FEEDBACK, FIM, FPS, JOGANDO, LARGURA, MENU, TITULO_JANELA, TOP_RANKING,
)
from src.dados import carregar_conteudos, carregar_ranking, carregar_recorde, salvar_no_ranking, salvar_recorde
from src.funcoes import atualizar_tempo, avancar, digitar_nome, novo_jogo, responder
from src.telas import desenhar


def criar_fontes():
    """Cria as fontes usadas nas telas (fonte padrão do Pygame)."""
    return {
        "titulo": pygame.font.SysFont(None, 60),
        "texto": pygame.font.SysFont(None, 36),
        "normal": pygame.font.SysFont(None, 28),
        "pequena": pygame.font.SysFont(None, 22),
    }


def carregar_placar():
    """Lê o recorde e os melhores colocados do ranking a partir dos arquivos."""
    return carregar_recorde(ARQUIVO_RECORDE), carregar_ranking(ARQUIVO_RANKING)[:TOP_RANKING]


def salvar_resultado(jogo):
    """Grava a partida no ranking e atualiza o recorde, se for o caso."""
    salvar_no_ranking(ARQUIVO_RANKING, jogo["nome"], jogo["pontos"])
    jogo["novo_recorde"] = salvar_recorde(ARQUIVO_RECORDE, jogo["pontos"])
    jogo["salvo"] = True


def tratar_tecla(evento, estado, jogo, conteudos):
    """Trata uma tecla pressionada e retorna (novo_estado, jogo, continuar_rodando)."""
    if evento.key == pygame.K_ESCAPE:
        if estado == MENU:
            return estado, jogo, False
        return MENU, jogo, True

    if evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
        if estado == MENU:
            return JOGANDO, novo_jogo(conteudos), True
        if estado == FEEDBACK:
            return avancar(jogo), jogo, True
        if estado == FIM:
            if not jogo["salvo"]:
                salvar_resultado(jogo)
                return FIM, jogo, True
            return JOGANDO, novo_jogo(conteudos), True

    if estado == JOGANDO and evento.key in (pygame.K_1, pygame.K_KP1):
        responder(jogo, "humano")
        return FEEDBACK, jogo, True
    if estado == JOGANDO and evento.key in (pygame.K_2, pygame.K_KP2):
        responder(jogo, "ia")
        return FEEDBACK, jogo, True

    if estado == FIM and not jogo["salvo"] and evento.key == pygame.K_BACKSPACE:
        jogo["nome"] = jogo["nome"][:-1]
    return estado, jogo, True


def tratar_clique(posicao, estado, jogo):
    """Trata o clique do mouse nos botões de resposta e retorna o novo estado."""
    if estado != JOGANDO:
        return estado
    if BTN_HUMANO.collidepoint(posicao):
        responder(jogo, "humano")
        return FEEDBACK
    if BTN_IA.collidepoint(posicao):
        responder(jogo, "ia")
        return FEEDBACK
    return estado


def rodar():
    """Inicializa o Pygame e executa o loop principal até o jogador sair."""
    pygame.init()
    tela = pygame.display.set_mode((LARGURA, ALTURA))
    pygame.display.set_caption(TITULO_JANELA)
    relogio = pygame.time.Clock()
    fontes = criar_fontes()

    conteudos = carregar_conteudos(ARQUIVO_CONTEUDOS)
    estado = MENU
    jogo = novo_jogo(conteudos)
    rodando = True
    recorde, ranking = carregar_placar()
    estado_anterior, salvo_anterior = estado, jogo["salvo"]

    while rodando:
        dt = relogio.tick(FPS) / 1000  # segundos desde o último quadro

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                rodando = False
            elif evento.type == pygame.KEYDOWN:
                estado, jogo, rodando = tratar_tecla(evento, estado, jogo, conteudos)
            elif evento.type == pygame.TEXTINPUT and estado == FIM and not jogo["salvo"]:
                jogo["nome"] = digitar_nome(jogo["nome"], evento.text)
            elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                estado = tratar_clique(evento.pos, estado, jogo)

        # O cronômetro só corre enquanto o jogador analisa um texto
        if estado == JOGANDO and atualizar_tempo(jogo, dt):
            estado = FIM

        # Informações também no título da janela
        if estado in (JOGANDO, FEEDBACK):
            pygame.display.set_caption(f"{TITULO_JANELA} | Pontos: {jogo['pontos']} | Vidas: {jogo['vidas']}")
        else:
            pygame.display.set_caption(TITULO_JANELA)

        # Relê recorde/ranking só quando a tela muda ou uma partida acaba de ser salva
        if estado != estado_anterior or jogo["salvo"] != salvo_anterior:
            recorde, ranking = carregar_placar()
            estado_anterior, salvo_anterior = estado, jogo["salvo"]

        desenhar(tela, estado, jogo, fontes, recorde, ranking)
        pygame.display.flip()

    pygame.quit()
