from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from database.models import db, Usuario, Cliente, Fornecedor, Produto, Pedido, Caixa
from flask_bcrypt import Bcrypt
import os
from sqlalchemy import func


# Blueprints
from modules.produtos import produtos_bp
from modules.clientes import clientes_bp
from modules.usuarios import usuarios_bp
from modules.fornecedores import fornecedores_bp
from modules.pedidos import pedidos_bp
from modules.categorias import categorias_bp
from modules.caixa import caixa_bp
from modules.perfil import perfil_bp

# Email e Token
from flask_mail import Mail, Message
from itsdangerous import URLSafeTimedSerializer

# -------------------- Configuração do Flask --------------------
app = Flask(__name__)
app.secret_key = "V1-eh4hepHL!lxa?0vUd"

# MySQL
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:Senai%40118@localhost/prismatech_db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Upload de imagens
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
app.config['UPLOAD_FOLDER'] = os.path.join(BASE_DIR, 'static', 'uploads')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Extensões
bcrypt = Bcrypt(app)
db.init_app(app)

# Email
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'erp.prisma.tech@gmail.com'
app.config['MAIL_PASSWORD'] = 'wdgb yuai naxf sink'
mail = Mail(app)

# Registro de blueprints
app.register_blueprint(clientes_bp)
app.register_blueprint(usuarios_bp)
app.register_blueprint(fornecedores_bp)
app.register_blueprint(produtos_bp)
app.register_blueprint(pedidos_bp)
app.register_blueprint(categorias_bp)
app.register_blueprint(caixa_bp)
app.register_blueprint(perfil_bp)

# -------------------- Context Processor (usuario logado em todas as páginas) --------------------
@app.context_processor
def inject_usuario_logado():
    usuario = None
    if 'usuario_id' in session:
        usuario = Usuario.query.get(session['usuario_id'])
    return dict(usuario_logado=usuario)

# -------------------- Funções de Token --------------------
def generate_token(email):
    serializer = URLSafeTimedSerializer(app.secret_key)
    return serializer.dumps(email, salt='senha-reset-salt')

def confirm_token(token, expiration=3600):
    serializer = URLSafeTimedSerializer(app.secret_key)
    try:
        email = serializer.loads(token, salt='senha-reset-salt', max_age=expiration)
    except:
        return False
    return email

# -------------------- Rotas --------------------

# Dashboard
@app.route('/')
def index():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    

    total_vendas = db.session.query(func.sum(Pedido.valor_total)).scalar() or 0
    total_pedidos = Pedido.query.count()
    total_estoque = Produto.query.count()
    total_clientes = Cliente.query.count()

    usuario = None
    if 'usuario_id' in session:
        usuario = Usuario.query.get(session['usuario_id'])

    return render_template(
        'index.html',
        vendas=total_vendas,
        pedidos=total_pedidos,
        estoque=total_estoque,
        clientes=total_clientes,
        usuario=usuario
    )



# Login normal
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        user = Usuario.query.filter_by(email=email).first()

        if user and bcrypt.check_password_hash(user.password, password):
            session['logged_in'] = True
            session['username'] = user.username
            session['email'] = user.email
            session['funcao'] = user.funcao
            session['usuario_id'] = user.id
            return redirect(url_for('index'))
        else:
            flash("E-mail ou senha inválidos", "danger")
            return redirect(url_for('login'))

    return render_template('login.html')

# Login financeiro separado
@app.route('/login-financeiro', methods=['GET', 'POST'])
def login_financeiro():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        user = Usuario.query.filter_by(email=email).first()

        if user and bcrypt.check_password_hash(user.password, password):
            if user.funcao == 'financeiro':
                session['logged_in'] = True
                session['username'] = user.username
                session['email'] = user.email
                session['funcao'] = user.funcao
                session['usuario_id'] = user.id
                return redirect(url_for('financeiro'))
            else:
                flash("Acesso negado: apenas usuários financeiros podem logar aqui.", "danger")
                return redirect(url_for('login_financeiro'))
        else:
            flash("E-mail ou senha inválidos", "danger")
            return redirect(url_for('login_financeiro'))

    return render_template('financeiro/login_financeiro.html')

# Financeiro protegido
@app.route('/financeiro')
def financeiro():
    if not session.get('logged_in') or session.get('funcao') != 'financeiro':
        flash("Você precisa estar logado como financeiro para acessar este módulo.", "danger")
        return redirect(url_for('login_financeiro'))

    return render_template('financeiro/login_financeiro.html')

# Logout
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# Esqueci a senha
@app.route('/esqueci-a-senha', methods=['GET', 'POST'])
def esqueci_senha():
    if request.method == 'POST':
        email = request.form['email']
        user = Usuario.query.filter_by(email=email).first()
        if user:
            token = generate_token(user.email)
            reset_url = url_for('reset_senha', token=token, _external=True)
            msg = Message(
                "Redefinição de senha",
                sender=app.config['MAIL_USERNAME'],
                recipients=[email]
            )
            msg.body = f"Olá {user.username},\n\nClique aqui para redefinir sua senha:\n{reset_url}\n\nO link expira em 1 hora."
            mail.send(msg)
            flash('Um e-mail com instruções foi enviado!', 'success')
            return redirect(url_for('login'))
        else:
            flash('E-mail não encontrado.', 'danger')
    return render_template('esqueci-a-senha.html')

# Reset de senha
@app.route('/reset-senha/<token>', methods=['GET', 'POST'])
def reset_senha(token):
    email = confirm_token(token)
    if not email:
        flash('O link é inválido ou expirou.', 'danger')
        return redirect(url_for('esqueci_senha'))

    user = Usuario.query.filter_by(email=email).first()
    if not user:
        flash('Usuário não encontrado.', 'danger')
        return redirect(url_for('esqueci_senha'))

    if request.method == 'POST':
        nova_senha = request.form['senha']
        if not nova_senha:
            flash('Preencha a nova senha.', 'warning')
            return render_template('reset_senha.html', token=token)

        user.password = bcrypt.generate_password_hash(nova_senha).decode('utf-8')
        db.session.commit()
        flash('Senha redefinida com sucesso!', 'success')
        return redirect(url_for('login'))

    return render_template('reset_senha.html', token=token)

# API de gráfico clientes x pedidos
@app.route('/api/clientes-pedidos')
def clientes_pedidos():
    resultados = (
        db.session.query(Cliente.nome, func.count(Pedido.id))
        .join(Pedido, Pedido.cliente_id == Cliente.id)
        .group_by(Cliente.id)
        .all()
    )
    nomes = [r[0] for r in resultados]
    quantidades = [r[1] for r in resultados]
    return jsonify({'labels': nomes, 'data': quantidades})

# -------------------- Criação inicial de usuários --------------------
with app.app_context():
    db.create_all()
    
    if not Usuario.query.filter_by(username='admin').first():
        hashed_password = bcrypt.generate_password_hash('123').decode('utf-8')
        admin = Usuario(
            username='admin', 
            email='admin@exemplo.com', 
            password=hashed_password, 
            funcao='usuario',
            telefone = '(11) 55 99999-9999'
        )
        
        db.session.add(admin)

    if not Usuario.query.filter_by(username='financeiro').first():
        hashed_password = bcrypt.generate_password_hash('123').decode('utf-8')
        financeiro = Usuario(
            username='financeiro', 
            email='financeiro@exemplo.com', 
            password=hashed_password, 
            funcao="financeiro",
            telefone = '(11) 55 99999-9999'
        )

        db.session.add(financeiro)
    
    db.session.commit()

if __name__ == '__main__':
    app.run(debug=True, port=5083)
