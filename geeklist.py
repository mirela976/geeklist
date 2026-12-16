"""
GeekList - Organizador de Animes e Séries
Mini Produto de Software com persistência em arquivo .txt e CRUD completo.

Requisitos: geeklist.txt e FunCrud.py na mesma pasta deste script.
Dependência opcional: colorama (apenas para cores no terminal).
"""

import os
import unicodedata

import FunCrud as FC

try:
    from colorama import Fore, Style
    from colorama import init as iniciar_cores
    iniciar_cores()
except ImportError:  # sem colorama o programa funciona normalmente, apenas sem cores
    class _SemCores:
        def __getattr__(self, nome):
            return ""

    Fore = _SemCores()
    Style = _SemCores()


CATEGORIAS = ["Anime", "Série"]
STATUS = ["Quero assistir", "Assistindo", "Concluído"]
CABECALHO = ["Código", "Título", "Categoria", "Episódio", "Status"]

MAX_CODIGO = 10
MAX_TITULO = 60
MAX_EPISODIO = 9999
LARGURA_BOX = 50


# ============================================================ tela e mensagens

def limpar_tela():
    os.system("cls" if os.name == "nt" else "clear")


def pausar():
    input(Fore.YELLOW + "\n  Pressione ENTER para continuar..." + Style.RESET_ALL)


def erro(mensagem):
    print(Fore.RED + "  ✖ " + mensagem + Style.RESET_ALL)


def aviso(mensagem):
    print(Fore.YELLOW + "  ⚠ " + mensagem + Style.RESET_ALL)


def sucesso(mensagem):
    print(Fore.GREEN + "  ✔ " + mensagem + Style.RESET_ALL)


def titulo_secao(texto):
    print(Fore.MAGENTA + "\n  " + "═" * 60)
    print(Fore.LIGHTMAGENTA_EX + "  " + texto)
    print(Fore.MAGENTA + "  " + "═" * 60 + Style.RESET_ALL)


def exibir_banner():
    linhas = ["", "G E E K L I S T", "Organizador de Animes e Séries", ""]
    print(Fore.MAGENTA + "  ╔" + "═" * LARGURA_BOX + "╗")
    for linha in linhas:
        print("  ║" + linha.center(LARGURA_BOX) + "║")
    print("  ╚" + "═" * LARGURA_BOX + "╝" + Style.RESET_ALL)


def exibir_menu():
    opcoes = [
        ("1", "Cadastrar produção"),
        ("2", "Listar produções"),
        ("3", "Atualizar produção"),
        ("4", "Excluir produção"),
        ("5", "Relatório geral"),
        ("6", "Relatório por status"),
        ("0", "Sair"),
    ]
    print()
    for numero, texto in opcoes:
        print(Fore.CYAN + f"  [{numero}] " + Fore.WHITE + texto + Style.RESET_ALL)
    print(Fore.MAGENTA + "\n  " + "═" * 40 + Style.RESET_ALL)


def cor_status(status):
    return {
        "Quero assistir": Fore.CYAN,
        "Assistindo": Fore.GREEN,
        "Concluído": Fore.MAGENTA,
    }.get(status, "")


# ============================================================ validação de entrada

def normalizar(texto):
    """Minúsculas e sem acentos, para comparar o que o usuário digitou."""
    sem_acento = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode("ascii")
    return sem_acento.strip().lower()


def encontrar_opcao(texto, opcoes):
    for opcao in opcoes:
        if normalizar(opcao) == normalizar(texto):
            return opcao
    return None


def ler_texto(rotulo, maximo, atual=None):
    """Texto obrigatório. Se houver valor atual, ENTER o mantém."""
    sufixo = f" [{atual}]" if atual is not None else ""
    while True:
        valor = input(f"  {rotulo}{sufixo}: ").strip()
        if not valor and atual is not None:
            return atual
        if not valor:
            erro("Campo obrigatório.")
        elif "|" in valor:
            erro("O caractere '|' não é permitido.")
        elif len(valor) > maximo:
            erro(f"Use no máximo {maximo} caracteres.")
        else:
            return valor


def ler_codigo_novo(registros):
    """Código único (chave primária), com letras e números."""
    while True:
        codigo = input(f"  Código (letras e números, até {MAX_CODIGO} caracteres): ").strip().upper()
        if not codigo:
            erro("Código obrigatório.")
        elif not codigo.isalnum():
            erro("Use apenas letras e números, sem espaços ou símbolos.")
        elif len(codigo) > MAX_CODIGO:
            erro(f"O código deve ter no máximo {MAX_CODIGO} caracteres.")
        elif codigo in registros:
            erro(f"O código '{codigo}' já está cadastrado.")
        else:
            return codigo


