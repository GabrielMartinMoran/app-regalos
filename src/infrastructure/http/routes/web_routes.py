from pathlib import Path

from flask import Flask, Response, send_from_directory
from flask_compress import Compress


def register_web_routes(app: Flask, compress: Compress, client_folder: Path) -> None:
    @app.get("/")
    @compress.compressed()
    def root() -> Response:
        return send_from_directory(client_folder, "index.html", max_age=-1)

    @app.get("/<path:path>")
    @compress.compressed()
    def static_file(path: str) -> Response:
        return send_from_directory(client_folder, path, max_age=-1)
