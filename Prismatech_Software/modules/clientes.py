# Importações necessárias do Flask e do modelo Cliente
from flask import Blueprint, render_template, request, redirect, url_for, flash
from database.models import db, Cliente

# Criação de um Blueprint para agrupar rotas relacionadas aos clientes
clientes_bp = Blueprint('clientes_bp', __name__)

# Rota para exibir a lista de clientes
@clientes_bp.route('/clientes')
def clientes():
    clientes_lista = Cliente.query.all()  # Busca todos os clientes no banco de dados
    return render_template('clientes.html', clientes=clientes_lista)  # Renderiza o template com os dados

# Rota para exibir o formulário de novo cliente
@clientes_bp.route('/clientes/novo')
def novo():
    return render_template('cliente_form.html', cliente=None)  # Renderiza o formulário vazio

# Rota para salvar um novo cliente no banco de dados (método POST)
@clientes_bp.route('/clientes/salvar', methods=['POST'])
def salvar():
    # Cria um novo objeto Cliente com os dados enviados pelo formulário
    cliente = Cliente(
        nome=request.form['nome'],
        email=request.form['email'],
        telefone=request.form['telefone'],
        celular=request.form.get('celular'),
        cpf=request.form.get('cpf'),
        data_nascimento=request.form.get('data_nascimento'),
        logradouro=request.form.get('logradouro'),
        numero=request.form.get('numero'),
        complemento=request.form.get('complemento'),
        cep=request.form.get('cep'),
        cidade=request.form.get('cidade'),
        uf=request.form.get('uf')
    )
    db.session.add(cliente)  # Adiciona o cliente à sessão
    db.session.commit()  # Salva no banco de dados
    flash("Cliente cadastrado com sucesso!", "success")  # Mensagem de sucesso
    return redirect(url_for('clientes_bp.clientes'))  # Redireciona para a lista de clientes

# Rota para exibir o formulário de edição de um cliente
@clientes_bp.route('/clientes/editar/<int:id>')
def editar(id):
    cliente = Cliente.query.get_or_404(id)  # Busca o cliente pelo ID ou retorna 404
    return render_template('cliente_form.html', cliente=cliente)  # Renderiza o formulário preenchido

# Rota para atualizar os dados de um cliente existente
@clientes_bp.route('/clientes/atualizar', methods=['POST'])
def atualizar():
    id = request.form['id']
    cliente = Cliente.query.get_or_404(id)  # Busca o cliente

    # Atualiza os dados com os valores do formulário
    cliente.nome = request.form['nome']
    cliente.email = request.form['email']
    cliente.telefone = request.form['telefone']
    cliente.celular = request.form.get('celular')
    cliente.cpf = request.form.get('cpf')
    cliente.data_nascimento = request.form.get('data_nascimento')
    cliente.logradouro = request.form.get('logradouro')
    cliente.numero = request.form.get('numero')
    cliente.complemento = request.form.get('complemento')
    cliente.cep = request.form.get('cep')
    cliente.cidade = request.form.get('cidade')
    cliente.uf = request.form.get('uf')

    db.session.commit()  # Salva as alterações no banco
    flash("Cliente atualizado com sucesso!", "success")  # Mensagem de sucesso
    return redirect(url_for('clientes_bp.clientes'))  # Redireciona para a lista de clientes

# Rota para excluir um cliente
@clientes_bp.route('/clientes/excluir/<int:id>')
def excluir(id):
    cliente = Cliente.query.get_or_404(id)  # Busca o cliente

    # Verifica se o cliente possui pedidos vinculados (relacionamento)
    if cliente.pedidos:
        flash("Não é possível excluir este cliente porque ele possui pedidos vinculados.", "danger")
        return redirect(url_for('clientes_bp.clientes'))

    db.session.delete(cliente)  # Remove o cliente
    db.session.commit()  # Salva as alterações
    flash("Cliente excluído com sucesso!", "success")  # Mensagem de sucesso
    return redirect(url_for('clientes_bp.clientes'))  # Redireciona para a lista
