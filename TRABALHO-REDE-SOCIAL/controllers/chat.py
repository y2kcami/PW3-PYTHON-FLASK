from flask import session, request
from flask_socketio import emit

from models.database import db, Mensagem

def init_app(socketio):

    @socketio.on("connect")
    def ao_conectar(auth=None):
        if "user_id" not in session:
            return False

    @socketio.on("join")
    def entrar_no_chat():
        if "user_id" not in session:
            return

        nome = session.get("usuario_nome", "Usuário")
        emit("showmsg", {
            "usuario": "Sistema",
            "mensagem": f"{nome} entrou no chat.",
            "tipo": "sistema"
        }, broadcast=True)

    @socketio.on("msg")
    def receber_mensagem(data):
        if "user_id" not in session:
            return

        if not isinstance(data, dict):
            return

        conteudo = str(data.get("mensagem", "")).strip()
        if not conteudo:
            return

        conteudo = conteudo[:1000]

        try:
            nova_mensagem = Mensagem(
                conteudo=conteudo,
                usuario_id=session["user_id"]
            )
            db.session.add(nova_mensagem)
            db.session.commit()

            emit("showmsg", {
                "id": nova_mensagem.id,
                "usuario": session.get("usuario_nome", "Usuário"),
                "mensagem": nova_mensagem.conteudo,
                "data": nova_mensagem.data_envio.strftime("%d/%m/%Y %H:%M:%S"),
                "tipo": "usuario"
            }, broadcast=True)

        except Exception:
            db.session.rollback()
            emit("chat_error", {"mensagem": "Não foi possível salvar sua mensagem."}, to=request.sid)
