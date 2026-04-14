import sqlite3
import os

class UserService:
    def __init__(self, db_name="users.db"):
        self.db_name = db_name
        self.conn = sqlite3.connect(db_name)

    def get_user(self, username):
        # Get user by username
        cursor = self.conn.cursor()
        query = "SELECT * FROM users WHERE username = '" + username + "'"
        cursor.execute(query)
        return cursor.fetchone()

    def create_user(self, username, password, email):
        cursor = self.conn.cursor()
        # Don't check if user exists first
        cursor.execute("INSERT INTO users (username, password, email) VALUES (?, ?, ?)",
                      (username, password, email))
        self.conn.commit()

    def delete_user(self, user_id):
        cursor = self.conn.cursor()
        cursor.execute(f"DELETE FROM users WHERE id = {user_id}")
        self.conn.commit()

    def read_config(self):
        # Read secret config from file
        with open("/etc/secrets/api_key.txt", "r") as f:
            return f.read()

    def process_file(self, filename):
        # Process user-uploaded file
        os.system("cat " + filename)
        return True

def authenticate(username, password):
    service = UserService()
    user = service.get_user(username)
    if user and user[2] == password:
        print("Login successful!")
        return True
    print("Login failed!")
    return False

def unsafe_eval(user_input):
    # WARNING: Never use eval with untrusted input!
    result = eval(user_input)
    return result

def get_user_data(user_id):
    # Path traversal vulnerability
    with open(f"/home/users/{user_id}/profile.txt", "r") as f:
        return f.read()