def ler_titulo(registros, ignorar=None, atual=None):
    """Título obrigatório, sem repetir o título de outra produção."""
    while True:
        titulo = ler_texto("Título", MAX_TITULO, atual)
        for codigo, dados in registros.items():
            if codigo != ignorar and normalizar(dados[0]) == normalizar(titulo):
                erro(f"Já existe uma produção com esse título (código {codigo}).")
                break
        else:
            return titulo


def escolher(rotulo, opcoes, atual=None):
    """Escolha por número ou pelo nome. Se houver valor atual, ENTER o mantém."""
    print(f"  {rotulo}:")
    for indice, opcao in enumerate(opcoes, 1):
        print(f"      [{indice}] {opcao}")
    dica = f" (ENTER mantém '{atual}')" if atual is not None else ""
    while True:
        resposta = input(f"  Escolha{dica}: ").strip()
        if not resposta and atual is not None:
            return atual
        if resposta.isdecimal() and 1 <= int(resposta) <= len(opcoes):
            return opcoes[int(resposta) - 1]
        escolhido = encontrar_opcao(resposta, opcoes)
        if escolhido:
            return escolhido
        erro("Opção inválida. Digite o número ou o nome da opção.")


def ler_inteiro(rotulo, minimo, maximo, atual=None):
    """Número inteiro dentro de um intervalo. Se houver valor atual, ENTER o mantém."""
    sufixo = f" [{atual}]" if atual is not None else ""
    while True:
        texto = input(f"  {rotulo}{sufixo}: ").strip()
        if not texto and atual is not None:
            return atual
        try:
            numero = int(texto)
        except ValueError:
            erro("Digite um número inteiro.")
            continue
        if minimo <= numero <= maximo:
            return numero
        erro(f"O valor deve estar entre {minimo} e {maximo}.")


def pedir_codigo(registros, mensagem):
    """Pede um código já cadastrado. ENTER sem digitar nada retorna None (cancelar)."""
    while True:
        codigo = input(f"  {mensagem}: ").strip().upper()
        if not codigo:
            return None
        if codigo in registros:
            return codigo
        erro(f"Código '{codigo}' não encontrado. Tente novamente ou pressione ENTER para voltar.")


def salvar(registros):
    if FC.Save_Txt(registros):
        return True
    erro("Não foi possível gravar o arquivo. Verifique se ele não está aberto em outro programa.")
    return False


# ============================================================ operações CRUD

def cadastrar(registros):
    titulo_secao("CADASTRAR PRODUÇÃO")

    codigo = ler_codigo_novo(registros)
    titulo = ler_titulo(registros)
    categoria = escolher("Categoria", CATEGORIAS)
    episodio = ler_inteiro("Episódio atual", 0, MAX_EPISODIO)
    status = escolher("Status", STATUS)

    registros[codigo] = [titulo, categoria, episodio, status]
    if salvar(registros):
        sucesso(f"Produção '{titulo}' cadastrada com o código {codigo}.")
    else:
        del registros[codigo]


def listar(registros):
    titulo_secao("LISTA DE PRODUÇÕES")
    if not registros:
        aviso("Nenhuma produção cadastrada.")
        return
    imprimir_tabela(sorted(registros.items()))
    print(f"\n  Total: {len(registros)} produção(ões)")


def atualizar(registros):
    titulo_secao("ATUALIZAR PRODUÇÃO")

    codigo = pedir_codigo(registros, "Código da produção (ENTER para voltar)")
    if codigo is None:
        aviso("Operação cancelada.")
        return

    anterior = registros[codigo]
    titulo_atual, categoria_atual, episodio_atual, status_atual = anterior
    print(f"\n  Alterando [{codigo}] {titulo_atual}. Pressione ENTER para manter o valor atual.\n")

    novo = [
        ler_titulo(registros, ignorar=codigo, atual=titulo_atual),
        escolher("Categoria", CATEGORIAS, atual=categoria_atual),
        ler_inteiro("Episódio atual", 0, MAX_EPISODIO, atual=episodio_atual),
        escolher("Status", STATUS, atual=status_atual),
    ]

    registros[codigo] = novo
    if salvar(registros):
        sucesso(f"Produção [{codigo}] atualizada com sucesso.")
    else:
        registros[codigo] = anterior


