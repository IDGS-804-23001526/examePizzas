from flask import Flask, render_template
from flask_migrate import Migrate
from flask_wtf.csrf import CSRFProtect

from config import DevelopmentConfig
from models import db
from ventas.routes import ventas
from pedidos.routes import pedidos

app = Flask(__name__)
app.config.from_object(DevelopmentConfig)

csrf = CSRFProtect()

db.init_app(app)

migrate = Migrate(app, db)

app.register_blueprint(ventas)
app.register_blueprint(pedidos)

if __name__ == '__main__':
    csrf.init_app(app)

    with app.app_context():
        db.create_all()

    app.run(debug=True)