from flask import Blueprint, render_template, request, redirect, url_for, session, flash, jsonify
from database.models import db, Pedido
from datetime import datetime, date, timedelta
from sqlalchemy import func, asc, extract, cast, Date
import json

# ======================================================
# CONFIGURAÇÃO INICIAL DO BLUEPRINT
# ======================================================

# Cria um "blueprint" para organizar todas as rotas relacionadas ao caixa
# Think of Blueprint as a way to organize your app into smaller, reusable components
caixa_bp = Blueprint('caixa_bp', __name__, url_prefix='/caixa')
# url_prefix='/caixa' significa que todas as rotas aqui começam com /caixa
# Ex: /caixa/, /caixa/dashboard-data, etc.

# ======================================================
# TELA PRINCIPAL DO CAIXA - Página com relatórios e gráficos
# ======================================================

@caixa_bp.route('/')
def caixa():
    """
    Tela principal do caixa - mostra relatórios, gráficos e vendas do dia
    Esta é a página que o usuário vê quando acessa /caixa/
    """
    
    # Verifica se o usuário está logado
    # Se não estiver, redireciona para a página de login
    if 'usuario_id' not in session:
        flash("Você precisa estar logado para acessar o caixa.", "danger")
        return redirect(url_for("login"))

    # OBTÉM A DATA ATUAL PARA FILTRAR OS PEDIDOS
    hoje = date.today()
    
    # BUSCA TODOS OS PEDIDOS DO DIA ATUAL
    # Filtra apenas pedidos de hoje e ordena por data (mais antigo primeiro)
    movimentacoes = Pedido.query.filter(
        cast(Pedido.data_pedido, Date) == hoje  # Converte data/hora para apenas data para comparar
    ).order_by(Pedido.data_pedido.asc()).all()  # Ordena do mais antigo para o mais recente

    # ======================================================
    # CÁLCULO DOS TOTAIS DO DIA
    # ======================================================
    
    # Conta quantas vendas foram feitas hoje
    total_vendas = len(movimentacoes)
    
    # Soma o valor total de todas as vendas
    # Converte Decimal para float para evitar erros de cálculo
    total_valor = sum(float(p.valor_total) if p.valor_total else 0 for p in movimentacoes)
    
    # Calcula o valor médio por venda (divide o total pela quantidade)
    valor_medio = total_valor / total_vendas if total_vendas > 0 else 0

    # ======================================================
    # DEFINIÇÃO DOS PERÍODOS ESTRATÉGICOS DO DIA
    # ======================================================
    
    # Agrupamos as vendas em períodos estratégicos em vez de horas específicas
    # Isso ajuda a entender melhor os padrões de vendas ao longo do dia
    periodos_definidos = {
        "⏰ Abertura (08:00-11:59)": (8, 11),      # Período da manhã - horário comercial inicial
        "🍽️ Almoço (12:00-14:59)": (12, 14),      # Horário de almoço - normalmente um pico
        "📈 Tarde (15:00-18:59)": (15, 18),       # Tarde comercial - retorno do almoço
        "🌙 Noite (19:00-23:59)": (19, 23)        # Horário noturno - jantar e pós-trabalho
    }

    # Lista para armazenar os resultados de cada período
    vendas_por_periodo = []
    
    # PARA CADA PERÍODO DEFINIDO, BUSCA AS VENDAS CORRESPONDENTES
    for periodo_nome, (hora_inicio, hora_fim) in periodos_definidos.items():
        
        # Consulta o banco para contar vendas e somar valores neste período
        resultado = db.session.query(
            func.count(Pedido.id).label('total_vendas'),      # Conta quantas vendas
            func.sum(Pedido.valor_total).label('total_receita'),  # Soma o valor total
            func.avg(Pedido.valor_total).label('ticket_medio')    # Calcula a média por venda
        ).filter(
            cast(Pedido.data_pedido, Date) == hoje,                    # Apenas vendas de hoje
            func.hour(Pedido.data_pedido).between(hora_inicio, hora_fim)  # Apenas neste horário
        ).first()  # Pega o primeiro (e único) resultado
        
        # Adiciona os resultados formatados à lista
        vendas_por_periodo.append({
            'periodo': periodo_nome,
            'total_vendas': resultado.total_vendas or 0,  # Se não houver resultado, usa 0
            'total_receita': float(resultado.total_receita or 0),
            'ticket_medio': float(resultado.ticket_medio or 0)
        })

    # ======================================================
    # BUSCA DADOS DE ONTEM PARA COMPARAÇÃO
    # ======================================================
    
    # Dicionário para armazenar os dados de ontem por período
    ontem_periodos = {}
    
    # Para cada período, busca quanto foi vendido no mesmo período ontem
    for periodo_nome, (hora_inicio, hora_fim) in periodos_definidos.items():
        resultado_ontem = db.session.query(
            func.sum(Pedido.valor_total).label('receita_ontem')  # Soma do valor de ontem
        ).filter(
            cast(Pedido.data_pedido, Date) == (hoje - timedelta(days=1)),  # Data de ontem
            func.hour(Pedido.data_pedido).between(hora_inicio, hora_fim)   # Mesmo horário
        ).first()
        
        # Armazena o resultado formatado
        ontem_periodos[periodo_nome] = {
            'receita_ontem': float(resultado_ontem.receita_ontem or 0) if resultado_ontem else 0
        }

    # ======================================================
    # CÁLCULO DO TOTAL DO CAIXA
    # ======================================================
    
    valor_abertura = 0  # Poderia vir de um registro de abertura de caixa
    total_caixa = valor_abertura + total_valor  # Dinheiro total no caixa

    # ======================================================
    # DEFINE O PERÍODO DO RELATÓRIO (primeira à última venda)
    # ======================================================
    
    if movimentacoes:
        # Se há vendas, pega a hora da primeira e última venda
        periodo_inicio = movimentacoes[0].data_pedido.strftime('%d/%m/%Y %H:%M')
        periodo_fim = movimentacoes[-1].data_pedido.strftime('%d/%m/%Y %H:%M')
    else:
        # Se não há vendas, mostra traços
        periodo_inicio = "—"
        periodo_fim = "—"

    # ======================================================
    # RENDERIZA A PÁGINA HTML COM TODOS OS DADOS
    # ======================================================
    
    return render_template(
        'caixa.html',
        caixa=True,                    # Indica que esta é a página do caixa
        periodo_inicio=periodo_inicio, # Período do relatório
        periodo_fim=periodo_fim,       # Até a última venda
        total_vendas=total_vendas,     # Total de vendas hoje
        total_valor=total_valor,       # Valor total vendido
        valor_medio=valor_medio,       # Valor médio por venda
        valor_abertura=valor_abertura, # Valor inicial do caixa
        total_caixa=total_caixa,       # Total atual no caixa
        movimentacoes=movimentacoes,   # Lista de todas as vendas
        vendas_por_periodo=vendas_por_periodo,  # Vendas agrupadas por período
        ontem_periodos=ontem_periodos, # Dados de ontem para comparação
        hoje=hoje.strftime('%d/%m/%Y') # Data de hoje formatada
    )