def excluir(registros):
    titulo_secao("EXCLUIR PRODUÇÃO")

    codigo = pedir_codigo(registros, "Código da produção (ENTER para voltar)")
    if codigo is None:
        aviso("Operação cancelada.")
        return

    print(f"  Produção: [{codigo}] {registros[codigo][0]}")
    confirmacao = input("  Confirmar exclusão? (S/N): ").strip().upper()
    if confirmacao != "S":
        aviso("Exclusão cancelada.")
        return

    removido = registros.pop(codigo)
    if salvar(registros):
        sucesso(f"Produção '{removido[0]}' excluída com sucesso.")
    else:
        registros[codigo] = removido


# ============================================================ relatórios

def imprimir_tabela(pares):
    """Tabela com bordas. pares = [(codigo, [titulo, categoria, episodio, status]), ...]"""
    linhas = [[codigo, dados[0], dados[1], str(dados[2]), dados[3]] for codigo, dados in pares]

    larguras = [len(texto) for texto in CABECALHO]
    for linha in linhas:
        for indice, valor in enumerate(linha):
            larguras[indice] = max(larguras[indice], len(valor))

    def borda(esquerda, meio, direita):
        return esquerda + meio.join("─" * (largura + 2) for largura in larguras) + direita

    def formatar(valores, cores):
        celulas = [
            f" {cor}{valor.center(largura)}{Style.RESET_ALL} "
            for valor, largura, cor in zip(valores, larguras, cores)
        ]
        return "│" + "│".join(celulas) + "│"

    print(borda("┌", "┬", "┐"))
    print(formatar(CABECALHO, [Fore.LIGHTGREEN_EX] * len(CABECALHO)))
    print(borda("├", "┼", "┤"))
    for linha in linhas:
        print(formatar(linha, ["", "", "", "", cor_status(linha[4])]))
    print(borda("└", "┴", "┘"))


def relatorio_geral(registros):
    titulo_secao("RELATÓRIO GERAL")
    if not registros:
        aviso("Nenhuma produção cadastrada.")
        return

    imprimir_tabela(sorted(registros.items(), key=lambda par: normalizar(par[1][0])))

    print("\n  RESUMO")
    print(f"  Total de produções: {len(registros)}")
    for status in STATUS:
        quantidade = sum(1 for dados in registros.values() if dados[3] == status)
        print(f"  {cor_status(status)}{status:<16}{Style.RESET_ALL}: {quantidade}")
    for categoria in CATEGORIAS:
        quantidade = sum(1 for dados in registros.values() if dados[1] == categoria)
        print(f"  {categoria:<16}: {quantidade}")
    total_episodios = sum(dados[2] for dados in registros.values())
    print(f"  Total de episódios assistidos: {total_episodios}")


def relatorio_status(registros):
    titulo_secao("RELATÓRIO POR STATUS")

    status = escolher("Selecione o status", STATUS)
    filtrados = [(codigo, dados) for codigo, dados in sorted(registros.items()) if dados[3] == status]

    if not filtrados:
        aviso(f"Nenhuma produção com status '{status}'.")
        return

    imprimir_tabela(filtrados)
    print(f"\n  Total com status '{status}': {len(filtrados)}")


# ============================================================ menu principal

def main():
    try:
        registros, ignoradas = FC.Load_Txt()
    except Exception as erro_leitura:
        erro(f"Não foi possível abrir o repositório: {erro_leitura}")
        return

    acoes = {
        "1": cadastrar,
        "2": listar,
        "3": atualizar,
        "4": excluir,
        "5": relatorio_geral,
        "6": relatorio_status,
    }

    try:
        if ignoradas:
            aviso(f"{ignoradas} linha(s) inválida(s) do arquivo foram ignoradas.")
            pausar()

        while True:
            limpar_tela()
            exibir_banner()
            exibir_menu()
            opcao = input(Fore.LIGHTMAGENTA_EX + "\n  ➤ Selecione uma opção: " + Style.RESET_ALL).strip()

            if opcao == "0":
                break

            acao = acoes.get(opcao)
            if acao is None:
                erro("Opção inválida. Escolha um número do menu.")
            else:
                try:
                    acao(registros)
                except Exception as erro_inesperado:  # nenhum erro derruba o programa
                    erro(f"Ocorreu um erro inesperado: {erro_inesperado}")

            pausar()

    except (KeyboardInterrupt, EOFError):
        print()

    print(Fore.MAGENTA + "\n  Encerrando GeekList. Até a próxima!" + Style.RESET_ALL)


if __name__ == "__main__":
    main()
