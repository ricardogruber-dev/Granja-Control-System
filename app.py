import json
import os
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

# ARQUIVOS JSON

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

ARQUIVO_CATEGORIAS = os.path.join(BASE_DIR, "nome_despesas.json")
ARQUIVO_GASTOS = os.path.join(BASE_DIR, "gastos.json")
ARQUIVO_OVOS = os.path.join(BASE_DIR, "ovos.json")
ARQUIVO_FATURAMENTO = os.path.join(BASE_DIR, "faturamento.json")
ARQUIVO_RESUMO = os.path.join(BASE_DIR, "resumo_mensal.json")


# FUNÇÕES DE ESCRITA E LEITURA

def ler_json(caminho, valor_padrao):
    if os.path.exists(caminho):
        with open(caminho, "r", encoding="utf-8") as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                return valor_padrao
    return valor_padrao

def salvar_json(caminho, dados):
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=4)


# FUNÇÕES AUXILIARES

def listar_meses(registros):
    """Retorna os meses (MM/AAAA) dos registros, do mais recente para o mais antigo."""
    meses = {item.get("data", "")[3:] for item in registros if len(item.get("data", "")) >= 10}
    meses = sorted(meses, key=lambda m: (m[3:], m[:2]), reverse=True)
    return meses or [datetime.now().strftime("%m/%Y")]

def converter_valor(texto):
    """Converte '12,50', '1.250,75' ou '12.50' para float. Levanta ValueError se inválido."""
    texto = texto.strip()
    if "," in texto:
        texto = texto.replace(".", "").replace(",", ".")
    valor = float(texto)
    if valor != valor or valor in (float("inf"), float("-inf")) or valor < 0:
        raise ValueError("valor inválido")
    return valor

@app.template_filter("moeda")
def formatar_moeda(valor):
    try:
        return f"{float(valor):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except (TypeError, ValueError):
        return "0,00"


# FUNÇÕES DA TELA 1 (DESPESAS)

def ler_categorias():
    return ler_json(ARQUIVO_CATEGORIAS, [])

def ler_gastos():
    return ler_json(ARQUIVO_GASTOS, [])

def salvar_nome_despesa(nova_categoria):
    nova_categoria = nova_categoria.strip()
    if not nova_categoria:
        return

    categorias = ler_categorias()
    if nova_categoria not in categorias:
        categorias.append(nova_categoria)
        salvar_json(ARQUIVO_CATEGORIAS, categorias)

def salvar_gasto(categoria, valor):
    gastos = ler_gastos()
    agora = datetime.now()
    data = agora.strftime("%d/%m/%Y")
    hora = agora.strftime("%H:%M:%S")

    for item in gastos:
        if item.get("categoria") == categoria:
            item["valor"] = valor
            item["data"] = data
            item["hora"] = hora
            break
    else:
        gastos.append({
            "categoria": categoria,
            "valor": valor,
            "data": data,
            "hora": hora
        })

    salvar_json(ARQUIVO_GASTOS, gastos)

def editar_categoria_por_indice(indice, novo_nome):
    novo_nome = novo_nome.strip()
    if not novo_nome:
        return

    categorias = ler_categorias()
    if not (0 <= indice < len(categorias)):
        return

    nome_antigo = categorias[indice]

    # Evita duplicar se já existir outro nome igual em outro índice
    if novo_nome in categorias and categorias.index(novo_nome) != indice:
        return

    categorias[indice] = novo_nome
    salvar_json(ARQUIVO_CATEGORIAS, categorias)

    # Atualiza o nome da categoria nos gastos já lançados
    if nome_antigo != novo_nome:
        gastos = ler_gastos()
        alterou_gasto = False
        for item in gastos:
            if item.get("categoria") == nome_antigo:
                item["categoria"] = novo_nome
                alterou_gasto = True
        if alterou_gasto:
            salvar_json(ARQUIVO_GASTOS, gastos)


def excluir_categoria_por_indice(indice):
    categorias = ler_categorias()
    if 0 <= indice < len(categorias):
        categorias.pop(indice)
        salvar_json(ARQUIVO_CATEGORIAS, categorias)

# FUNÇÕES DA TELA 2 (Ovos)
def ler_ovos():
    return ler_json(ARQUIVO_OVOS, [])

def salvar_ovos(quantidade):
    registros = ler_ovos()
    agora = datetime.now()

    registros.append({
        "quantidade": quantidade,
        "data": agora.strftime("%d/%m/%Y"),
        "hora": agora.strftime("%H:%M:%S")
    })

    salvar_json(ARQUIVO_OVOS, registros)

