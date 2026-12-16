# 🎬 GeekList — Organizador de Animes e Séries

Aplicação de linha de comando (CLI) desenvolvida em **Python** para gerenciar catálogos pessoais de animes e séries, com operações completas de **CRUD** (Create, Read, Update, Delete), relatórios estatísticos e persistência local em arquivo de texto.

---

## ✨ Funcionalidades

* **Cadastro com validação:** Impede códigos duplicados (chave primária alfanumérica), títulos repetidos, caracteres inválidos e episódios fora do intervalo permitido.
* **Listagem formatada:** Exibe os registros em tabela alinhada no terminal com destaque visual por status.
* **Atualização parcial:** Permite alterar apenas os campos desejados mantendo os valores atuais ao pressionar `ENTER`.
* **Exclusão segura:** Exige confirmação antes de remover qualquer registro.
* **Relatórios:**
  * **Relatório Geral:** Ordenação alfabética, contagem por status, contagem por categoria e soma total de episódios assistidos.
  * **Relatório por Status:** Filtragem rápida por *Quero assistir*, *Assistindo* ou *Concluído*.

---

## 🏗️ Arquitetura e Boas Práticas Aplicadas

* **Separação de responsabilidades:** Lógica de interface e regras de negócio isoladas em `geeklist.py`, enquanto a camada de leitura e escrita fica encapsulada em `FunCrud.py`.
* **Gravação atômica (anti-corrupção):** Os dados são gravados primeiro em um arquivo temporário (`.tmp`) e substituem o arquivo principal apenas após o sucesso da escrita (`os.replace`).
* **Tratamento de encoding e falhas:** Suporte automático a `UTF-8` e `Windows-1252`, ignorando linhas corrompidas sem interromper a execução.
* **Dependência opcional:** Utiliza `colorama` para estilização no terminal, mas conta com *fallback* nativo caso a biblioteca não esteja instalada.

---

## 📂 Estrutura do Projeto

```text
geeklist/
├── geeklist.py      # Interface CLI, menus, validações e relatórios
├── FunCrud.py       # Camada de persistência (Load_Txt e Save_Txt)
├── geeklist.txt     # Base de dados local (separada por '|')
└── README.md        # Documentação do projeto

🚀 Como Executar
Certifique-se de ter o Python 3 instalado na sua máquina.

Clone este repositório ou baixe os arquivos para uma mesma pasta:

Bash
git clone [https://github.com/SEU-USUARIO/geeklist.git](https://github.com/SEU-USUARIO/geeklist.git)
cd geeklist
(Opcional) Instale a biblioteca colorama para visualizar as cores no terminal:

Bash
pip install colorama
Execute o programa:

Bash
python geeklist.py
🛠️ Tecnologias Utilizadas
Python 3 (bibliotecas padrão os e unicodedata)

Colorama (estilização opcional de terminal)

Persistência em arquivo .txt com delimitador customizado (|)

*(Lembre-se apenas de trocar `SEU-USUARIO` na linha do `git clone` pelo seu nome de usuário real do GitHub).*

---

