from flask import Flask, request, jsonify
import json
import os

app = Flask(__name__)

ALLOWED_SYMBOLS = ["ES1", "NQ1", "GC1", "ZB1", "ZN1", "CL1"]
DATA_DIR = "data"
os.makedirs(DATA_DIR, exist_ok=True)

@app.route("/api/tr/<symbol>.txt", methods=["GET"])
def get_data(symbol):
    symbol = symbol.upper().replace("!", "")
    filepath = os.path.join(DATA_DIR, f"{symbol}.txt")
    if os.path.exists(filepath):
        with open(filepath, "r") as f:
            return f.read(), 200, {"Content-Type": "text/plain"}
    return json.dumps({"High": "", "Low": ""}), 200

@app.route("/webhook/<symbol>", methods=["POST"])
def webhook(symbol):
    symbol = symbol.upper().replace("!", "")
    if symbol not in ALLOWED_SYMBOLS:
        return jsonify({"error": "Unknown symbol"}), 400
    data = request.get_json(force=True)
    if not data or "High" not in data or "Low" not in data:
        return jsonify({"error": "Invalid data"}), 400
    filepath = os.path.join(DATA_DIR, f"{symbol}.txt")
    with open(filepath, "w") as f:
        json.dump({"High": data["High"], "Low": data["Low"]}, f)
    return jsonify({"status": "ok", "symbol": symbol}), 200

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
