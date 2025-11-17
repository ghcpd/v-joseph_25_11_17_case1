import os
from flask import Flask


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=False)
    app.config.from_mapping(
        DATA_PATH=os.path.join(app.root_path, '..', 'data'),
        DATA_FILE='items.jsonl',
    )

    # Ensure data dir exists
    os.makedirs(app.config['DATA_PATH'], exist_ok=True)

    from .routes import bp as api_bp
    app.register_blueprint(api_bp)

    @app.route('/')
    def index():
        from flask import redirect
        return redirect('/api/v1/')

    return app
