# Importa as ferramentas do Flask e os modelos necessários
from flask import Blueprint, render_template, request, redirect, url_for, current_app
from werkzeug.utils import secure_filename
import os
from database.models import db, Produto, Fornecedor

# Cria um blueprint para o módulo de produtos
produtos_bp = Blueprint('produtos_bp', __name__)

# Rota principal: lista todos os produtos
@produtos_bp.route('/produtos')
def produtos():
    produtos_lista = Produto.query.all()  # Consulta todos os produtos do banco
    return render_template('produtos.html', produtos=produtos_lista)  # Renderiza o template com os produtos

# Rota para exibir o formulário de novo produto
@produtos_bp.route('/produtos/novo')
def novo_produto():
    fornecedores = Fornecedor.query.all()  # Busca todos os fornecedores para o select do formulário
    return render_template('produto_form.html', produto=None, fornecedores=fornecedores)

# Rota para salvar um novo produto
@produtos_bp.route('/produtos/salvar', methods=['POST'])
def salvar_produto():
    # Captura os dados do formulário
    nome = request.form['nome']
    sku = request.form['sku']
    preco = float(request.form['preco'])  # Converte o preço para float
    marca = request.form['marca']
    fornecedor_id = request.form['fornecedor_id']
    descricao = request.form['descricao']
    estoque = int(request.form['estoque'])  # Converte o estoque para inteiro

    # --- Upload da imagem ---
    imagem_file = request.files.get('imagem')
    imagem_filename = None
    if imagem_file and imagem_file.filename != '':
        filename = secure_filename(imagem_file.filename)
        upload_path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
        imagem_file.save(upload_path)
        imagem_filename = filename

    # Cria o objeto Produto com os dados recebidos
    produto = Produto(
        nome=nome,
        sku=sku,
        preco=preco,
        marca=marca,
        fornecedor_id=fornecedor_id,
        descricao=descricao,
        estoque=estoque,
        imagem=imagem_filename
    )

    db.session.add(produto)  # Adiciona o produto ao banco
    db.session.commit()      # Confirma a transação
    return redirect(url_for('produtos_bp.produtos'))  # Redireciona para a lista de produtos

# Rota para exibir o formulário de edição de um produto
@produtos_bp.route('/produtos/editar/<int:id>')
def editar_produto(id):
    produto = Produto.query.get_or_404(id)  # Busca o produto ou retorna 404 se não existir
    fornecedores = Fornecedor.query.all()   # Busca os fornecedores para o select
    return render_template('produto_form.html', produto=produto, fornecedores=fornecedores)

# Rota para atualizar os dados de um produto existente
@produtos_bp.route('/produtos/atualizar', methods=['POST'])
def atualizar_produto():
    id = request.form['id']
    produto = Produto.query.get_or_404(id)  # Busca o produto pelo ID

    # Atualiza os campos com os dados do formulário
    produto.nome = request.form['nome']
    produto.sku = request.form['sku']
    produto.preco = float(request.form['preco'])
    produto.marca = request.form['marca']
    produto.fornecedor_id = request.form['fornecedor_id']
    produto.descricao = request.form['descricao']
    produto.estoque = int(request.form['estoque'])

    # --- Upload da imagem (se o usuário enviar uma nova) ---
    imagem_file = request.files.get('imagem')
    if imagem_file and imagem_file.filename != '':
        filename = secure_filename(imagem_file.filename)
        upload_path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
        imagem_file.save(upload_path)
        produto.imagem = filename

    db.session.commit()  # Salva as alterações no banco
    return redirect(url_for('produtos_bp.produtos'))  # Redireciona para a lista de produtos

# Rota para excluir um produto
@produtos_bp.route('/produtos/excluir/<int:id>')
def excluir_produto(id):
    produto = Produto.query.get_or_404(id)  # Busca o produto ou retorna 404
    db.session.delete(produto)  # Marca para exclusão
    db.session.commit()         # Executa a exclusão no banco
    return redirect(url_for('produtos_bp.produtos'))  # Volta para a lista
