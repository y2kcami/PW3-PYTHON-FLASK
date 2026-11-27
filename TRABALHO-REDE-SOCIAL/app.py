
import os
from flask import Flask, redirect, url_for, flash
from flask_socketio import SocketIO
from models.database import db
from controllers import routes, chat

app = Flask(__name__, template_folder="views")

app.config["SECRET_KEY"] = "minha-chave-secreta"
app.config["SQLALCHEMY_DATABASE_URI"] = "mysql+pymysql://root:@localhost:3306/mini_rede_social?charset=utf8mb4"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["UPLOAD_FOLDER"] = "static/uploads"
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024

socketio = SocketIO(app, cors_allowed_origins="*", async_mode="threading")

db.init_app(app)
routes.init_app(app)
chat.init_app(socketio)

@app.errorhandler(413)
def arquivo_muito_grande(error):
    flash("A imagem ultrapassa o limite de 16 MB.", "danger")
    return redirect(url_for("feed"))

if __name__ == "__main__":
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    with app.app_context():
        db.create_all()

    socketio.run(app, host="0.0.0.0", port=5000, debug=True)
