from datetime import datetime
from zoneinfo import ZoneInfo

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

FUSO_BRASILIA = ZoneInfo("America/Sao_Paulo")

def horario_brasilia():
    return datetime.now(FUSO_BRASILIA).replace(tzinfo=None)

class Usuario(db.Model):
    __tablename__ = "usuario"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    senha = db.Column(db.String(255), nullable=False)
    foto_perfil = db.Column(db.String(255), nullable=True)

    posts = db.relationship(
        "Post", backref="autor", lazy=True, cascade="all, delete-orphan"
    )
    mensagens = db.relationship("Mensagem", backref="autor", lazy=True)

class Post(db.Model):
    __tablename__ = "post"

    id = db.Column(db.Integer, primary_key=True)
    imagem = db.Column(db.String(255), nullable=False)
    legenda = db.Column(db.String(255), nullable=True)
    data_criacao = db.Column(db.DateTime, default=horario_brasilia, nullable=False)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuario.id"), nullable=False)

class Mensagem(db.Model):
    __tablename__ = "mensagem"

    id = db.Column(db.Integer, primary_key=True)
    conteudo = db.Column(db.Text, nullable=False)
    data_envio = db.Column(db.DateTime, default=horario_brasilia, nullable=False, index=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuario.id"), nullable=False)
