# Importa os módulos necessários do Flask e a instância do banco e do Bcrypt
from flask import Blueprint, render_template, request, redirect, url_for
from database.models import db, Usuario
from flask_bcrypt import Bcrypt

bcrypt = Bcrypt()  # Instância do Bcrypt para hash de senha

# Criação do Blueprint para as rotas de usuários
usuarios_bp = Blueprint('usuarios_bp', __name__)

# -------------------------
# LISTAGEM DE USUÁRIOS
# -------------------------
@usuarios_bp.route('/usuarios')
def usuarios():
    usuarios_lista = Usuario.query.all()  # Busca todos os usuários no banco
    return render_template('usuarios.html', usuarios=usuarios_lista)


@usuarios_bp.route('/financeiro')
def financeiro():
    return render_template('financeiro/index.html')


# -------------------------
# CADASTRO DE USUÁRIO NORMAL
# -------------------------
@usuarios_bp.route('/usuarios/novo')
def novo_usuario():
    return render_template('usuarios_form.html', usuario=None, tipo="usuario")


@usuarios_bp.route('/usuarios/salvar', methods=['POST'])
def salvar_usuario():
    username = request.form['username']
    email = request.form['email']  # <-- agora exige email
    password = request.form['password']

    # Criptografa a senha
    hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')

    # Cria usuário normal
    usuario = Usuario(username=username, email=email, password=hashed_password, funcao="usuario")
    db.session.add(usuario)
    db.session.commit()
    return redirect(url_for('usuarios_bp.usuarios'))


# -------------------------
# CADASTRO DE USUÁRIO FINANCEIRO
# -------------------------
@usuarios_bp.route('/financeiro/novo')
def novo_financeiro():
    return render_template('usuarios_form.html', usuario=None, tipo="financeiro")


@usuarios_bp.route('/financeiro/salvar', methods=['POST'])
def salvar_financeiro():
    username = request.form['username']
    email = request.form['email']  # <-- agora exige email
    password = request.form['password']

    # Criptografa a senha
    hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')

    # Cria usuário financeiro
    usuario = Usuario(username=username, email=email, password=hashed_password, funcao="financeiro")
    db.session.add(usuario)
    db.session.commit()
    return redirect(url_for('usuarios_bp.usuarios'))


# -------------------------
# EDIÇÃO DE USUÁRIOS
# -------------------------
@usuarios_bp.route('/usuarios/editar/<int:id>')
def editar(id):
    usuario = Usuario.query.get_or_404(id)  # Busca o usuário ou retorna 404
    return render_template('usuarios_form.html', usuario=usuario, tipo=usuario.funcao)


@usuarios_bp.route('/usuarios/atualizar', methods=['POST'])
def atualizar():
    id = request.form['id']
    usuario = Usuario.query.get_or_404(id)  # Busca o usuário pelo ID
    usuario.username = request.form['username']
    usuario.email = request.form['email']  # <-- atualiza também o email

    # Atualiza a senha apenas se o campo foi preenchido
    if request.form['password']:
        usuario.password = bcrypt.generate_password_hash(request.form['password']).decode('utf-8')

    db.session.commit()  # Salva as alterações
    return redirect(url_for('usuarios_bp.usuarios'))


# -------------------------
# EXCLUSÃO DE USUÁRIOS
# -------------------------
@usuarios_bp.route('/usuarios/excluir/<int:id>')
def excluir(id):
    usuario = Usuario.query.get_or_404(id)  # Busca ou retorna erro 404
    db.session.delete(usuario)  # Marca para remoção
    db.session.commit()         # Remove do banco
    return redirect(url_for('usuarios_bp.usuarios'))
