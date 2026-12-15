from src.config.settings import load_settings
from src.entrypoints.application_factory import create_app

app = create_app(load_settings())
