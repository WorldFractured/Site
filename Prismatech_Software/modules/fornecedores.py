# Importações necessárias do Flask e do modelo Fornecedor
from flask import Blueprint, render_template, request, redirect, url_for, flash
from database.models import db, Fornecedor

# Criação de um Blueprint para agrupar rotas específicas de fornecedores
fornecedores_bp = Blueprint('fornecedores_bp', __name__)

# Rota para exibir a lista de fornecedores
@fornecedores_bp.route('/fornecedores')
def fornecedores():
    fornecedores_lista = Fornecedor.query.all()  # Busca todos os fornecedores do banco
    return render_template('fornecedores.html', fornecedores=fornecedores_lista)  # Renderiza a lista

# Rota para exibir o formulário de cadastro de um novo fornecedor
@fornecedores_bp.route('/fornecedores/novo')
def novo():
    return render_template('fornecedores_form.html', fornecedor=None)  # Formulário vazio

# Rota para salvar um novo fornecedor no banco (método  11  )
@fornecedores_bp.route('/fornecedores/salvar', methods=['POST'])
def salvar():
    # Cria um novo objeto Fornecedor com os dados do formulário
    fornecedor = Fornecedor(
        nome=request.form['nome'],
        razao_social=request.form['razao_social'],  # Atenção: acento no atributo pode causar erro em alguns bancos
        email=request.form['email'],
        telefone=request.form['telefone'],
        celular=request.form.get('celular'),
        cnpj=request.form.get('cnpj'),
        ie=request.form.get('ie'),

        logradouro=request.form.get('logradouro'),
        numero=request.form.get('numero'),
        complemento=request.form.get('complemento'),
        cep=request.form.get('cep'),
        cidade=request.form.get('cidade'),
        uf=request.form.get('uf')
    )
    db.session.add(fornecedor)  # Adiciona o fornecedor à sessão do banco
    db.session.commit()  # Confirma e salva no banco de dados
    flash("Fornecedor cadastrado com sucesso!", "success")  # Mensagem de sucesso
    return redirect(url_for('fornecedores_bp.fornecedores'))  # Redireciona para a lista de fornecedores

# Rota para exibir o formulário de edição de um fornecedor existente
@fornecedores_bp.route('/fornecedores/editar/<int:id>')
def editar(id):
    fornecedor = Fornecedor.query.get_or_404(id)  # Busca o fornecedor pelo ID ou retorna 404
    return render_template('fornecedores_form.html', fornecedor=fornecedor)  # Renderiza formulário com dados preenchidos

# Rota para atualizar os dados de um fornecedor
@fornecedores_bp.route('/fornecedores/atualizar', methods=['POST'])
def atualizar():
    id = request.form['id']
    fornecedor = Fornecedor.query.get_or_404(id)  # Busca o fornecedor pelo ID

    # Atualiza os dados com os valores do formulário
    fornecedor.nome = request.form['nome']
    fornecedor.razão_social = request.form['razao_social']
    fornecedor.email = request.form['email']
    fornecedor.telefone = request.form['telefone']
    fornecedor.celular = request.form.get('celular')
    fornecedor.cnpj = request.form.get('cnpj')
    fornecedor.ie = request.form.get('ie')

    fornecedor.logradouro = request.form.get('logradouro')
    fornecedor.numero = request.form.get('numero')
    fornecedor.complemento = request.form.get('complemento')
    fornecedor.cep = request.form.get('cep')
    fornecedor.cidade = request.form.get('cidade')
    fornecedor.uf = request.form.get('uf')

    db.session.commit()  # Salva as alterações no banco
    flash("Fornecedor atualizado com sucesso!", "success")  # Mensagem de sucesso
    return redirect(url_for('fornecedores_bp.fornecedores'))  # Redireciona para a lista de fornecedores

# Rota para excluir um fornecedor
@fornecedores_bp.route('/fornecedores/excluir/<int:id>')
def excluir(id):
    fornecedor = Fornecedor.query.get_or_404(id)  # Busca o fornecedor ou retorna 404

    # (Opcional) Aqui poderia ser feita uma verificação, como: se fornecedor possui produtos vinculados

    db.session.delete(fornecedor)  # Remove o fornecedor do banco
    db.session.commit()  # Confirma a exclusão
    flash("Fornecedor excluído com sucesso!", "success")  # Mensagem de sucesso
    return redirect(url_for('fornecedores_bp.fornecedores'))  # Redireciona para a lista    