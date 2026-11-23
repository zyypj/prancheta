from rich.color import Color
from rich.markup import escape

LETRAS_PARA_GRADIENTE = 4


def para_hex(cor):
    """
    Converte uma cor do rich, por nome ou em hexadecimal, para o formato "#rrggbb".

    Args:
        cor (str): Cor por nome, como "bright_red", ou em hexadecimal.

    Returns:
        str: Cor no formato "#rrggbb".
    """
    rgb = Color.parse(cor).get_truecolor()
    return f"#{rgb.red:02x}{rgb.green:02x}{rgb.blue:02x}"


def cores_do_clube(clube):
    """
    Obtém a cor primária e a secundária de um clube; sem secundária, repete a primária.

    Args:
        clube (dict): Clube, ou time de uma partida, com "cores" ou ao menos "cor".

    Returns:
        tuple[str, str]: Cores primária e secundária, no formato "#rrggbb".
    """
    cores = clube.get("cores") or [clube["cor"], clube["cor"]]
    return para_hex(cores[0]), para_hex(cores[1])


def misturar(inicio, fim, fracao):
    """
    Calcula a cor intermediária entre duas cores.

    Args:
        inicio (str): Cor inicial, no formato "#rrggbb".
        fim (str): Cor final, no formato "#rrggbb".
        fracao (float): Posição entre as duas, de 0 (inicial) a 1 (final).

    Returns:
        str: Cor intermediária, no formato "#rrggbb".
    """
    canais = [
        round(int(inicio[i : i + 2], 16) + (int(fim[i : i + 2], 16) - int(inicio[i : i + 2], 16)) * fracao)
        for i in (1, 3, 5)
    ]
    return "#" + "".join(f"{canal:02x}" for canal in canais)


def nome_com_gradiente(clube, texto=None, negrito=True):
    """
    Pinta um texto letra por letra, indo da cor primária à secundária do clube.

    Textos com menos de LETRAS_PARA_GRADIENTE (4) letras, como as siglas, ficam só na cor primária.

    Args:
        clube (dict): Clube, ou time de uma partida, com as cores.
        texto (str | None): Texto a pintar. Padrão None, que usa o nome do clube.
        negrito (bool): Se o texto fica em negrito. Padrão True.

    Returns:
        str: Texto com marcação do rich.
    """
    texto = clube["nome"] if texto is None else texto
    primaria, secundaria = cores_do_clube(clube)
    estilo = "bold " if negrito else ""
    letras = sum(1 for letra in texto if not letra.isspace())
    if letras < LETRAS_PARA_GRADIENTE or primaria == secundaria:
        return f"[{estilo}{primaria}]{escape(texto)}[/]"
    partes = []
    posicao = 0
    for letra in texto:
        if letra.isspace():
            partes.append(letra)
            continue
        cor = misturar(primaria, secundaria, posicao / (letras - 1))
        partes.append(f"[{estilo}{cor}]{escape(letra)}[/]")
        posicao += 1
    return "".join(partes)
