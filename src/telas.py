"""Funções de desenho: cada tela do jogo e os elementos de interface (HUD, botões, textos)."""

import pygame

from src.config import (
    ALTURA, AMARELO, AZUL, BRANCO, BTN_HUMANO, BTN_IA, CINZA, FEEDBACK, FIM, FUNDO, JOGANDO, LARGURA, MENU,
    MSG_DIFICIL_TEXTO, MSG_DIFICIL_TITULO, NOME_DIFICULDADE, NOME_ORIGEM, PAINEL,
    PONTOS_POR_NIVEL, ROXO, SEM_TEMPO, SEM_VIDAS, TEMPO_ALERTA, TEMPO_LIMITE,
    VERDE, VERMELHO, VIDAS_INICIAIS, VITORIA,
)
from src.funcoes import (
    calcular_aproveitamento, conteudo_atual, detector_atual, formatar_tempo,
    mensagem_desempenho, reflexao_detector,
)

MARGEM = 60
LARGURA_UTIL = LARGURA - 2 * MARGEM


def quebrar_texto(texto, fonte, largura_max):
    """Quebra um texto em linhas que cabem na largura informada.

    Args:
        texto (str): texto completo.
        fonte: objeto com método size(texto) -> (largura, altura), como pygame.font.Font.
        largura_max (int): largura máxima de cada linha, em pixels.

    Returns:
        list[str]: linhas do texto.
    """
    linhas = []
    atual = ""
    for palavra in texto.split():
        teste = (atual + " " + palavra).strip()
        if fonte.size(teste)[0] <= largura_max or not atual:
            atual = teste
        else:
            linhas.append(atual)
            atual = palavra
    if atual:
        linhas.append(atual)
    return linhas


def desenhar_texto(tela, texto, fonte, cor, x, y, largura_max=None):
    """Desenha um texto (com quebra de linha opcional) e retorna o y logo abaixo dele."""
    linhas = [texto] if largura_max is None else quebrar_texto(texto, fonte, largura_max)
    for linha in linhas:
        tela.blit(fonte.render(linha, True, cor), (x, y))
        y += fonte.get_linesize()
    return y


