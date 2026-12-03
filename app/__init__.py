# __init__.py is a special Python file that allows a directory to become
# a Python package so it can be accessed using the 'import' statement.

from flask import Flask, render_template, send_from_directory, url_for
from flask_marshmallow import Marshmallow
from flask_wtf.csrf import CSRFProtect


# Instantiate Flask extensions
ma = Marshmallow()
csrf = CSRFProtect()


# https://flask.palletsprojects.com/en/0.12.x/patterns/appfactories/
def create_app(extra_config_settings={}):
    """Create a Flask application."""

    application = Flask(__name__)

    # Load App Config settings
    # Load common settings from 'app/settings.py' file
    application.config.from_object("app.settings")
    # Load local settings from 'app/local_settings.py'
    application.config.from_object("app.local_settings")
    # Load extra config settings from 'extra_config_settings' param
    application.config.update(extra_config_settings)

    # Setup Flask-Extensions -- do this _after_ app config has been loaded
    # We are doing this because our web application could have different
    # config files depending the server environment and context.

    # Setup Marshmallow
    ma.init_app(application)

    # Setup CSRF
    csrf.init_app(application)

    @application.route("/")
    def index():
        return render_template("index.html")

    @application.route("/about")
    def about():
        return render_template("about.html")

    @application.route("/features")
    def features():
        return render_template("features.html")

    @application.route("/index")
    def api_index():
        return {"status": 200}

    @application.route("/<path:filename>")
    def locations_json(filename):
        return send_from_directory("static", filename)

    @application.route("/photo_capture", methods=["POST"])
    @csrf.exempt
    def process_capture():
        # Older clients can discover the walkthrough without sending a CSRF token.
        return {
            "message": "Photo capture is retired.",
            "walkthrough": url_for("features"),
        }, 410

    return application