# ======================================================
# API PARA DADOS DO GRÁFICO - Retorna JSON para o JavaScript
# ======================================================

@caixa_bp.route('/dashboard-data')
def dashboard_data():
    """
    Fornece dados em formato JSON para o gráfico na página
    Esta rota é chamada pelo JavaScript via AJAX/Fetch
    """
    
    # Filtra apenas pedidos do dia atual
    hoje = date.today()
    
    # Busca todos os pedidos de hoje para o gráfico de linha
    pedidos = Pedido.query.filter(
        cast(Pedido.data_pedido, Date) == hoje
    ).order_by(asc(Pedido.data_pedido)).all()

    # Prepara os dados para o gráfico de linha
    # Labels: horas/minutos de cada venda
    labels = [p.data_pedido.strftime('%H:%M') for p in pedidos]
    # Values: valor de cada venda (convertido para float)
    values = [float(p.valor_total) if p.valor_total else 0 for p in pedidos]

    # Busca dados agrupados por hora para gráficos futuros
    vendas_hora = db.session.query(
        func.hour(Pedido.data_pedido).label('hora'),      # Extrai a hora da venda
        func.count(Pedido.id).label('vendas'),            # Conta vendas por hora
        func.sum(Pedido.valor_total).label('receita')     # Soma valor por hora
    ).filter(
        cast(Pedido.data_pedido, Date) == hoje
    ).group_by(
        func.hour(Pedido.data_pedido)  # Agrupa resultados por hora
    ).order_by(
        func.hour(Pedido.data_pedido)  # Ordena por hora
    ).all()

    # Formata os dados agrupados por hora
    horas = [f"{v.hora:02d}:00" for v in vendas_hora]  # Formata como "08:00", "09:00"
    vendas_por_hora = [v.vendas for v in vendas_hora]
    receita_por_hora = [float(v.receita) if v.receita else 0 for v in vendas_hora]

    # Retorna todos os dados em formato JSON
    return jsonify({
        "linha": {
            "labels": labels,   # Horários para eixo X
            "values": values    # Valores para eixo Y
        },
        "barras": {
            "horas": horas,             # Horas formatadas
            "vendas": vendas_por_hora,  # Quantidade de vendas por hora
            "receita": receita_por_hora # Valor total por hora
        }
    })

# ======================================================
# API PARA DADOS DETALHADOS POR HORA
# ======================================================

@caixa_bp.route('/dados-hora')
def dados_hora():
    """
    Retorna dados detalhados agrupados por hora em formato JSON
    Pode ser usado para atualizar tabelas via AJAX
    """
    
    hoje = date.today()
    
    # Consulta para agrupar vendas por hora com mais detalhes
    vendas_por_hora = db.session.query(
        func.hour(Pedido.data_pedido).label('hora'),          # Hora da venda
        func.count(Pedido.id).label('vendas'),                # Total de vendas
        func.sum(Pedido.valor_total).label('receita'),        # Receita total
        func.avg(Pedido.valor_total).label('ticket_medio')    # Ticket médio
    ).filter(
        cast(Pedido.data_pedido, Date) == hoje
    ).group_by(
        func.hour(Pedido.data_pedido)
    ).order_by(
        func.hour(Pedido.data_pedido)
    ).all()

    # Converte os resultados para formato JSON
    dados = []
    for v in vendas_por_hora:
        dados.append({
            'hora': f"{v.hora:02d}:00",          # Formata hora como "08:00"
            'vendas': v.vendas,                  # Número de vendas
            'receita': float(v.receita or 0),    # Receita total
            'ticket_medio': float(v.ticket_medio or 0)  # Valor médio por venda
        })

    return jsonify(dados)