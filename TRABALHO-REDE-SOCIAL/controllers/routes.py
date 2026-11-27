
import os
import uuid
from functools import wraps

from flask import (
    current_app, render_template, request, redirect,
    url_for, session, flash
)
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

from models.database import db, Usuario, Post, Mensagem


EXTENSOES_PERMITIDAS = {"png", "jpg", "jpeg", "gif"}


def arquivo_permitido(nome):
    return "." in nome and nome.rsplit(".", 1)[1].lower() in EXTENSOES_PERMITIDAS


def salvar_foto_perfil(arquivo):
    if not arquivo or arquivo.filename == "":
        return None

    if not arquivo_permitido(arquivo.filename):
        return None

    nome_seguro = secure_filename(arquivo.filename)
    extensao = nome_seguro.rsplit(".", 1)[1].lower()
    nome_unico = f"perfil_{uuid.uuid4().hex}.{extensao}"

    pasta = current_app.config["UPLOAD_FOLDER"]
    os.makedirs(pasta, exist_ok=True)

    caminho = os.path.join(pasta, nome_unico)
    arquivo.save(caminho)

    return nome_unico


def login_obrigatorio(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Faça login para acessar essa página.", "warning")
            return redirect(url_for("login"))
        return func(*args, **kwargs)
    return wrapper


def init_app(app):

    @app.before_request
    def proteger_rotas():
        rotas_protegidas = {
            "/feed", "/upload", "/chat", "/perfil/foto"
        }

        if request.path in rotas_protegidas and "user_id" not in session:
            flash("Entre na sua conta para continuar.", "warning")
            return redirect(url_for("login"))

    @app.route("/")
    def index():
        if "user_id" in session:
            return redirect(url_for("feed"))
        return redirect(url_for("login"))

    @app.route("/cadastro", methods=["GET", "POST"])
    def cadastro():
        if request.method == "POST":
            nome = request.form.get("nome", "").strip()
            email = request.form.get("email", "").strip().lower()
            senha = request.form.get("senha", "")
            foto = request.files.get("foto_perfil")

            if not nome or not email or not senha:
                flash("Preencha todos os campos.", "danger")
                return render_template("cadastro.html")

            if len(senha) < 6:
                flash("A senha precisa ter pelo menos 6 caracteres.", "warning")
                return render_template("cadastro.html")

            if Usuario.query.filter_by(email=email).first():
                flash("Este e-mail já está cadastrado.", "danger")
                return render_template("cadastro.html")

            nome_foto = None

            if foto and foto.filename:
                nome_foto = salvar_foto_perfil(foto)

                if nome_foto is None:
                    flash("Formato de foto inválido. Envie PNG, JPG, JPEG ou GIF.", "danger")
                    return render_template("cadastro.html")

            novo_usuario = Usuario(
                nome=nome,
                email=email,
                senha=generate_password_hash(senha, method="scrypt"),
                foto_perfil=nome_foto
            )

            db.session.add(novo_usuario)
            db.session.commit()

            flash("Cadastro realizado! Agora faça seu login.", "success")
            return redirect(url_for("login"))

        return render_template("cadastro.html")

    @app.route("/perfil/foto", methods=["POST"])
    @login_obrigatorio
    def atualizar_foto_perfil():
        usuario = db.session.get(Usuario, session["user_id"])

        arquivo = request.files.get("foto_perfil")

        if not arquivo or arquivo.filename == "":
            flash("Selecione uma foto.", "warning")
            return redirect(url_for("feed"))

        if not arquivo_permitido(arquivo.filename):
            flash("Envie uma imagem PNG, JPG, JPEG ou GIF.", "danger")
            return redirect(url_for("feed"))

        nova_foto = salvar_foto_perfil(arquivo)

        if nova_foto is None:
            flash("Não foi possível salvar a imagem.", "danger")
            return redirect(url_for("feed"))

        if usuario.foto_perfil:
            caminho_antigo = os.path.join(
                current_app.config["UPLOAD_FOLDER"],
                usuario.foto_perfil
            )

            if os.path.isfile(caminho_antigo):
                os.remove(caminho_antigo)

        usuario.foto_perfil = nova_foto
        db.session.commit()

        flash("Foto de perfil atualizada!", "success")
        return redirect(url_for("feed"))

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            email = request.form.get("email", "").strip().lower()
            senha = request.form.get("senha", "")
            usuario = Usuario.query.filter_by(email=email).first()

            if usuario and check_password_hash(usuario.senha, senha):
                session.clear()
                session.permanent = True
                session["user_id"] = usuario.id
                session["usuario_nome"] = usuario.nome
                session["usuario_email"] = usuario.email

                flash(f"Bem-vindo(a), {usuario.nome}!", "success")
                return redirect(url_for("feed"))

            flash("E-mail ou senha incorretos.", "danger")

        return render_template("login.html")

    @app.route("/logout")
    def logout():
        session.clear()
        flash("Você saiu da sua conta.", "info")
        return redirect(url_for("login"))

    
    @app.route("/feed")
    @login_obrigatorio
    def feed():
        publicacoes = Post.query.order_by(Post.data_criacao.desc()).all()

        usuario = db.session.get(Usuario, session["user_id"])

        return render_template(
            "feed.html",
            posts=publicacoes,
            usuario=usuario
        )


    @app.route("/upload", methods=["POST"])
    @login_obrigatorio
    def upload():
        arquivo = request.files.get("file")
        legenda = request.form.get("legenda", "").strip()

        if not arquivo or arquivo.filename == "":
            flash("Selecione uma imagem antes de publicar.", "warning")
            return redirect(url_for("feed"))

        if not arquivo_permitido(arquivo.filename):
            flash("Formato inválido. Envie PNG, JPG, JPEG ou GIF.", "danger")
            return redirect(url_for("feed"))

        nome_seguro = secure_filename(arquivo.filename)
        extensao = nome_seguro.rsplit(".", 1)[1].lower()
        nome_unico = f"{uuid.uuid4().hex}.{extensao}"

        os.makedirs(current_app.config["UPLOAD_FOLDER"], exist_ok=True)

        caminho = os.path.join(
            current_app.config["UPLOAD_FOLDER"],
            nome_unico
        )

        arquivo.save(caminho)

        postagem = Post(
            imagem=nome_unico,
            legenda=legenda[:255],
            usuario_id=session["user_id"]
        )

        db.session.add(postagem)
        db.session.commit()

        flash("Sua foto foi publicada!", "success")
        return redirect(url_for("feed"))

    @app.route("/excluir-post/<int:post_id>", methods=["POST"])
    @login_obrigatorio
    def excluir_post(post_id):
        postagem = db.session.get(Post, post_id)

        if postagem is None:
            flash("Publicação não encontrada.", "warning")
            return redirect(url_for("feed"))

        if postagem.usuario_id != session["user_id"]:
            flash("Você só pode excluir suas próprias publicações.", "danger")
            return redirect(url_for("feed"))

        caminho = os.path.join(
            current_app.config["UPLOAD_FOLDER"],
            postagem.imagem
        )

        if os.path.isfile(caminho):
            os.remove(caminho)

        db.session.delete(postagem)
        db.session.commit()

        flash("Publicação excluída.", "success")
        return redirect(url_for("feed"))

    @app.route("/chat")
    @login_obrigatorio
    def chat():
        ultimas = (
            Mensagem.query
            .order_by(Mensagem.data_envio.desc(), Mensagem.id.desc())
            .limit(100)
            .all()
        )

        historico = list(reversed(ultimas))

        return render_template("chat.html", mensagens=historico)
