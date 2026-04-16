from flask import Flask, render_template, request, jsonify
import random
import string

app = Flask(__name__)

rooms = {}

def generate_room():
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=5))

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/create_room", methods=["POST"])
def create_room():
    room = generate_room()
    rooms[room] = {
        "players": 1,
        "secrets": {"p1": None, "p2": None},
        "lives": {"p1": 10, "p2": 10},
        "turn": "p1",
        "ready": False
    }
    return jsonify({"room": room, "player": "p1"})

@app.route("/join_room", methods=["POST"])
def join_room():
    code = request.json["room"]
    if code in rooms and rooms[code]["players"] < 2:
        rooms[code]["players"] += 1
        rooms[code]["ready"] = True
        return jsonify({"status": "joined", "player": "p2"})
    return jsonify({"status": "failed"})

@app.route("/set_number", methods=["POST"])
def set_number():
    code = request.json["room"]
    player = request.json["player"]
    num = int(request.json["number"])

    if num < 1 or num > 100:
        return jsonify({"status": "invalid"})

    rooms[code]["secrets"][player] = num
    return jsonify({"status": "ok"})

@app.route("/guess", methods=["POST"])
def guess():
    code = request.json["room"]
    player = request.json["player"]
    guess = int(request.json["guess"])

    room = rooms[code]
    opponent = "p1" if player == "p2" else "p2"
    secret = room["secrets"][opponent]

    if guess < 1 or guess > 100:
        return jsonify({"result": "invalid", "lives": room["lives"][player]})

    room["lives"][player] -= 1

    if guess < secret:
        result = "higher"
    elif guess > secret:
        result = "lower"
    else:
        result = "correct"
        room["secrets"][opponent] = None

    if result == "correct":
        return jsonify({"result": "correct", "number": secret, "lives": room["lives"][player]})

    if room["lives"][player] <= 0:
        return jsonify({"result": "lost", "number": secret, "lives": 0})

    return jsonify({"result": result, "lives": room["lives"][player]})

@app.route("/status", methods=["POST"])
def status():
    code = request.json["room"]
    return jsonify({"ready": rooms[code]["ready"]})

if __name__ == "__main__":
    app.run()
