import os
from flask import Flask, render_template, send_from_directory

app = Flask(__name__)
PUBLIC_DIR = os.path.join(app.root_path, "public")


@app.route("/")
def index():
    """Render the main UI for the Student Management System."""
    return render_template("index.html")


@app.route("/public/<path:filename>")
def public_files(filename):
    """Serve logos, icons, and illustrations from the public directory."""
    return send_from_directory(PUBLIC_DIR, filename)


if __name__ == "__main__":
    # Running presentation layer on port 5001 so it does not conflict with API
    app.run(port=5001, debug=True)
