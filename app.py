from flask import Flask

from controllers.meteo_controller import meteo_bp

app = Flask(__name__)
app.register_blueprint(meteo_bp)

if __name__ == '__main__':
    app.run(debug=True)
