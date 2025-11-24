# Importa módulos do Flask e modelos do banco de dados
from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from database.models import db, Pedido, ItemPedido, Cliente, Produto

# Cria o blueprint para as rotas de pedidos
pedidos_bp = Blueprint('pedidos_bp', __name__)

# Rota para criar um novo pedido
@pedidos_bp.route('/pedidos/novo', methods=['GET', 'POST'])
def novo_pedido():
    if request.method == 'POST':
        cliente_id = request.form['cliente_id']  # ID do cliente selecionado
        produtos_ids = request.form.getlist('produto_id[]')  # Lista de produtos escolhidos
        quantidades = request.form.getlist('quantidade[]')  # Quantidade correspondente a cada produto

        # pega a data escolhida ou usa atual
        data_pedido_str = request.form.get('data_pedido')
        if data_pedido_str:
            data_pedido = datetime.strptime(data_pedido_str, "%Y-%m-%dT%H:%M")
        else:
            data_pedido = datetime.now()

        # Cria um novo pedido
        pedido = Pedido(cliente_id=cliente_id, data_pedido=data_pedido)
        db.session.add(pedido)
        db.session.flush()  # Obtém o ID do pedido antes do commit (necessário para referenciar nos itens)

        valor_total = 0  # Inicializa o valor total do pedido

        # Laço para adicionar cada item ao pedido
        for pid, qtd in zip(produtos_ids, quantidades):
            qtd_int = int(qtd)
            produto = Produto.query.get_or_404(pid)

            # Verifica se tem estoque suficiente
            if produto.estoque < qtd_int:
                flash(f"Estoque insuficiente para o produto {produto.nome}!", "danger")
                db.session.rollback()
                return redirect(url_for('pedidos_bp.novo_pedido'))
            
            # Reduz estoque
            produto.estoque -= qtd_int

            subtotal = qtd_int * produto.preco  # Calcula subtotal
            valor_total += subtotal

            item = ItemPedido(
                pedido_id=pedido.id,
                produto_id=pid,
                quantidade=qtd_int,
                preco_unitario=produto.preco
            )
            db.session.add(item)

        # Atualiza o total do pedido
        pedido.valor_total = valor_total  

        db.session.commit()  # Salva pedido e itens no banco
        flash("Pedido salvo com sucesso!", "success")
        return redirect(url_for('pedidos_bp.pedidos'))  # Redireciona para a lista de pedidos

    # Se GET, renderiza o formulário de pedido
    clientes = Cliente.query.all()
    produtos = Produto.query.all()
    data_pedido = datetime.now()
    return render_template(
        'pedido_form.html',
        clientes=clientes,
        produtos=produtos,
        pedido=None,
        data_pedido=data_pedido
    )

# Rota para editar um pedido existente
@pedidos_bp.route('/pedidos/editar/<int:id>', methods=['GET', 'POST'])
def editar_pedido(id):
    pedido = Pedido.query.get_or_404(id)  # Busca o pedido

    if request.method == 'POST':
        pedido.cliente_id = request.form['cliente_id']

        # pega a nova data escolhida
        data_pedido_str = request.form.get('data_pedido')
        if data_pedido_str:
            pedido.data_pedido = datetime.strptime(data_pedido_str, "%Y-%m-%dT%H:%M")
            
        produtos_ids = request.form.getlist('produto_id[]')
        quantidades = request.form.getlist('quantidade[]')

        # Primeiro devolve o estoque dos itens antigos
        for item in pedido.itens:
            item.produto.estoque += item.quantidade

        # Remove os itens antigos antes de adicionar os novos
        ItemPedido.query.filter_by(pedido_id=id).delete()

        valor_total = 0

        # Adiciona os novos itens
        for pid, qtd in zip(produtos_ids, quantidades):
            qtd_int = int(qtd)
            produto = Produto.query.get_or_404(pid)

            # Verifica estoque
            if produto.estoque < qtd_int:
                flash(f"Estoque insuficiente para o produto {produto.nome}!", "danger")
                db.session.rollback()
                return redirect(url_for('pedidos_bp.editar_pedido', id=id))
            
            produto.estoque -= qtd_int

            subtotal = qtd_int * produto.preco
            valor_total += subtotal

            item = ItemPedido(
                pedido_id=id,
                produto_id=pid,
                quantidade=qtd_int,
                preco_unitario=produto.preco
            )
            db.session.add(item)

        pedido.valor_total = valor_total

        db.session.commit()
        flash("Pedido atualizado com sucesso!", "success")
        return redirect(url_for('pedidos_bp.pedidos'))

    # Se GET, renderiza o formulário com os dados do pedido e seus itens
    clientes = Cliente.query.all()
    produtos = Produto.query.all()
    itens_selecionados = {item.produto_id: item.quantidade for item in pedido.itens}
    return render_template(
        'pedido_form.html',
        clientes=clientes,
        produtos=produtos,
        pedido=pedido,
        itens_selecionados=itens_selecionados,
        data_pedido=pedido.data_pedido
    )

# Rota para excluir um pedido
@pedidos_bp.route('/pedidos/excluir/<int:id>')
def excluir_pedido(id):
    pedido = Pedido.query.get_or_404(id)

    # Devolve estoque dos itens antes de excluir
    for item in pedido.itens:
        item.produto.estoque += item.quantidade

    # Remove todos os itens vinculados ao pedido primeiro
    ItemPedido.query.filter_by(pedido_id=id).delete()

    # Remove o próprio pedido
    db.session.delete(pedido)
    db.session.commit()

    flash("Pedido excluído com sucesso!", "success")
    return redirect(url_for('pedidos_bp.pedidos'))

# Rota para exibir a lista de pedidos
@pedidos_bp.route('/pedidos')
def pedidos():
    pedidos_lista = Pedido.query.all()
    return render_template('pedidos.html', pedidos=pedidos_lista)

# Rota auxiliar para buscar produtos via AJAX (autocomplete)
@pedidos_bp.route('/pedidos/buscar')
def buscar_produtos():
    nome = request.args.get("nome", "")
    codigo = request.args.get("codigo", "").strip()

    query = Produto.query

    if nome:
        query = query.filter(Produto.nome.ilike(f"%{nome}%"))  # Busca parcial por nome (case-insensitive)
    elif codigo.isdigit():
        query = query.filter(Produto.id == int(codigo))  # Busca exata por ID

    produtos = query.limit(10).all()  # Limita resultados a 10

    # Retorna os dados em formato JSON para o frontend (autocomplete)
    resultado = [
        {
            "id": p.id,
            "nome": p.nome,
            "preco": float(p.preco),
            "imagem": p.imagem
        }
        for p in produtos
    ]

    return jsonify(resultado)