def obter_dados_tela_ovos(mes_solicitado=None):
    registros = ler_ovos()

    meses_disponiveis = listar_meses(registros)
    mes_selecionado = mes_solicitado if mes_solicitado in meses_disponiveis else meses_disponiveis[0]

    registros_do_mes = [
        {"indice": i, **r}
        for i, r in enumerate(registros)
        if r.get("data", "")[3:] == mes_selecionado
    ]
    total_ovos = sum(int(r.get("quantidade", 0)) for r in registros_do_mes)

    return {
        "meses": meses_disponiveis,
        "mes_selecionado": mes_selecionado,
        "registros": registros_do_mes,
        "total_ovos": total_ovos
    }

# FUNÇÕES DA TELA 3 (Faturamentos)

def ler_faturamento():
    return ler_json(ARQUIVO_FATURAMENTO, [])

def salvar_faturamento(valor_recebido):
    registros = ler_faturamento()
    agora = datetime.now()

    registros.append({
        "valor_ganho": valor_recebido,
        "data": agora.strftime("%d/%m/%Y"),
        "hora": agora.strftime("%H:%M:%S")
    })

    salvar_json(ARQUIVO_FATURAMENTO, registros)

def obter_dados_tela_faturamento(mes_solicitado=None):
    faturamentos = ler_faturamento()

    meses_disponiveis = listar_meses(faturamentos)
    mes_selecionado = mes_solicitado if mes_solicitado in meses_disponiveis else meses_disponiveis[0]

    # Enumera ANTES de filtrar para preservar o índice real em faturamento.json
    registros_mes = [
        {"indice": i, **item}
        for i, item in enumerate(faturamentos)
        if item.get("data", "")[3:] == mes_selecionado
    ]

    total_faturamento = sum(float(item.get("valor_ganho", 0)) for item in registros_mes)

    return {
        "meses": meses_disponiveis,
        "mes_selecionado": mes_selecionado,
        "registros": registros_mes,
        "total_faturamento": total_faturamento
    }

# FUNÇÕES DA TELA 4 (Lucro)

def ler_resumos():
    return ler_json(ARQUIVO_RESUMO, {})

def salvar_resumo_json(mes, faturamento, despesas, lucro):
    resumos = ler_resumos()
    resumos[mes] = {
        "faturamento": faturamento,
        "despesas": despesas,
        "lucro": lucro
    }
    salvar_json(ARQUIVO_RESUMO, resumos)

def obter_dados_tela_lucro(mes_solicitado=None):
    faturamentos = ler_faturamento()
    gastos = ler_gastos()

    meses_disponiveis = listar_meses(faturamentos)

    mes_selecionado = mes_solicitado if mes_solicitado in meses_disponiveis else meses_disponiveis[0]

    detalhes_dias = {}
    total_faturamento = 0.0

    for item in faturamentos:
        dia_data = item.get("data", "")
        if dia_data[3:] == mes_selecionado:
            val = float(item.get("valor_ganho", 0))
            total_faturamento += val
            detalhes_dias[dia_data] = detalhes_dias.get(dia_data, 0.0) + val

    total_despesas = sum(float(g.get("valor", 0)) for g in gastos)
    lucro_total = total_faturamento - total_despesas

    salvar_resumo_json(mes_selecionado, total_faturamento, total_despesas, lucro_total)

    linhas_tabela = [{"dia": dia, "valor": valor} for dia, valor in detalhes_dias.items()]

    return {
        "meses": meses_disponiveis,
        "mes_selecionado": mes_selecionado,
        "linhas": linhas_tabela,
        "total_faturamento": total_faturamento,
        "total_despesas": total_despesas,
        "lucro_total": lucro_total
    }


# ROTAS DO FLASK

# --- MENU PRINCIPAL (NOVA ROTA INICIAL) ---
@app.route("/", methods=['GET'])
def menu_principal():
    return render_template("menu.html")

# --- TELA 1: DESPESAS ---
@app.route("/despesas", methods=['GET'])
def index():
    categorias = ler_categorias()
    gastos = ler_gastos()
    gastos_com_indice = [{"indice": i, **item} for i, item in enumerate(gastos)]
    edit_cat = request.args.get("edit_cat", type=int)
    return render_template(
        "index.html",
        categorias=categorias,
        gastos=gastos_com_indice,
        edit_cat=edit_cat
    )


@app.route("/excluir_despesa/<int:indice>", methods=['POST'])
def excluir_despesa(indice):
    gastos = ler_gastos()
    if 0 <= indice < len(gastos):
        gastos.pop(indice)
        salvar_json(ARQUIVO_GASTOS, gastos)
    return redirect(url_for('index'))


@app.route("/editar_despesa/<int:indice>", methods=['POST'])
def editar_despesa(indice):
    gastos = ler_gastos()
    if 0 <= indice < len(gastos):
        nova_categoria = request.form.get('categoria')
        novo_valor = request.form.get('valor')

        if nova_categoria:
            gastos[indice]["categoria"] = nova_categoria.strip()
            salvar_nome_despesa(nova_categoria)

        if novo_valor:
            try:
                gastos[indice]["valor"] = converter_valor(novo_valor)
                agora = datetime.now()
                gastos[indice]["data"] = agora.strftime("%d/%m/%Y")
                gastos[indice]["hora"] = agora.strftime("%H:%M:%S")
            except ValueError:
                pass

        salvar_json(ARQUIVO_GASTOS, gastos)

    return redirect(url_for('index'))

