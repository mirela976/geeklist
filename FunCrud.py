"""
FunCrud - Camada de persistência do GeekList.

Lê e grava o repositório 'geeklist.txt', com um registro por linha no formato:
    codigo|titulo|categoria|episodio|status
O código é a chave primária: não se repete dentro do arquivo.
"""

import os

SEPARADOR = "|"
NUM_CAMPOS = 5
CATEGORIAS_VALIDAS = ("Anime", "Série")
STATUS_VALIDOS = ("Quero assistir", "Assistindo", "Concluído")

# O arquivo fica sempre na mesma pasta deste módulo, independentemente
# do diretório a partir do qual o programa é executado.
CAMINHO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "geeklist.txt")


def _ler_linhas():
    """Lê o arquivo aceitando UTF-8 (com ou sem BOM) e, se necessário, Windows-1252."""
    with open(CAMINHO, "rb") as arquivo:
        bruto = arquivo.read()
    try:
        texto = bruto.decode("utf-8-sig")
    except UnicodeDecodeError:
        texto = bruto.decode("cp1252", errors="replace")
    return texto.splitlines()


def Load_Txt():
    """Carrega o repositório.

    Retorna (registros, ignoradas):
        registros -> {codigo: [titulo, categoria, episodio, status]}
        ignoradas -> quantidade de linhas inválidas ou com código repetido
    """
    registros = {}
    ignoradas = 0

    if not os.path.exists(CAMINHO):
        with open(CAMINHO, "w", encoding="utf-8"):
            pass
        return registros, ignoradas

    for linha in _ler_linhas():
        if not linha.strip():
            continue

        campos = [campo.strip() for campo in linha.split(SEPARADOR)]
        if len(campos) != NUM_CAMPOS:
            ignoradas += 1
            continue

        codigo, titulo, categoria, episodio, status = campos
        codigo = codigo.upper()

        valido = (
            bool(codigo)
            and bool(titulo)
            and categoria in CATEGORIAS_VALIDAS
            and status in STATUS_VALIDOS
            and episodio.isdecimal()
            and codigo not in registros
        )
        if not valido:
            ignoradas += 1
            continue

        registros[codigo] = [titulo, categoria, int(episodio), status]

    return registros, ignoradas


def Save_Txt(registros):
    """Grava o repositório. Retorna True se gravou e False se ocorreu falha.

    Escreve primeiro em um arquivo temporário e só depois substitui o original,
    para que uma falha no meio da gravação não corrompa os dados.
    """
    temporario = CAMINHO + ".tmp"
    try:
        with open(temporario, "w", encoding="utf-8") as arquivo:
            for codigo, (titulo, categoria, episodio, status) in registros.items():
                campos = [codigo, titulo, categoria, str(episodio), status]
                arquivo.write(SEPARADOR.join(campos) + "\n")
        os.replace(temporario, CAMINHO)
        return True
    except OSError:
        try:
            os.remove(temporario)
        except OSError:
            pass
        return False
