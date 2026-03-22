from flask import Flask, request, jsonify, send_from_directory
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from main import transpile

app = Flask(__name__, static_folder=".")


@app.route("/")
def home():
    return send_from_directory(".", "index.html")


@app.route("/<path:path>")
def serve_static(path):
    return send_from_directory(".", path)


@app.route("/transpile", methods=["POST"])
def run_transpiler():

    data = request.get_json()
    c_code = data.get("code", "")

    try:
        python_code = transpile(c_code)
        return jsonify({"output": python_code})

    except Exception as e:
        return jsonify({"output": f"Error: {str(e)}"})


if __name__ == "__main__":
    app.run(debug=True)