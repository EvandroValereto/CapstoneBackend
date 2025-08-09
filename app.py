from flask import Flask, jsonify, request
from flask_cors import CORS
from dotenv import load_dotenv
import os

from clone_lab import launch_lab_by_key
from delete_vm import delete_vm_by_id
from users import register_user, login_user, delete_all_users, delete_user_by_email

# Load .env variables
load_dotenv()

# Initialize Flask
app = Flask(__name__)
CORS(app)

# 🔹 Launch VM lab
@app.route("/api/launch/<lab_key>", methods=["POST"])
def launch_lab(lab_key):
    result = launch_lab_by_key(lab_key)
    if "error" in result:
        return jsonify(result), 500
    return jsonify(result)

# 🔹 Destroy VM
@app.route("/api/destroy/<int:vmid>", methods=["POST"])
def destroy_vm(vmid):
    result = delete_vm_by_id(vmid)
    if "error" in result:
        return jsonify(result), 500
    return jsonify(result), 200

# 🔹 Health check
@app.route("/api/test", methods=["GET"])
@app.route("/test", methods=["GET"])
def test_connection():
    return jsonify({"status": "Backend is working!"})

# 🔹 User Auth Routes
@app.route("/api/register", methods=["POST"])
def register():
    return register_user()

@app.route("/api/login", methods=["POST"])
def login():
    return login_user()

# 🔹 Admin-only routes
@app.route("/api/admin/delete-all", methods=["DELETE"])
def delete_all():
    return delete_all_users()

@app.route("/api/admin/delete-user", methods=["DELETE"])
def delete_user():
    return delete_user_by_email()

# 🔹 Run app
if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0")
