from flask import Blueprint, render_template, session, redirect, url_for, flash, request, current_app
from werkzeug.utils import secure_filename
from database.models import Usuario, db
import os
import uuid  # para gerar nomes únicos

perfil_bp = Blueprint('perfil_bp', __name__, url_prefix='/perfil')

# Tipos de arquivos permitidos
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'svg'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@perfil_bp.route('/')
def perfil():
    if 'usuario_id' not in session:
        flash('Você precisa estar logado para acessar o perfil.', 'danger')
        return redirect(url_for('login'))

    usuario = Usuario.query.get(session['usuario_id'])
    return render_template('perfil.html', usuario=usuario)


@perfil_bp.route('/editar', methods=['GET', 'POST'])
def editar_perfil():
    if 'usuario_id' not in session:
        flash('Você precisa estar logado para editar o perfil.', 'danger')
        return redirect(url_for('login'))

    usuario = Usuario.query.get(session['usuario_id'])

    if request.method == 'POST':
        usuario.username = request.form['nome']
        usuario.email = request.form['email']
        usuario.telefone = request.form['telefone']

        # Verifica se veio um arquivo no form
        if 'avatar' in request.files:
            file = request.files['avatar']

            if file and allowed_file(file.filename):
                # Gera nome de arquivo único
                ext = file.filename.rsplit('.', 1)[1].lower()
                filename = f"{uuid.uuid4().hex}.{ext}"

                # Caminho completo
                upload_path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)

                # Apaga a imagem antiga se existir
                if usuario.avatar:
                    old_path = os.path.join(current_app.config['UPLOAD_FOLDER'], usuario.avatar)
                    if os.path.exists(old_path):
                        os.remove(old_path)

                # Salva o novo arquivo
                file.save(upload_path)
                usuario.avatar = filename  # Atualiza o campo no banco

        db.session.commit()
        flash('Perfil atualizado com sucesso!', 'success')
        return redirect(url_for('perfil_bp.perfil'))

    return render_template('perfil_form.html', usuario=usuario)
