from datetime import datetime
from pathlib import Path

from config import PASTA_SAVES, VERSOES_DE_SAVE_ACEITAS
from persistencia.arquivos import gravar_pickle, ler_json, ler_pickle

EXTENSAO_DO_SAVE = ".pkl"
EXTENSAO_DO_SAVE_ANTIGO = ".json"


def nome_do_arquivo(tecnico):
    """
    Gera um nome de arquivo seguro a partir do nome do técnico.

    Converte o nome para minúsculas, troca todo caractere que não seja letra ou número por "_" e remove os "_"
    das pontas. Se nada sobrar, usa "tecnico".

    Args:
        tecnico (str): Nome do técnico.

    Returns:
        str: Nome base do arquivo, sem extensão.
    """
    base = "".join(letra if letra.isalnum() else "_" for letra in tecnico.strip().lower())
    return base.strip("_") or "tecnico"


def caminho_do_save(tecnico):
    """
    Monta o caminho do arquivo de save de um técnico.

    Args:
        tecnico (str): Nome do técnico.

    Returns:
        Path: Caminho do arquivo .pkl dentro de PASTA_SAVES (dados/saves).
    """
    return PASTA_SAVES / f"{nome_do_arquivo(tecnico)}{EXTENSAO_DO_SAVE}"


def ler_arquivo_de_save(caminho):
    """
    Lê o conteúdo de um arquivo de save, seja ele pickle ou JSON.

    Os saves são gravados com pickle (.pkl). Saves de versões anteriores do jogo, gravados em JSON, continuam
    sendo lidos pela extensão .json. Os erros de leitura ficam a cargo de ler_pickle e ler_json, que devolvem
    None quando o arquivo não pode ser lido.

    Args:
        caminho (Path): Caminho do arquivo de save.

    Returns:
        Any: Conteúdo do arquivo ou None em caso de erro.
    """
    if caminho.suffix == EXTENSAO_DO_SAVE_ANTIGO:
        return ler_json(caminho)
    return ler_pickle(caminho)


def salvar_jogo(estado):
    """
    Salva o estado da temporada em arquivo binário com pickle.

    Registra a data e a hora do salvamento no campo "salvo_em" (formato dd/mm/aaaa hh:mm) e grava o estado
    inteiro no arquivo do técnico, sobrescrevendo o save anterior.

    Args:
        estado (dict): Estado atual da temporada.

    Returns:
        bool: True se o save foi gravado, False em caso de erro.
    """
    estado["salvo_em"] = datetime.now().strftime("%d/%m/%Y %H:%M")
    return gravar_pickle(caminho_do_save(estado["tecnico"]), estado)


def listar_saves():
    """
    Lista os jogos salvos disponíveis para carregar.

    Percorre os arquivos .pkl de PASTA_SAVES e os saves antigos em .json que ainda não têm um .pkl com o mesmo
    nome, do modificado mais recentemente para o mais antigo. Ignora os que não são um dicionário, que têm uma
    versão fora de VERSOES_DE_SAVE_ACEITAS ou que estão sem algum dado do resumo (técnico, clube ou rodada),
    sem derrubar a lista. Se a pasta não puder ser lida, o erro é capturado por try/except e a função devolve
    uma lista vazia.

    Returns:
        list: Dicionários com caminho, técnico, nome do clube, temporada, rodada e data do salvamento de cada
            save válido.
    """
    try:
        novos = list(PASTA_SAVES.glob(f"*{EXTENSAO_DO_SAVE}"))
        antigos = [
            caminho
            for caminho in PASTA_SAVES.glob(f"*{EXTENSAO_DO_SAVE_ANTIGO}")
            if not caminho.with_suffix(EXTENSAO_DO_SAVE).exists()
        ]
        arquivos = sorted(novos + antigos, key=lambda caminho: caminho.stat().st_mtime, reverse=True)
    except OSError:
        return []
    saves = []
    for caminho in arquivos:
        estado = ler_arquivo_de_save(caminho)
        if not isinstance(estado, dict) or estado.get("versao") not in VERSOES_DE_SAVE_ACEITAS:
            continue
        try:
            saves.append(
                {
                    "caminho": caminho,
                    "tecnico": estado["tecnico"],
                    "clube": estado["clubes"][estado["clube_id"]]["nome"],
                    "temporada": estado.get("temporada", 1),
                    "rodada": estado["rodada"],
                    "total_rodadas": len(estado["calendario"]),
                    "salvo_em": estado.get("salvo_em", "-"),
                }
            )
        except (KeyError, TypeError):
            continue
    return saves


def carregar_jogo(caminho):
    """
    Carrega uma temporada salva a partir do arquivo de save.

    Rejeita o arquivo se ele não for um dicionário ou tiver uma versão fora de VERSOES_DE_SAVE_ACEITAS; saves
    da versão 2 são aceitos para serem migrados depois. O pickle já devolve as tuplas como tuplas, mas os saves
    antigos em JSON guardam tuplas como listas; por isso, os jogos do calendário e os confrontos de cada fase
    da copa são convertidos de volta para tuplas. Se essa estrutura estiver incompleta ou malformada, o erro é
    capturado por try/except e o save é rejeitado.

    Args:
        caminho (str | Path): Caminho do arquivo de save.

    Returns:
        dict | None: Estado da temporada restaurado ou None se o save for inválido.
    """
    estado = ler_arquivo_de_save(Path(caminho))
    if not isinstance(estado, dict) or estado.get("versao") not in VERSOES_DE_SAVE_ACEITAS:
        return None
    try:
        estado["calendario"] = [[tuple(jogo) for jogo in rodada] for rodada in estado["calendario"]]
        confrontos = estado["copa"]["confrontos"]
        estado["copa"]["confrontos"] = {fase: [tuple(jogo) for jogo in jogos] for fase, jogos in confrontos.items()}
    except (KeyError, TypeError, AttributeError):
        return None
    return estado