@app.route("/Despesas", methods=['POST'])
def cadastrar_categoria():
    nova_categoria = request.form.get('nome_categoria', '')
    salvar_nome_despesa(nova_categoria)
    return redirect(url_for('index'))

@app.route("/registrar_despesa_gasto", methods=['POST'])
def registrar_gasto():
    categoria_selecionada = request.form.get('EscolherDespesa')
    valor_informado = request.form.get('valor')

    if categoria_selecionada and valor_informado:
        try:
            salvar_gasto(categoria_selecionada, converter_valor(valor_informado))
        except ValueError:
            pass

    return redirect(url_for('index'))

@app.route("/editar_categoria/<int:indice>", methods=['POST'])
def editar_categoria(indice):
    novo_nome = request.form.get('nome_categoria', '')
    editar_categoria_por_indice(indice, novo_nome)
    return redirect(url_for('index'))


@app.route("/excluir_categoria/<int:indice>", methods=['POST'])
def excluir_categoria(indice):
    excluir_categoria_por_indice(indice)
    return redirect(url_for('index'))


# --- TELA 2: OVOS ---
@app.route("/ovos", methods=['GET'])
def tela_ovos():
    mes_solicitado = request.args.get('EscolherMes')
    dados = obter_dados_tela_ovos(mes_solicitado)
    return render_template("ovos.html", dados=dados)

@app.route("/registrar_ovos", methods=['POST'])
def registrar_ovos():
    quantidade_informada = request.form.get('quantidade_ovos')
    if quantidade_informada:
        try:
            salvar_ovos(int(quantidade_informada))
        except ValueError:
            pass

    return redirect(url_for('tela_ovos'))

@app.route("/excluir_ovos/<int:indice>", methods=['POST'])
def excluir_ovos(indice):
    registros = ler_ovos()
    mes = request.form.get('mes')
    if 0 <= indice < len(registros):
        registros.pop(indice)
        salvar_json(ARQUIVO_OVOS, registros)
    return redirect(url_for('tela_ovos', EscolherMes=mes))


@app.route("/editar_ovos/<int:indice>", methods=['POST'])
def editar_ovos(indice):
    registros = ler_ovos()
    mes = request.form.get('mes')
    nova_qtd = request.form.get('quantidade')

    if 0 <= indice < len(registros) and nova_qtd:
        try:
            registros[indice]["quantidade"] = int(nova_qtd)
            salvar_json(ARQUIVO_OVOS, registros)
        except ValueError:
            pass

    return redirect(url_for('tela_ovos', EscolherMes=mes))

# --- TELA 3: FATURAMENTO ---
@app.route("/faturamento", methods=['GET'])
def tela_faturamento():
    mes_solicitado = request.args.get('EscolherMes')
    dados = obter_dados_tela_faturamento(mes_solicitado)
    return render_template("faturamento.html", dados=dados)

@app.route("/registrar_faturamento", methods=['POST'])
def registrar_faturamento():
    valor_form = request.form.get('valor_ganho')

    if valor_form:
        try:
            salvar_faturamento(converter_valor(valor_form))
        except ValueError:
            pass

    return redirect(url_for('tela_faturamento'))

@app.route("/excluir_faturamento/<int:indice>", methods=['POST'])
def excluir_faturamento(indice):
    registros = ler_faturamento()
    mes = request.form.get('mes')
    if 0 <= indice < len(registros):
        registros.pop(indice)
        salvar_json(ARQUIVO_FATURAMENTO, registros)
    return redirect(url_for('tela_faturamento', EscolherMes=mes))


@app.route("/editar_faturamento/<int:indice>", methods=['POST'])
def editar_faturamento(indice):
    registros = ler_faturamento()
    mes = request.form.get('mes')
    novo_valor = request.form.get('valor_ganho')

    if 0 <= indice < len(registros) and novo_valor:
        try:
            registros[indice]["valor_ganho"] = converter_valor(novo_valor)
            salvar_json(ARQUIVO_FATURAMENTO, registros)
        except ValueError:
            pass

    return redirect(url_for('tela_faturamento', EscolherMes=mes))

# --- TELA 4: LUCRO MENSAL ---
@app.route("/lucro", methods=['GET'])
def tela_lucro():
    mes_solicitado = request.args.get('EscolherMes')
    dados = obter_dados_tela_lucro(mes_solicitado)
    return render_template("lucro.html", dados=dados)


if __name__ == '__main__':
    app.run(debug=True)