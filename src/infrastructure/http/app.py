from pathlib import Path

from flask import Flask
from flask_compress import Compress
from flask_cors import CORS

from src.infrastructure.http.api_dependencies import ApiDependencies
from src.infrastructure.http.error_handlers import register_error_handlers
from src.infrastructure.http.routes.auth_routes import create_auth_blueprint
from src.infrastructure.http.routes.gift_routes import create_gift_blueprint
from src.infrastructure.http.routes.user_routes import create_user_blueprint
from src.infrastructure.http.routes.web_routes import register_web_routes


def create_http_app(dependencies: ApiDependencies, client_folder: Path) -> Flask:
    app = Flask(__name__)
    CORS(app)
    app.config["CORS_HEADERS"] = "Content-Type"
    compress = Compress(app)

    app.register_blueprint(
        create_auth_blueprint(
            dependencies.authenticate_user,
            dependencies.token_service,
        )
    )
    app.register_blueprint(
        create_user_blueprint(
            dependencies.list_users,
            dependencies.get_user,
            dependencies.token_service,
        )
    )
    app.register_blueprint(create_gift_blueprint(dependencies))
    register_web_routes(app, compress, client_folder)
    register_error_handlers(app)
    return app
