"""Leitura e gravação de arquivos do jogo: banco de conteúdos, recorde e ranking."""

import json
import os

ORIGENS_VALIDAS = ("humano", "ia")
DIFICULDADES_VALIDAS = ("facil", "medio", "dificil")
CAMPOS_OBRIGATORIOS = ("texto", "origem", "dificuldade", "explicacao")


def conteudo_valido(item):
    """Verifica se um item do banco de conteúdos tem todos os campos e valores corretos.

    Args:
        item (dict): conteúdo lido do arquivo.

    Returns:
        bool: True se o item pode ser usado no jogo.
    """
    if not isinstance(item, dict):
        return False
    for campo in CAMPOS_OBRIGATORIOS:
        if campo not in item or not str(item[campo]).strip():
            return False
    return item["origem"] in ORIGENS_VALIDAS and item["dificuldade"] in DIFICULDADES_VALIDAS


def carregar_conteudos(caminho):
    """Lê o banco de conteúdos (textos a serem analisados) de um arquivo JSON.

    Itens inválidos são ignorados para que um erro de digitação no arquivo
    não derrube o jogo.

    Args:
        caminho (str): caminho do arquivo JSON.

    Returns:
        list[dict]: lista de conteúdos válidos.
    """
    with open(caminho, "r", encoding="utf-8") as arquivo:
        itens = json.load(arquivo)
    return [item for item in itens if conteudo_valido(item)]


def carregar_recorde(caminho):
    """Lê a melhor pontuação registrada.

    Args:
        caminho (str): caminho do arquivo de recorde.

    Returns:
        int: o recorde salvo, ou 0 se o arquivo não existir ou estiver vazio/inválido.
    """
    if not os.path.exists(caminho):
        return 0
    with open(caminho, "r", encoding="utf-8") as arquivo:
        conteudo = arquivo.read().strip()
    return int(conteudo) if conteudo.isdigit() else 0


def salvar_recorde(caminho, pontos):
    """Grava a pontuação como novo recorde se ela for maior que o atual.

    Args:
        caminho (str): caminho do arquivo de recorde.
        pontos (int): pontuação obtida na partida.

    Returns:
        bool: True se a pontuação virou o novo recorde.
    """
    if pontos <= carregar_recorde(caminho):
        return False
    with open(caminho, "w", encoding="utf-8") as arquivo:
        arquivo.write(str(pontos))
    return True


def ler_linha_ranking(linha):
    """Converte uma linha do arquivo de ranking ("nome;pontos") em tupla.

    Args:
        linha (str): linha lida do arquivo.

    Returns:
        tuple | None: (nome, pontos) ou None se a linha estiver mal formatada.
    """
    partes = linha.strip().split(";")
    if len(partes) != 2 or not partes[1].isdigit():
        return None
    return (partes[0], int(partes[1]))


def ordenar_ranking(ranking):
    """Ordena o ranking da maior para a menor pontuação.

    Args:
        ranking (list[tuple]): lista de (nome, pontos).

    Returns:
        list[tuple]: nova lista ordenada.
    """
    return sorted(ranking, key=lambda registro: registro[1], reverse=True)


def carregar_ranking(caminho):
    """Lê todas as partidas registradas no ranking, já ordenadas.

    Args:
        caminho (str): caminho do arquivo de ranking.

    Returns:
        list[tuple]: lista de (nome, pontos), da maior para a menor pontuação.
    """
    if not os.path.exists(caminho):
        return []
    ranking = []
    with open(caminho, "r", encoding="utf-8") as arquivo:
        for linha in arquivo:
            registro = ler_linha_ranking(linha)
            if registro is not None:
                ranking.append(registro)
    return ordenar_ranking(ranking)


def limpar_nome(nome):
    """Prepara o nome digitado para ser salvo no ranking.

    Remove espaços extras e o caractere ";" (usado como separador no arquivo).
    Nome vazio vira "Anônimo".

    Args:
        nome (str): nome digitado pelo jogador.

    Returns:
        str: nome pronto para gravação.
    """
    nome = nome.replace(";", "").strip()
    return nome if nome else "Anônimo"


def salvar_no_ranking(caminho, nome, pontos):
    """Acrescenta uma partida ao final do arquivo de ranking.

    Args:
        caminho (str): caminho do arquivo de ranking.
        nome (str): nome do jogador.
        pontos (int): pontuação da partida.
    """
    with open(caminho, "a", encoding="utf-8") as arquivo:
        arquivo.write(f"{limpar_nome(nome)};{pontos}\n")
