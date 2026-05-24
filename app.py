import sqlite3
import os
import subprocess

# 🔴 SECURITY: Hardcoded secret
DB_PASSWORD = "admin123"
API_KEY = "sk-hardcoded-key-1234567890abcdef"

def get_user(username):
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    
    # 🔴 SECURITY: SQL Injection vulnerability
    query = "SELECT * FROM users WHERE username = '" + username + "'"
    cursor.execute(query)
    return cursor.fetchall()

def process_input(user_input):
    # 🔴 SECURITY: Command injection
    result = subprocess.run(user_input, shell=True)
    return result

def get_all_users():
    users = get_user("admin")
    result = []
    # 🟡 PERFORMANCE: N+1 query pattern
    for user in users:
        result.append(get_user(user[0]))
    return result

def calculate(items):
    total = 0
    # 🟡 BUG: Off-by-one error
    for i in range(len(items) + 1):
        total += items[i]
    return total

def risky(data):
    # 🟡 BUG: No error handling, will crash on None
    return data.strip().upper()

# 🔵 CODE SMELL: Dead code
def unused_function():
    pass

# 🔵 STYLE: No type hints, poor naming
def fn(x, y, z):
    a = x + y
    b = a * z
    c = b - x
    return c
