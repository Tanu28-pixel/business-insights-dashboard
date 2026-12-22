import json
import pandas as pd
from flask import Flask, jsonify, request, render_template, send_file
from cleaning import clean_data
from kpis import DATA_DIR, load_database, get_kpis
from insights import build_insights
from churn import churn_risk

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

REQUIRED = {"Invoice", "StockCode", "Description", "Quantity",
            "InvoiceDate", "Price", "Customer ID", "Country"}

def build_response(db_path):
    data = {name: json.loads(t.to_json(orient="records"))
            for name, t in get_kpis(db_path).items()}
    data["insights"] = build_insights(data)
    data["churn"] = churn_risk(db_path)
    if data["churn"]:
        data["insights"]["recommendations"].append(
            f"Contact the {data['churn']['high_risk']} high churn-risk customers first.")
    return data

@app.errorhandler(413)
def too_large(error):
    return jsonify(error="File is too large (limit is 10 MB)"), 413

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/kpis")
def demo_kpis():
    return send_file(DATA_DIR.parent / "demo.json")

@app.route("/api/upload", methods=["POST"])
def upload():
    file = request.files.get("file")
    if not file or not file.filename.lower().endswith(".csv"):
        return jsonify(error="Please upload a CSV file"), 400
    try:
        df = pd.read_csv(file, encoding_errors="replace", low_memory=False)
        missing = REQUIRED - set(df.columns)
        if missing:
            return jsonify(error=f"Missing columns: {sorted(missing)}"), 400
        cleaned, report = clean_data(df)
        if cleaned.empty:
            return jsonify(error="No valid rows after cleaning"), 400
        DATA_DIR.mkdir(exist_ok=True)
        upload_db = DATA_DIR / "upload.db"
        load_database(cleaned, upload_db)
        return jsonify(quality_report=report, kpis=build_response(upload_db))
    except Exception:
        app.logger.exception("Upload failed")
        return jsonify(error="Could not process this file"), 400

if __name__ == "__main__":
    app.run(debug=True)