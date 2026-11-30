import json
import os
import pickle


def ler_json(caminho, padrao=None):
    """
    Lê e interpreta um arquivo JSON.

    O arquivo é aberto em UTF-8 dentro de um try/except: se ele não existir, não puder ser lido ou tiver JSON
    inválido, a função não interrompe o jogo e devolve o valor padrão.

    Args:
        caminho (str | Path): Caminho do arquivo JSON.
        padrao (Any): Valor devolvido em caso de erro. Padrão: None.

    Returns:
        Any: Conteúdo do JSON convertido para objetos Python ou o valor padrão em caso de erro.
    """
    try:
        with open(caminho, encoding="utf-8") as arquivo:
            return json.load(arquivo)
    except (OSError, json.JSONDecodeError):
        return padrao


def ler_pickle(caminho, padrao=None):
    """
    Lê um arquivo binário gravado com pickle.

    O arquivo é aberto em modo binário dentro de um try/except: se ele não existir, não puder ser lido, estiver
    cortado ou não for um pickle válido, a função não interrompe o jogo e devolve o valor padrão.

    Args:
        caminho (str | Path): Caminho do arquivo pickle.
        padrao (Any): Valor devolvido em caso de erro. Padrão: None.

    Returns:
        Any: Objeto Python guardado no arquivo ou o valor padrão em caso de erro.
    """
    try:
        with open(caminho, "rb") as arquivo:
            return pickle.load(arquivo)
    except (OSError, EOFError, pickle.UnpicklingError, AttributeError, ImportError, IndexError, TypeError, ValueError):
        return padrao


def gravar_pickle(caminho, dados):
    """
    Grava dados em um arquivo binário com pickle.

    Cria a pasta de destino se ela não existir e escreve os dados em modo binário. O pickle guarda os tipos do
    Python como eles são, então tuplas continuam tuplas ao serem lidas de volta. Erros de sistema de arquivos
    ou dados que o pickle não consegue gravar são capturados por try/except e indicados no retorno.

    Args:
        caminho (str | Path): Caminho do arquivo pickle.
        dados (Any): Dados a serem gravados.

    Returns:
        bool: True se a gravação foi concluída, False em caso de erro.
    """
    try:
        os.makedirs(os.path.dirname(caminho), exist_ok=True)
        with open(caminho, "wb") as arquivo:
            pickle.dump(dados, arquivo)
        return True
    except (OSError, pickle.PicklingError, AttributeError, TypeError):
        return False


def ler_linhas_txt(caminho):
    """
    Lê as linhas de um arquivo de texto.

    Remove os espaços das pontas de cada linha e descarta as linhas vazias. Se o arquivo não puder ser aberto,
    o erro é capturado por try/except e a função devolve uma lista vazia.

    Args:
        caminho (str | Path): Caminho do arquivo de texto.

    Returns:
        list: Linhas não vazias do arquivo ou lista vazia em caso de erro.
    """
    try:
        with open(caminho, encoding="utf-8") as arquivo:
            return [linha.strip() for linha in arquivo if linha.strip()]
    except OSError:
        return []


def anexar_txt(caminho, texto):
    """
    Acrescenta um texto ao final de um arquivo de texto.

    Cria a pasta de destino se ela não existir, remove os espaços e quebras de linha do fim do texto e grava
    em UTF-8 seguido de uma única quebra de linha. Erros de sistema de arquivos são capturados por try/except
    e indicados no retorno.

    Args:
        caminho (str | Path): Caminho do arquivo de texto.
        texto (str): Texto a ser acrescentado.

    Returns:
        bool: True se o texto foi gravado, False em caso de erro.
    """
    try:
        os.makedirs(os.path.dirname(caminho), exist_ok=True)
        with open(caminho, "a", encoding="utf-8") as arquivo:
            arquivo.write(texto.rstrip() + "\n")
        return True
    except OSError:
        return False
