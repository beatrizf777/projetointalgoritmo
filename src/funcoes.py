"""Regras e lógica do jogo (funções sem desenho, fáceis de testar)."""

import random

from src.config import (
    CONFIANCA_MAX,
    CONFIANCA_MIN,
    FIM,
    JOGANDO,
    NIVEIS,
    PONTOS_POR_NIVEL,
    PRECISAO_DETECTOR,
    RODADAS_POR_NIVEL,
    SEM_TEMPO,
    SEM_VIDAS,
    TAMANHO_MAX_NOME,
    TEMPO_LIMITE,
    VIDAS_INICIAIS,
    VITORIA,
)


def outra_origem(origem):
    """Retorna a origem oposta ("humano" <-> "ia")."""
    return "ia" if origem == "humano" else "humano"


def sortear_rodadas(conteudos, aleatorio=random):
    """Escolhe os textos da partida: metade humanos e metade IA, do fácil ao difícil.

    São RODADAS_POR_NIVEL rodadas por nível. A ordem humano/IA é embaralhada
    para o jogador não conseguir "decorar" o padrão.

    Args:
        conteudos (list[dict]): banco de conteúdos disponível.
        aleatorio: gerador de números aleatórios (permite usar uma semente nos testes).

    Returns:
        list[dict]: conteúdos escolhidos, na ordem das rodadas.

    Raises:
        ValueError: se o banco não tiver textos suficientes de algum tipo.
    """
    total = RODADAS_POR_NIVEL * len(NIVEIS)
    origens = ["humano"] * (total // 2) + ["ia"] * (total - total // 2)
    aleatorio.shuffle(origens)

    rodadas = []
    for i, origem in enumerate(origens):
        nivel = NIVEIS[i // RODADAS_POR_NIVEL]
        candidatos = [
            c for c in conteudos
            if c["dificuldade"] == nivel and c["origem"] == origem and c not in rodadas
        ]
        if not candidatos:
            raise ValueError(f"Faltam textos de origem '{origem}' no nível '{nivel}'.")
        rodadas.append(aleatorio.choice(candidatos))
    return rodadas


def simular_detector(conteudo, aleatorio=random):
    """Simula um "detector de IA" automático, que pode errar.

    O detector acerta com a probabilidade definida em PRECISAO_DETECTOR para
    o nível do texto. A confiança exibida é sorteada à parte, ou seja, um
    detector "97% confiante" pode estar completamente errado — a ideia é
    mostrar que resultados automáticos precisam ser conferidos.

    Args:
        conteudo (dict): texto da rodada.
        aleatorio: gerador de números aleatórios.

    Returns:
        dict: {"palpite": "humano" ou "ia", "confianca": int de 0 a 100}.
    """
    acertou = aleatorio.random() < PRECISAO_DETECTOR[conteudo["dificuldade"]]
    palpite = conteudo["origem"] if acertou else outra_origem(conteudo["origem"])
    confianca = aleatorio.randint(CONFIANCA_MIN, CONFIANCA_MAX)
    return {"palpite": palpite, "confianca": confianca}


def novo_jogo(conteudos, aleatorio=random):
    """Cria o dicionário com todo o estado de uma nova partida.

    Args:
        conteudos (list[dict]): banco de conteúdos.
        aleatorio: gerador de números aleatórios.

    Returns:
        dict: estado inicial da partida.
    """
    rodadas = sortear_rodadas(conteudos, aleatorio)
    return {
        "rodadas": rodadas,
        "detector": [simular_detector(c, aleatorio) for c in rodadas],
        "indice": 0,
        "pontos": 0,
        "vidas": VIDAS_INICIAIS,
        "acertos": 0,
        "tempo_restante": float(TEMPO_LIMITE),
        "acertou": None,
        "desconfiou_e_acertou": 0,   # acertou contrariando o detector
        "enganado_pelo_detector": 0,  # errou seguindo o detector
        "motivo_fim": None,
        "nome": "",
        "salvo": False,
        "novo_recorde": False,
    }


def conteudo_atual(jogo):
    """Retorna o texto da rodada atual."""
    return jogo["rodadas"][jogo["indice"]]


def detector_atual(jogo):
    """Retorna o resultado do detector simulado para a rodada atual."""
    return jogo["detector"][jogo["indice"]]


def responder(jogo, escolha):
    """Registra a resposta do jogador na rodada atual.

    Acerto soma os pontos do nível; erro tira uma vida. Também contabiliza
    se o jogador confiou ou não no detector automático.

    Args:
        jogo (dict): estado da partida (é alterado).
        escolha (str): "humano" ou "ia".

    Returns:
        bool: True se acertou.
    """
    conteudo = conteudo_atual(jogo)
    palpite_detector = detector_atual(jogo)["palpite"]
    acertou = escolha == conteudo["origem"]

    if acertou:
        jogo["pontos"] += PONTOS_POR_NIVEL[conteudo["dificuldade"]]
        jogo["acertos"] += 1
        if palpite_detector != conteudo["origem"]:
            jogo["desconfiou_e_acertou"] += 1
    else:
        jogo["vidas"] -= 1
        if palpite_detector == escolha:
            jogo["enganado_pelo_detector"] += 1

    jogo["acertou"] = acertou
    return acertou


def definir_motivo_fim(jogo):
    """Define por que a partida terminou: vitória, falta de vidas ou de tempo.

    Args:
        jogo (dict): estado da partida (recebe a chave "motivo_fim").

    Returns:
        str: VITORIA, SEM_VIDAS ou SEM_TEMPO.
    """
    if jogo["vidas"] <= 0:
        motivo = SEM_VIDAS
    elif jogo["tempo_restante"] <= 0:
        motivo = SEM_TEMPO
    else:
        motivo = VITORIA
    jogo["motivo_fim"] = motivo
    return motivo


def avancar(jogo):
    """Passa para a próxima rodada ou encerra a partida.

    Args:
        jogo (dict): estado da partida.

    Returns:
        str: próximo estado da tela (JOGANDO ou FIM).
    """
    jogo["indice"] += 1
    if jogo["vidas"] <= 0 or jogo["indice"] >= len(jogo["rodadas"]):
        definir_motivo_fim(jogo)
        return FIM
    return JOGANDO


def atualizar_tempo(jogo, dt):
    """Desconta o tempo que passou do cronômetro da partida.

    Args:
        jogo (dict): estado da partida.
        dt (float): segundos desde o último quadro.

    Returns:
        bool: True se o tempo acabou.
    """
    jogo["tempo_restante"] = max(0.0, jogo["tempo_restante"] - dt)
    if jogo["tempo_restante"] <= 0:
        definir_motivo_fim(jogo)
        return True
    return False


def formatar_tempo(segundos):
    """Formata segundos como "m:ss" (ex.: 75 -> "1:15")."""
    segundos = max(0, int(round(segundos)))
    return f"{segundos // 60}:{segundos % 60:02d}"


def calcular_aproveitamento(acertos, total):
    """Calcula a porcentagem de acertos (inteiro de 0 a 100)."""
    if total <= 0:
        return 0
    return round(acertos * 100 / total)


def mensagem_desempenho(aproveitamento):
    """Retorna uma avaliação curta do desempenho a partir da porcentagem de acertos."""
    if aproveitamento == 100:
        return "Investigador(a) exemplar!"
    if aproveitamento >= 70:
        return "Ótimo olhar crítico!"
    if aproveitamento >= 40:
        return "Bom começo, mas desconfie mais das aparências."
    return "Cuidado: aparências enganam, tanto em textos quanto em detectores."


def reflexao_detector(jogo):
    """Gera a mensagem final sobre a relação do jogador com o detector automático."""
    if jogo["enganado_pelo_detector"] > 0:
        return (f"Você seguiu o detector e errou {jogo['enganado_pelo_detector']} vez(es). "
                "Ferramentas automáticas também erram: confira antes de confiar.")
    if jogo["desconfiou_e_acertou"] > 0:
        return (f"Você contrariou o detector e acertou {jogo['desconfiou_e_acertou']} vez(es). "
                "Pensamento crítico vale mais que uma porcentagem na tela.")
    return "O detector é só uma pista: a decisão final sempre deve ser revisada por uma pessoa."


def digitar_nome(nome, texto):
    """Acrescenta caracteres ao nome digitado, respeitando o tamanho máximo.

    Args:
        nome (str): nome atual.
        texto (str): caracteres digitados.

    Returns:
        str: nome atualizado.
    """
    texto = texto.replace(";", "")
    return (nome + texto)[:TAMANHO_MAX_NOME]
