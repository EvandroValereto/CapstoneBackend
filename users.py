from flask import request, jsonify
import os, json, bcrypt

USER_FILE = '/opt/studentsolutions-backend/data/users.json'

def load_users():
    if os.path.exists(USER_FILE):
        with open(USER_FILE, 'r') as f:
            return json.load(f)
    return []

def save_users(users):
    with open(USER_FILE, 'w') as f:
        json.dump(users, f, indent=2)

def register_user():
    data = request.form
    fullname = data.get('fullname')
    email = data.get('email')
    password = data.get('password')

    if not (fullname and email and password):
        return jsonify({'success': False, 'message': 'Missing fields'}), 400

    users = load_users()
    if any(u['email'] == email for u in users):
        return jsonify({'success': False, 'message': 'Email already exists'}), 400

    hashed_pw = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    users.append({
        'fullname': fullname,
        'email': email,
        'password': hashed_pw
    })
    save_users(users)
    return jsonify({'success': True, 'message': 'User registered'})
    
def login_user():
    data = request.form
    email = data.get('email')
    password = data.get('password')

    users = load_users()
    user = next((u for u in users if u['email'] == email), None)

    if not user or not bcrypt.checkpw(password.encode(), user['password'].encode()):
        return jsonify({'success': False, 'message': 'Invalid email or password'}), 401

    return jsonify({'success': True, 'message': 'Login successful'})





from flask import abort

ADMIN_SECRET = os.getenv("ADMIN_SECRET", "capstone-secret-309")

def delete_all_users():
    if request.headers.get("X-Admin-Secret") != ADMIN_SECRET:
        abort(403, "Forbidden: Invalid admin secret")

    save_users([])
    return jsonify({"success": True, "message": "All users deleted"}), 200

def delete_user_by_email():
    if request.headers.get("X-Admin-Secret") != ADMIN_SECRET:
        abort(403, "Forbidden: Invalid admin secret")

    email = request.args.get("email")
    if not email:
        return jsonify({"success": False, "message": "Missing email parameter"}), 400

    users = load_users()
    updated_users = [u for u in users if u['email'] != email]
    if len(updated_users) == len(users):
        return jsonify({"success": False, "message": "User not found"}), 404

    save_users(updated_users)
    return jsonify({"success": True, "message": f"User {email} deleted"}), 200
