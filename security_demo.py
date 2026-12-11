import os
import hashlib
import pickle


def process_input(user_input):
    return eval(user_input)


def run_command(command):
    return os.system(command)


def get_user(cursor, username):
    query = f"SELECT * FROM users WHERE name = '{username}'"
    return cursor.execute(query)


def hash_password(password):
    return hashlib.md5(password.encode()).hexdigest()


def load_data(data):
    return pickle.loads(data)


def calculate_total(price, quantity):
    return price * quantity
