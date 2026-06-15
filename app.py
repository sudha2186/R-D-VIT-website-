from flask import Flask, render_template, jsonify, request
import pandas as pd
import json
import requests
from pathlib import Path
from collections import Counter

app = Flask(__name__)

BASE = Path(__file__).parent
faculty_df = pd.read_excel(BASE / "faculty_metrics.xlsx")
dept_df = pd.read_excel(BASE / "department_metrics.xlsx")
SCHOLAR_DATA_FILE = BASE / "scholar_data.json"

CLOUDINARY_BASE = "https://res.cloudinary.com/dwuhswk2w/image/upload/v1751302313/"
DEFAULT_IMAGE = "https://upload.wikimedia.org/wikipedia/commons/9/99/Sample_User_Icon.png"

def load_scholar_data():
    if SCHOLAR_DATA_FILE.exists():
        with open(SCHOLAR_DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def get_profile_image_url(scholar_id):
    url = f"{CLOUDINARY_BASE}{scholar_id}.jpg"
    try:
        r = requests.head(url, timeout=4)
        return url if r.status_code == 200 else DEFAULT_IMAGE
    except:
        return DEFAULT_IMAGE

# ---------- PAGE ROUTES ----------

@app.route("/")
def home():
    return render_template("home.html")

@app.route("/faculty-dashboard")
def faculty_dashboard():
    return render_template("faculty_dashboard.html")

@app.route("/faculty-profiles")
def faculty_profiles():
    return render_template("faculty_profiles.html")

@app.route("/department")
def department():
    departments = faculty_df["Department"].unique().tolist()
    return render_template("department.html", departments=departments)

@app.route("/impact-metrics")
def impact_metrics():
    return render_template("impact_metrics.html")

# ---------- API ROUTES ----------

@app.route("/api/faculty/search")
def api_faculty_search():
    query = request.args.get("q", "").strip().lower()
    df = faculty_df[faculty_df["Name"].str.lower().str.contains(query, na=False)] if query else faculty_df
    return jsonify(df.to_dict(orient="records"))

@app.route("/api/faculty/all")
def api_faculty_all():
    return jsonify(faculty_df.to_dict(orient="records"))

@app.route("/api/faculty/profile")
def api_faculty_profile():
    scholar_id = request.args.get("id", "").strip()
    row = faculty_df[faculty_df["Scholar ID"] == scholar_id]
    if row.empty:
        return jsonify({"error": "Not found"}), 404

    scholar_data = load_scholar_data()
    data = row.iloc[0].to_dict()
    data["image_url"] = get_profile_image_url(scholar_id)
    data["scholar_url"] = f"https://scholar.google.com/citations?user={scholar_id}"

    # Merge in rich scholar data if available
    if scholar_id in scholar_data:
        sd = scholar_data[scholar_id]
        if not sd.get("error") and not sd.get("no_id"):
            data["cited_by"]     = sd.get("cited_by", "N/A")
            data["cited_by_5y"]  = sd.get("cited_by_5y", "N/A")
            data["hindex"]       = sd.get("hindex", "N/A")
            data["hindex5y"]     = sd.get("hindex5y", "N/A")
            data["i10index"]     = sd.get("i10index", "N/A")
            data["i10index5y"]   = sd.get("i10index5y", "N/A")
            data["affiliation"]  = sd.get("affiliation", "VIT")
            data["interests"]    = sd.get("interests", [])
            data["publications"] = sd.get("publications", [])
            data["data_source"]  = "scholar"
        else:
            data["data_source"] = "excel"
    else:
        data["data_source"] = "excel_only"

    return jsonify(data)

@app.route("/api/department/faculty")
def api_department_faculty():
    dept = request.args.get("dept", "").strip()
    df = faculty_df[faculty_df["Department"] == dept] if dept else faculty_df
    scholar_data = load_scholar_data()

    results = []
    for _, row in df.iterrows():
        entry = row.to_dict()
        sid = str(entry.get("Scholar ID", ""))
        if sid in scholar_data:
            sd = scholar_data[sid]
            if not sd.get("error") and not sd.get("no_id"):
                entry["cited_by"]  = sd.get("cited_by", "N/A")
                entry["hindex"]    = sd.get("hindex", "N/A")
                entry["i10index"]  = sd.get("i10index", "N/A")
                entry["pub_count"] = len(sd.get("publications", []))
                entry["data_source"] = "scholar"
            else:
                entry["data_source"] = "excel"
        else:
            entry["data_source"] = "excel_only"
        results.append(entry)

    return jsonify(results)

@app.route("/api/department/metrics")
def api_department_metrics():
    return jsonify(dept_df.to_dict(orient="records"))

@app.route("/api/status")
def api_status():
    """Shows how many faculty have been fetched so far."""
    scholar_data = load_scholar_data()
    total = len(faculty_df)
    fetched = sum(1 for v in scholar_data.values() if not v.get("error") and not v.get("no_id"))
    errors  = sum(1 for v in scholar_data.values() if v.get("error"))
    no_id   = sum(1 for v in scholar_data.values() if v.get("no_id"))
    return jsonify({
        "total_faculty": total,
        "fetched": fetched,
        "errors": errors,
        "no_id": no_id,
        "remaining": total - len(scholar_data),
        "ready": fetched > 0
    })

if __name__ == "__main__":
    app.run(debug=True)
