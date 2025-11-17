"""
Main entry point for the Flask Inventory Management System.
Run with: python app.py
"""

if __name__ == "__main__":
    from inventory import create_app
    app = create_app()
    app.run(host="0.0.0.0", port=5001, debug=False)
