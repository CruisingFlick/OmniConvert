#!/usr/bin/env python3
"""
OmniConvert web UI - drag a file in, get Markdown out, copy it to clipboard.

Run with:
    python app.py
Then open:
    http://localhost:5000
"""

from flask import Flask, request, render_template, jsonify
from pathlib import Path
import tempfile

from convert import convert_file

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 500 * 1024 * 1024  # 500MB max upload


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/convert", methods=["POST"])
def convert_endpoint():
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    f = request.files["file"]
    if f.filename == "":
        return jsonify({"error": "No file selected"}), 400

    describe = request.form.get("describe_images") == "true"
    whisper_model = request.form.get("whisper_model", "base")

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir) / f.filename
        f.save(tmp_path)
        try:
            markdown = convert_file(tmp_path, describe_images=describe, whisper_model=whisper_model)
        except Exception as e:
            return jsonify({"error": str(e)}), 500

    return jsonify({"markdown": markdown, "filename": f.filename})


if __name__ == "__main__":
    app.run(debug=True, port=5000)
