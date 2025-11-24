from flask import Blueprint, render_template, request, redirect, url_for, flash
from database.models import db, Categoria, Produto

categorias_bp = Blueprint('categorias_bp', __name__)

@categorias_bp.route('/categorias')
def categorias():
    categorias = Categoria.query.all()
    return render_template('categorias.html', categorias=categorias)

@categorias_bp.route('/categorias/nova', methods=['GET', 'POST'])
def nova_categorias():
    produtos = Produto.query.all()
    if request.method == 'POST':
        nome = request.form['nome']
        produtos_ids = request.form.getlist('produtos')
        categoria = Categoria(nome=nome)
        categoria.produtos = Produto.query.filter(Produto.id.in_(produtos_ids)).all()
        db.session.add(categoria)
        db.session.commit()
        flash('Categoria criada com sucesso!', 'success')
        return redirect(url_for('categorias_bp.categorias'))
    return render_template('categorias_form.html', produtos=produtos, titulo='Nova Categoria')

@categorias_bp.route('/categorias/editar/<int:id>', methods=['GET', 'POST'])
def editar_categorias(id):
    categoria = Categoria.query.get_or_404(id)
    produtos = Produto.query.all()
    if request.method == 'POST':
        categoria.nome = request.form['nome']
        produtos_ids = request.form.getlist('produtos')
        categoria.produtos = Produto.query.filter(Produto.id.in_(produtos_ids)).all()
        db.session.commit()
        flash('Categoria atualizada!', 'success')
        return redirect(url_for('categorias_bp.categorias'))
    produtos_selecionados = [str(p.id) for p in categoria.produtos]
    return render_template('categorias_form.html', categoria=categoria, produtos=produtos, 
                           produtos_selecionados=produtos_selecionados, titulo='Editar Categoria')

@categorias_bp.route('/categorias/excluir/<int:id>', # methods=['POST'])
                    )
def excluir_categorias(id):
    categoria = Categoria.query.get_or_404(id)
    db.session.delete(categoria)
    db.session.commit()
    flash('Categoria excluída com sucesso!', 'success')
    return redirect(url_for('categorias_bp.categorias'))