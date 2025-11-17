"""Entrypoint for the Flask inventory service."""

if __name__ == "__main__":
    from inventory import create_app

    app = create_app()
    app.run(host="0.0.0.0", port=5004)
