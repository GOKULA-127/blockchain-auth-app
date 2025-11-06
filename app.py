import streamlit as st
import hashlib
import json
import os
import time
from dotenv import load_dotenv

# Load secret key from .env file
load_dotenv()
SECRET_KEY = os.getenv("SECRET_KEY")

# ---------------- BLOCKCHAIN CLASSES ----------------
class Block:
    def __init__(self, index, timestamp, data, previous_hash):
        self.index = index
        self.timestamp = timestamp
        self.data = data
        self.previous_hash = previous_hash
        self.hash = self.compute_hash()

    def compute_hash(self):
        block_string = f"{self.index}{self.timestamp}{self.data}{self.previous_hash}"
        return hashlib.md5(block_string.encode()).hexdigest()


class Blockchain:
    def __init__(self):
        self.chain = []
        self.load_ledger()
        if not self.chain:
            self.create_genesis_block()

    def create_genesis_block(self):
        genesis_block = Block(0, time.time(), "Genesis Block", "0")
        self.chain.append(genesis_block)
        self.save_ledger()

    def add_block(self, data):
        previous_block = self.chain[-1]
        new_block = Block(len(self.chain), time.time(), data, previous_block.hash)
        self.chain.append(new_block)
        self.save_ledger()

    def save_ledger(self):
        # Save the blockchain as readable text (.txt format)
        with open("ledger.txt", "w") as f:
            for block in self.chain:
                f.write(f"Block Index: {block.index}\n")
                f.write(f"Timestamp: {time.ctime(block.timestamp)}\n")
                f.write(f"Data: {block.data}\n")
                f.write(f"Previous Hash: {block.previous_hash}\n")
                f.write(f"Block Hash: {block.hash}\n")
                f.write("-" * 50 + "\n")

    def load_ledger(self):
        # If ledger exists, load basic data (used for continuity)
        if os.path.exists("ledger.txt"):
            self.chain = []
            with open("ledger.txt", "r") as f:
                lines = f.readlines()

            # Rebuild chain roughly (ignore formatting)
            temp_data = []
            for line in lines:
                if line.startswith("Block Index:"):
                    temp_data.append({"index": int(line.split(":")[1].strip())})
                elif line.startswith("Timestamp:"):
                    temp_data[-1]["timestamp"] = time.time()
                elif line.startswith("Data:"):
                    temp_data[-1]["data"] = line.split(":", 1)[1].strip()
                elif line.startswith("Previous Hash:"):
                    temp_data[-1]["previous_hash"] = line.split(":", 1)[1].strip()

            for b in temp_data:
                self.chain.append(Block(b["index"], b["timestamp"], b["data"], b["previous_hash"]))
        else:
            self.chain = []


# ---------------- PASSWORD VALIDATION ----------------
def check_password_strength(password):
    if len(password) < 8:
        return False, "Password must be at least 8 characters long."
    if not any(char.isupper() for char in password):
        return False, "Password must contain at least one uppercase letter."
    if not any(char.isdigit() for char in password):
        return False, "Password must contain at least one number."
    if not any(char in "!@#$%^&*()-_=+[{]};:'\",<.>/?\\|" for char in password):
        return False, "Password must contain at least one special character."
    return True, "Strong password!"


# ---------------- LOAD/STORE USERS ----------------
def load_users():
    if os.path.exists("users.json"):
        with open("users.json", "r") as f:
            return json.load(f)
    return {}


def save_users(users):
    with open("users.json", "w") as f:
        json.dump(users, f, indent=4)


# ---------------- STREAMLIT UI ----------------
st.set_page_config(page_title="Blockchain Auth System", layout="centered")
st.title("🔐 Password strength classifier & Secure Password Validation")

menu = st.sidebar.selectbox("Select Action", ["Register", "Login", "Download Ledger"])

blockchain = Blockchain()
users = load_users()

# ---------------- REGISTRATION ----------------
if menu == "Register":
    st.subheader("📝 User Registration")
    username = st.text_input("Enter Username")
    password = st.text_input("Enter Password", type="password")

    if st.button("Register"):
        if username and password:
            if username in users:
                st.warning("⚠️ Username already exists. Please choose another.")
            else:
                valid, msg = check_password_strength(password)
                if valid:
                    hashed_password = hashlib.md5(password.encode()).hexdigest()
                    users[username] = hashed_password
                    save_users(users)

                    # Add to blockchain ledger
                    blockchain.add_block(f"User: {username}, Hashed Password: {hashed_password}")
                    st.success("✅ Registration successful! Password stored securely in blockchain.")
                    
                else:
                    st.error(f"❌ Weak password: {msg}")
        else:
            st.warning("Please fill in both username and password fields.")

# ---------------- LOGIN ----------------
elif menu == "Login":
    st.subheader("🔑 User Login")
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        if username and password:
            if username not in users:
                st.error("❌ Username not found. Please register first.")
            else:
                hashed_input = hashlib.md5(password.encode()).hexdigest()
                if users[username] == hashed_input:
                    st.success("✅ Login successful!")
                else:
                    st.error("❌ Incorrect password.")
        else:
            st.warning("Please enter both username and password.")

# ---------------- DOWNLOAD LEDGER ----------------
elif menu == "Download Ledger":
    st.subheader("📥 Download Blockchain Ledger")
    key_input = st.text_input("Enter secret key to unlock ledger download", type="password")

    if st.button("Download Ledger"):
        if key_input == SECRET_KEY:
            with open("ledger.txt", "r") as f:
                ledger_data = f.read()
            st.download_button(
                label="📄 Download Blockchain Ledger (.txt)",
                data=ledger_data,
                file_name="blockchain_ledger.txt",
                mime="text/plain"
            )
        else:
            st.error("❌ Incorrect secret key! Access denied.")



