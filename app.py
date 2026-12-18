
from flask import Flask, render_template, jsonify

app = Flask(__name__)

# Track whether detection is running
detection_active = False


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/start", methods=["POST"])
def start_detection():
    global detection_active

    detection_active = True

    return jsonify({
        "status": "success",
        "message": "Detection started"
    })


@app.route("/stop", methods=["POST"])
def stop_detection():
    global detection_active

    detection_active = False

    return jsonify({
        "status": "success",
        "message": "Detection stopped"
    })


if __name__ == "__main__":
    app.run(debug=True)
