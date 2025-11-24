# Importa as extensões do Flask: SQLAlchemy para ORM e Bcrypt para criptografia de senhas
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from sqlalchemy.orm import relationship
from datetime import datetime

db = SQLAlchemy()  # Instância do banco de dados
bcrypt = Bcrypt()  # Instância para criptografar senhas

# Modelo de usuário para login/autenticação
class Usuario(db.Model):
    __tablename__ = 'usuarios'
    
    id = db.Column(db.Integer, primary_key=True)  # ID primário
    username = db.Column(db.String(50), unique=True, nullable=False)  # Nome de usuário único
    email = db.Column(db.String(120), unique=True, nullable=False)  # O email dos usuários
    password = db.Column(db.String(100), nullable=False)  # Senha (geralmente criptografada)
    funcao = db.Column(db.String(20), nullable=False)  # Função padrão
    avatar = db.Column(db.String(255))  # Caminho da imagem do usuário
    data_cadastro = db.Column(db.DateTime, default=datetime.utcnow)
    telefone = db.Column(db.String(20))

categoria_produto = db.Table('categoria_produto',
    db.Column('categoria_id', db.Integer, db.ForeignKey('categoria.id')),
    db.Column('produto_id', db.Integer, db.ForeignKey('produtos.id'))
)  

class Categoria(db.Model):
    __tablename__ = 'categoria'

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(50), nullable=False)
    produtos = db.relationship('Produto', secondary=categoria_produto, backref='categorias')

# Modelo de fornecedor
class Fornecedor(db.Model):
    __tablename__ = 'fornecedores'

    id = db.Column(db.Integer, primary_key=True)  # ID primário

    # Dados pessoais do fornecedor
    nome = db.Column(db.String(100), nullable=False)
    razao_social = db.Column(db.String(100), nullable=False)            # Nome com acento pode dar erro em alguns bancos
    email = db.Column(db.String(100), unique=True, nullable=False)
    telefone = db.Column(db.String(20))
    celular = db.Column(db.String(20))
    cnpj = db.Column(db.String(20), unique=True)
    ie = db.Column(db.String(16), unique=True)  # Inscrição Estadual

    # Endereço
    logradouro = db.Column(db.String(100))
    numero = db.Column(db.String(10))
    cep = db.Column(db.String(10))
    cidade = db.Column(db.String(50))
    uf = db.Column(db.String(4))  # Unidade Federativa (Ex: SP, RJ, SCS)
    complemento = db.Column(db.String(100))

# Modelo de cliente
class Cliente(db.Model):
    __tablename__ = 'clientes'

    id = db.Column(db.Integer, primary_key=True)  # ID primário

    # Dados pessoais do cliente
    nome = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    telefone = db.Column(db.String(20))
    celular = db.Column(db.String(20))
    cpf = db.Column(db.String(20), unique=True)  # CPF único
    data_nascimento = db.Column(db.String(10))  # Pode ser melhor armazenado como Date

    # Endereço
    logradouro = db.Column(db.String(100))
    numero = db.Column(db.String(10))
    cep = db.Column(db.String(10))
    cidade = db.Column(db.String(50))
    uf = db.Column(db.String(10))  # Estado
    complemento = db.Column(db.String(100))

# Modelo de produto
class Produto(db.Model):
    __tablename__ = 'produtos'

    id = db.Column(db.Integer, primary_key=True)  # ID primário
    nome = db.Column(db.String(100), nullable=False)
    sku = db.Column(db.String(50), nullable=False, unique=True)  # Código único de estoque
    preco = db.Column(db.Float, nullable=False)  # Preço unitário
    marca = db.Column(db.String(50), nullable=False)
    fornecedor_id = db.Column(db.Integer, db.ForeignKey('fornecedores.id'), nullable=False)  # FK para fornecedor
    descricao = db.Column(db.Text)  # Texto longo opcional
    estoque = db.Column(db.Integer, nullable=False)  # Quantidade disponível em estoque
    imagem  = db.Column(db.String(255))  # Caminho para a imagem do produto

# Modelo de pedido
class Pedido(db.Model):
    __tablename__ = 'pedidos'

    id = db.Column(db.Integer, primary_key=True)
    cliente_id = db.Column(db.Integer, db.ForeignKey('clientes.id'), nullable=False)  # FK para cliente
    data_pedido = db.Column(db.DateTime, default=datetime.utcnow)
    data_pedido = db.Column(db.DateTime, default=db.func.current_timestamp())  # Data atual por padrão
    status = db.Column(db.String(20), default='Pendente')  # Ex: Pendente, Pago, Cancelado
    valor_total = db.Column(db.Numeric(10, 2), default=0.00)  # Total do pedido

    # Relacionamentos
    cliente = db.relationship('Cliente', backref=db.backref('pedidos', lazy=True))  # Acesso: cliente.pedidos
    itens = db.relationship('ItemPedido', backref='pedido', lazy=True)  # Acesso: pedido.itens

# Modelo de item do pedido
class ItemPedido(db.Model):
    __tablename__ = 'itens_pedido'

    id = db.Column(db.Integer, primary_key=True)
    pedido_id = db.Column(db.Integer, db.ForeignKey('pedidos.id'), nullable=False)  # FK para o pedido
    produto_id = db.Column(db.Integer, db.ForeignKey('produtos.id'), nullable=False)  # FK para produto
    quantidade = db.Column(db.Integer, nullable=False)
    preco_unitario = db.Column(db.Float, nullable=False)  # Preço na hora do pedido

    # Relacionamento com produto
    produto = db.relationship('Produto', backref=db.backref('itens_pedido', lazy=True))  # produto.itens_pedido

class Caixa(db.Model):
    __tablename__ = 'caixa'
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    usuario = db.relationship('Usuario', backref='caixas')
    aberto_em = db.Column(db.DateTime, nullable=False, default=db.func.now())
    fechado_em = db.Column(db.DateTime, nullable=True)
    valor_inicial = db.Column(db.Float, nullable=False)
    valor_final = db.Column(db.Float, nullable=True)
    status = db.Column(db.String(20), nullable=False, default='aberto')  # 'aberto' ou 'fechado'
