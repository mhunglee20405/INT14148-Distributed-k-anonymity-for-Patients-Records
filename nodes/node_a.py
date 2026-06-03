from flask import Flask, jsonify, request
import pandas as pd
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(PROJECT_ROOT))

from anonymizer import apply_generalization, QUASI_IDENTIFIERS

app = Flask(__name__)
DATA_PATH = PROJECT_ROOT / "data" / "site_a.csv"

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"node": "Node A", "status": "OK"})

@app.route("/summary-statistics", methods=["POST"])
def get_summary_statistics():
    df = pd.read_csv(DATA_PATH)
    params = request.json or {}
    candidate_df = apply_generalization(
        df, 
        age_level=params.get("age_level", 0),
        zip_level=params.get("zip_level", 0),
        gender_level=params.get("gender_level", 0)
    )
    group_counts = candidate_df.groupby(QUASI_IDENTIFIERS).size().reset_index(name="count")
    return jsonify({
        "node": "Node A",
        "group_counts": group_counts.to_dict(orient="records")
    })

@app.route("/anonymized-records", methods=["POST"])
def get_anonymized_records():
    df = pd.read_csv(DATA_PATH)
    params = request.json or {}
    anonymized_df = apply_generalization(
        df, 
        age_level=params.get("age_level", 0),
        zip_level=params.get("zip_level", 0),
        gender_level=params.get("gender_level", 0)
    )
    anonymized_df["Disease"] = df["Disease"]
    return jsonify({
        "node": "Node A",
        "records": anonymized_df.to_dict(orient="records")
    })

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5001, debug=False)