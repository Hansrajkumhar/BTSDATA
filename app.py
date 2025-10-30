from flask import Flask, render_template, jsonify
from sheet import compute, google_cred, load_data

app = Flask(__name__)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/healthz", methods=["GET", "HEAD"])
def health_check():
    return "✅ Server Live", 200

@app.get("/api/data")
def get_data():
    try:
        gc = google_cred()                 # Create Google Sheets client (uses env creds)
        df, scddf, dffrs = load_data(gc)   # Load data
        result = compute(df, scddf, dffrs) # Compute
        return jsonify(result.to_dict(orient="records"))
    except Exception as e:
        # Optional: log e to stderr or a logger
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
