from flask import Flask, jsonify
from sheet import google_cred, compute
import os

app = Flask(__name__)

@app.route("/")
def home():
    return "✅ BTS Data API is live. Try /healthz or /api/data", 200


@app.route("/healthz")
def healthz():
    return "✅ Server Live", 200


@app.route("/api/data")
def get_data():
    try:
        
        gc = google_cred()
        result = compute(gc)
        return jsonify(result.to_dict(orient="records"))
    except Exception as e:
        app.logger.error(f"Exception in /run: {str(e)}")
        return jsonify({"error": str(e)}), 500



if __name__ == "__main__":
    # Port 5000 for local testing; Render will use $PORT
    port = int(os.getenv("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
    
