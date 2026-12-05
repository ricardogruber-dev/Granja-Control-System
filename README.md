# Granja Control

Sistema web simples para controlar despesas, coleta de ovos, faturamento e lucro mensal de uma granja.

![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-black?logo=flask)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3.3-7952B3?logo=bootstrap&logoColor=white)

Sobre
O Granja Control substitui anotações em papel por um painel web local. Ele permite registrar o que a granja gasta, quantos ovos são coletados por dia e quanto é faturado, calculando automaticamente o lucro do mês (faturamento menos despesas).

Desenvolvido como projeto final do 1º semestre do curso Técnico em Desenvolvimento de Sistemas no SENAI, o sistema foi pensado para pequenos produtores que querem acompanhar as contas da granja sem depender de planilhas ou de um banco de dados complexo. Todos os registros ficam salvos localmente em arquivos JSON na própria pasta do projeto.

## Funcionalidades

- **Menu principal** com acesso a todas as telas.
- **Despesas**
  - Cadastro, edição e exclusão de categorias de despesa (renomear uma categoria atualiza os gastos já lançados).
  - Lançamento de valor por categoria. Lançar novamente na mesma categoria **substitui** o valor, a data e a hora do gasto existente.
  - Histórico com edição e exclusão de cada gasto e total geral.
- **Coleta de ovos**
  - Registro da quantidade diária.
  - Histórico com filtro por mês, edição, exclusão e total de ovos do mês.
- **Faturamento diário**
  - Registro do valor ganho no dia.
  - Histórico com filtro por mês, edição, exclusão e total do mês.
- **Lucro mensal**
  - Tabela com o faturamento por dia, filtrada por mês.
  - Totais de faturamento, despesas e lucro (verde se positivo, vermelho se negativo).
  - Grava o resumo calculado em `resumo_mensal.json` a cada acesso à tela.
- **Campo de dinheiro estilo Pix** (`static/moeda.js`): você digita só números e os dois últimos viram centavos (ex.: `123456` → `1.234,56`).

## Tecnologias e versões

| Tecnologia | Uso | Versão |
|---|---|---|
| Python | Linguagem do back-end | 3.14.10 |
| Flask | Framework web e templates (Jinja2) | 3.1.3 |
| Bootstrap | Estilo e modais (via CDN jsDelivr) | 5.3.3 |
| JavaScript | Máscara de moeda | — |
| JSON | Armazenamento dos dados | — |

## Pré-requisitos

- Python 3 (testado com a versão 3.14.10)
- `pip`
- Conexão com a internet para carregar o Bootstrap pelo CDN

## Instalação e configuração

```bash
# 1. Clone o repositório
git clone https://github.com/ricardogruber-dev/Granja-Control-System.git
cd Granja-Control-System

# 2. Crie e ative um ambiente virtual
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

# 3. Instale as dependências
pip install flask
```

Não há arquivo `.env` nem variáveis de ambiente: nenhuma configuração extra é necessária.

Os arquivos JSON são lidos da mesma pasta do `app.py`. Se um arquivo não existir, ele é tratado como vazio e criado no primeiro registro.

## Como executar

```bash
python app.py
```

O servidor sobe em modo debug. Acesse o endereço mostrado no terminal (por padrão do Flask, `http://127.0.0.1:5000`).

### Como usar

1. Em **Despesas**, cadastre as categorias (ex.: ração, vacina) e depois lance o valor de cada uma.
2. Em **Coleta de Ovos**, informe a quantidade do dia.
3. Em **Faturamento Diário**, informe o valor recebido no dia.
4. Em **Lucro Mensal**, escolha o mês para ver faturamento, despesas e lucro.

## Estrutura de pastas

```text
Granja-Control-System/
├── app.py                  # Aplicação Flask (rotas e regras)
├── static/
│   ├── moeda.js            # Máscara de dinheiro
│   └── Gemini_Generated_Image_...png   # Imagem de fundo
├── templates/
│   ├── menu.html           # Menu principal
│   ├── index.html          # Despesas
│   ├── ovos.html           # Coleta de ovos
│   ├── faturamento.html    # Faturamento diário
│   └── lucro.html          # Lucro mensal
├── nome_despesas.json      # Categorias de despesa
├── gastos.json             # Gastos lançados
├── ovos.json               # Registros de ovos
├── faturamento.json        # Registros de faturamento
└── resumo_mensal.json      # Resumo de lucro por mês (gerado pela tela de lucro)
```

## Arquitetura

```mermaid
flowchart LR
    Navegador -->|HTTP| Flask["app.py (Flask)"]
    Flask -->|render_template| Templates["templates/*.html"]
    Flask <-->|leitura e escrita| JSON[("Arquivos JSON")]
    Templates --> Static["static/moeda.js"]
```

## Rotas principais

| Método | Rota | Descrição |
|---|---|---|
| GET | `/` | Menu principal |
| GET | `/despesas` | Tela de despesas |
| POST | `/Despesas` | Cadastra categoria |
| POST | `/registrar_despesa_gasto` | Lança o valor de um gasto |
| POST | `/editar_despesa/<indice>` | Edita um gasto |
| POST | `/excluir_despesa/<indice>` | Exclui um gasto |
| POST | `/editar_categoria/<indice>` | Renomeia categoria |
| POST | `/excluir_categoria/<indice>` | Exclui categoria |
| GET | `/ovos?EscolherMes=MM/AAAA` | Tela de ovos |
| POST | `/registrar_ovos` | Registra ovos |
| POST | `/editar_ovos/<indice>` | Edita registro de ovos |
| POST | `/excluir_ovos/<indice>` | Exclui registro de ovos |
| GET | `/faturamento?EscolherMes=MM/AAAA` | Tela de faturamento |
| POST | `/registrar_faturamento` | Registra faturamento |
| POST | `/editar_faturamento/<indice>` | Edita faturamento |
| POST | `/excluir_faturamento/<indice>` | Exclui faturamento |
| GET | `/lucro?EscolherMes=MM/AAAA` | Tela de lucro mensal |

O `<indice>` é a posição do registro no arquivo JSON correspondente.

## Limitações conhecidas

- Na tela de **Lucro**, o total de despesas soma **todos** os gastos de `gastos.json`, sem filtrar pelo mês selecionado.
- A lista de meses da tela de lucro vem apenas dos registros de faturamento.
- Não há autenticação nem banco de dados no momento

## Autor

- Autor: Ricardo ([ricardogruber-dev](https://github.com/ricardogruber-dev/Granja-Control-System.git))