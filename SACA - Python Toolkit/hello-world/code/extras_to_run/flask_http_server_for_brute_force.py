from flask import Flask, request, jsonify, render_template

app = Flask(__name__)

CORRECT_USERNAME = "admin"
CORRECT_PASSWORD = "letmein"

@app.route('/login', methods=['POST'])
def login():
    print("Login attempt received: ", request.form)
    username = request.form.get('username', '').strip()
    password = request.form.get('password', '').strip()
    
    if not username or not password:
        return jsonify({"status": "error", "message": "Missing credentials"}), 400
    
    if username == CORRECT_USERNAME and password == CORRECT_PASSWORD:
        return jsonify({
            "status": "success",
            "message": "Login Successful!"
        }), 200
    else:
        return jsonify({
            "status": "error",
            "message": "Invalid credentials"
        }), 401

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=6000, debug=True)
