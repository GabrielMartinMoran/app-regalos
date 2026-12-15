from src.config.settings import load_settings
from src.entrypoints.application_factory import create_app

if __name__ == "__main__":
    settings = load_settings()
    application = create_app(settings)
    application.run(
        debug=settings.debug_mode,
        port=settings.port,
        use_reloader=settings.use_reloader,
    )