def desenhar_centralizado(tela, texto, fonte, cor, y):
    """Desenha uma linha de texto centralizada horizontalmente."""
    img = fonte.render(texto, True, cor)
    tela.blit(img, img.get_rect(midtop=(LARGURA // 2, y)))


def clarear(cor, quanto=35):
    """Retorna uma versão mais clara da cor (usada no efeito de passar o mouse)."""
    return tuple(min(255, c + quanto) for c in cor)


def desenhar_botao(tela, rect, texto, cor, fonte, atalho=None):
    """Desenha um botão arredondado, mais claro quando o mouse está sobre ele."""
    if rect.collidepoint(pygame.mouse.get_pos()):
        cor = clarear(cor)
    pygame.draw.rect(tela, cor, rect, border_radius=12)
    img = fonte.render(texto, True, BRANCO)
    tela.blit(img, img.get_rect(center=rect.center))
    if atalho:
        dica = fonte.render(atalho, True, CINZA)
        tela.blit(dica, dica.get_rect(midtop=(rect.centerx, rect.bottom + 6)))


def desenhar_vidas(tela, vidas, x_direita, y):
    """Desenha as vidas como círculos (cheios = restantes, vazios = perdidas)."""
    for i in range(VIDAS_INICIAIS):
        cx = x_direita - i * 26
        cor = VERMELHO if i < vidas else CINZA
        largura_borda = 0 if i < vidas else 2
        pygame.draw.circle(tela, cor, (cx, y), 9, largura_borda)


def desenhar_hud(tela, jogo, fonte):
    """Desenha pontos, rodada, vidas e a barra do cronômetro no topo da tela."""
    desenhar_texto(tela, f"Pontos: {jogo['pontos']}", fonte, BRANCO, 30, 18)
    desenhar_centralizado(tela, f"Rodada {jogo['indice'] + 1}/{len(jogo['rodadas'])}", fonte, CINZA, 18)
    desenhar_vidas(tela, jogo["vidas"], LARGURA - 40, 28)

    # Barra do cronômetro
    tempo = jogo["tempo_restante"]
    cor = VERMELHO if tempo <= TEMPO_ALERTA else AZUL
    fundo_barra = pygame.Rect(30, 50, LARGURA - 140, 8)
    barra = fundo_barra.copy()
    barra.width = int(fundo_barra.width * tempo / TEMPO_LIMITE)
    pygame.draw.rect(tela, PAINEL, fundo_barra, border_radius=4)
    pygame.draw.rect(tela, cor, barra, border_radius=4)
    desenhar_texto(tela, formatar_tempo(tempo), fonte, cor, LARGURA - 95, 42)


def tela_menu(tela, fontes, recorde, ranking):
    """Tela inicial com instruções, recorde e os melhores do ranking."""
    desenhar_centralizado(tela, "Real or AI?", fontes["titulo"], BRANCO, 50)
    desenhar_centralizado(tela, "Você é um(a) investigador(a) digital.", fontes["texto"], CINZA, 115)

    regras = [
        "Leia o texto e decida: foi escrito por um Humano ou por uma IA?",
        "Um detector automático dá um palpite... mas ele também erra!",
        f"Acertos: Fácil +{PONTOS_POR_NIVEL['facil']}  |  Médio +{PONTOS_POR_NIVEL['medio']}"
        f"  |  Difícil +{PONTOS_POR_NIVEL['dificil']}",
        f"Erros custam 1 vida ({VIDAS_INICIAIS} no total). Tempo: {formatar_tempo(TEMPO_LIMITE)}"
        " (pausa ao ler a explicação).",
        "Responda com o mouse ou com as teclas 1 (Humano) e 2 (IA).",
    ]
    y = 175
    for regra in regras:
        desenhar_centralizado(tela, regra, fontes["normal"], BRANCO, y)
        y += 32

    desenhar_centralizado(tela, f"Recorde: {recorde} pontos", fontes["texto"], AMARELO, 350)
    if ranking:
        melhores = "   ".join(f"{i + 1}. {nome} ({pontos})" for i, (nome, pontos) in enumerate(ranking[:3]))
        desenhar_centralizado(tela, melhores, fontes["normal"], CINZA, 392)

    desenhar_centralizado(tela, "ENTER para começar  |  ESC para sair", fontes["texto"], AZUL, 480)


def tela_jogando(tela, jogo, fontes):
    """Tela de análise: texto da rodada, palpite do detector e botões de resposta."""
    desenhar_hud(tela, jogo, fontes["normal"])
    conteudo = conteudo_atual(jogo)
    nivel = NOME_DIFICULDADE[conteudo["dificuldade"]]
    pontos = PONTOS_POR_NIVEL[conteudo["dificuldade"]]
    desenhar_texto(tela, f"Analise o conteúdo  |  Dificuldade: {nivel} (+{pontos})", fontes["normal"], CINZA, MARGEM, 78)

    painel = pygame.Rect(MARGEM - 20, 105, LARGURA_UTIL + 40, 240)
    pygame.draw.rect(tela, PAINEL, painel, border_radius=12)
    desenhar_texto(tela, '"' + conteudo["texto"] + '"', fontes["texto"], BRANCO, MARGEM, 125, LARGURA_UTIL)

    detector = detector_atual(jogo)
    palpite = NOME_ORIGEM[detector["palpite"]]
    desenhar_texto(tela, f"Detector automático: {detector['confianca']}% de certeza que é {palpite}",
                   fontes["normal"], AMARELO, MARGEM, 365)
    desenhar_texto(tela, "Atenção: o detector é uma ferramenta simulada e pode estar errado. A decisão é sua.",
                   fontes["pequena"], CINZA, MARGEM, 395)

    desenhar_botao(tela, BTN_HUMANO, "Humano", AZUL, fontes["normal"], "tecla 1")
    desenhar_botao(tela, BTN_IA, "Inteligência Artificial", ROXO, fontes["normal"], "tecla 2")


def tela_feedback(tela, jogo, fontes):
    """Tela após a resposta: certo/errado, origem real, acerto do detector e explicação."""
    desenhar_hud(tela, jogo, fontes["normal"])
    conteudo = conteudo_atual(jogo)
    detector = detector_atual(jogo)

    if jogo["acertou"]:
        desenhar_texto(tela, f"Correto! +{PONTOS_POR_NIVEL[conteudo['dificuldade']]} pontos", fontes["titulo"], VERDE, MARGEM, 80)
    else:
        desenhar_texto(tela, "Errou! -1 vida", fontes["titulo"], VERMELHO, MARGEM, 80)

    y = desenhar_texto(tela, "Origem real: " + NOME_ORIGEM[conteudo["origem"]], fontes["texto"], BRANCO, MARGEM, 150)
    if detector["palpite"] == conteudo["origem"]:
        msg_detector, cor_detector = f"O detector acertou desta vez ({detector['confianca']}% de certeza).", VERDE
    else:
        msg_detector, cor_detector = (f"O detector errou, mesmo com {detector['confianca']}% de certeza!", VERMELHO)
    y = desenhar_texto(tela, msg_detector, fontes["normal"], cor_detector, MARGEM, y + 8)

    y = desenhar_texto(tela, conteudo["explicacao"], fontes["normal"], CINZA, MARGEM, y + 18, LARGURA_UTIL)

    # Mensagem especial só na fase difícil
    if conteudo["dificuldade"] == "dificil":
        y = desenhar_texto(tela, MSG_DIFICIL_TITULO, fontes["texto"], ROXO, MARGEM, y + 22)
        desenhar_texto(tela, MSG_DIFICIL_TEXTO, fontes["normal"], BRANCO, MARGEM, y + 5, LARGURA_UTIL)

    ultima = jogo["indice"] + 1 >= len(jogo["rodadas"]) or jogo["vidas"] <= 0
    aviso = "ENTER para ver o resultado" if ultima else "ENTER para continuar  (o tempo está pausado)"
    desenhar_texto(tela, aviso, fontes["normal"], AZUL, MARGEM, ALTURA - 50)


def tela_fim(tela, jogo, fontes, ranking):
    """Tela final: resultado, resumo do desempenho, reflexão e ranking."""
    motivo = jogo["motivo_fim"]
    titulos = {
        VITORIA: ("Investigação concluída!", VERDE),
        SEM_VIDAS: ("Game over: suas vidas acabaram", VERMELHO),
        SEM_TEMPO: ("Game over: o tempo acabou", VERMELHO),
    }
    titulo, cor = titulos[motivo]
    desenhar_texto(tela, titulo, fontes["titulo"], cor, MARGEM, 35)

    respondidas = jogo["indice"]  # "avancar" e o fim por tempo deixam o índice igual ao nº de respostas
    total = len(jogo["rodadas"])
    aproveitamento = calcular_aproveitamento(jogo["acertos"], total)
    resumo = [
        f"Pontuação final: {jogo['pontos']}",
        f"Acertos: {jogo['acertos']} de {total} textos ({aproveitamento}%)   |   Textos analisados: {respondidas}",
        f"Vidas restantes: {jogo['vidas']}   |   Tempo restante: {formatar_tempo(jogo['tempo_restante'])}",
    ]
    y = 105
    for linha in resumo:
        y = desenhar_texto(tela, linha, fontes["normal"], BRANCO, MARGEM, y) + 4
    y = desenhar_texto(tela, mensagem_desempenho(aproveitamento), fontes["texto"], AMARELO, MARGEM, y + 8, LARGURA_UTIL)
    y = desenhar_texto(tela, reflexao_detector(jogo), fontes["normal"], CINZA, MARGEM, y + 8, LARGURA_UTIL)

    if not jogo["salvo"]:
        desenhar_texto(tela, "Digite seu nome para o ranking e pressione ENTER:", fontes["normal"], BRANCO, MARGEM, 330)
        caixa = pygame.Rect(MARGEM, 365, 360, 46)
        pygame.draw.rect(tela, PAINEL, caixa, border_radius=8)
        pygame.draw.rect(tela, AZUL, caixa, 2, border_radius=8)
        cursor = "|" if pygame.time.get_ticks() // 500 % 2 == 0 else ""
        desenhar_texto(tela, jogo["nome"] + cursor, fontes["texto"], BRANCO, MARGEM + 12, 377)
        desenhar_texto(tela, "ESC para voltar ao menu sem salvar", fontes["normal"], CINZA, MARGEM, ALTURA - 50)
    else:
        if jogo["novo_recorde"]:
            desenhar_texto(tela, "Novo recorde!", fontes["texto"], AMARELO, LARGURA - 260, 330)
        y = desenhar_texto(tela, "Ranking", fontes["texto"], BRANCO, MARGEM, 330)
        for i, (nome, pontos) in enumerate(ranking):
            desenhar_texto(tela, f"{i + 1}. {nome}", fontes["normal"], BRANCO, MARGEM, y + 4)
            desenhar_texto(tela, str(pontos), fontes["normal"], BRANCO, MARGEM + 260, y + 4)
            y += 28
        desenhar_texto(tela, "ENTER para jogar de novo  |  ESC para o menu", fontes["normal"], AZUL, MARGEM, ALTURA - 50)


def desenhar(tela, estado, jogo, fontes, recorde, ranking):
    """Limpa a tela e desenha a tela correspondente ao estado atual."""
    tela.fill(FUNDO)
    if estado == MENU:
        tela_menu(tela, fontes, recorde, ranking)
    elif estado == JOGANDO:
        tela_jogando(tela, jogo, fontes)
    elif estado == FEEDBACK:
        tela_feedback(tela, jogo, fontes)
    elif estado == FIM:
        tela_fim(tela, jogo, fontes, ranking)
