import sqlite3
import json
import hashlib
from typing import List, Dict, Optional

DB_NAME = "nigerconnect.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # Table des utilisateurs
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            nom TEXT,
            prenom TEXT,
            phone_number TEXT,
            solde REAL DEFAULT 0,
            provider TEXT DEFAULT 'email',
            provider_id TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_login TIMESTAMP
        )
    """)
    
    # Table des transactions
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            type TEXT NOT NULL, -- 'recharge', 'credit', 'transfert'
            amount REAL NOT NULL,
            recipient TEXT, -- numero ou nom
            region TEXT,
            status TEXT DEFAULT 'success',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    # Table des forfaits réseau
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS network_plans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            data_gb REAL NOT NULL,
            price INTEGER NOT NULL,
            duration_days INTEGER NOT NULL,
            plan_type TEXT NOT NULL,
            description TEXT
        )
    """)

    cursor.execute("SELECT COUNT(*) FROM network_plans")
    if cursor.fetchone()[0] == 0:
        default_plans = [
            ("Forfait Start", 5.0, 3000, 30, "mobile", "Idéal pour réseaux sociaux."),
            ("Forfait Pro", 50.0, 15000, 30, "mobile", "Pour les pros."),
            ("Fibre Home", 1000.0, 25000, 30, "fibre", "Connexion ultra-rapide."),
        ]
        cursor.executemany("""
            INSERT INTO network_plans (name, data_gb, price, duration_days, plan_type, description)
            VALUES (?, ?, ?, ?, ?, ?)
        """, default_plans)

    conn.commit()
    conn.close()

def get_db_connection():
    return sqlite3.connect(DB_NAME)

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

def create_user(email: str, password: str, nom: str = None, prenom: str = None, phone_number: str = None) -> int:
    conn = get_db_connection()
    cursor = conn.cursor()
    password_hash = hash_password(password) if password else None
    
    try:
        # Default starting balance can be 0 or small amount. Let's start with 0
        cursor.execute("""
            INSERT INTO users (email, password_hash, nom, prenom, phone_number, solde)
            VALUES (?, ?, ?, ?, ?, 0)
        """, (email, password_hash, nom, prenom, phone_number))
        user_id = cursor.lastrowid
        conn.commit()
        return user_id
    except sqlite3.IntegrityError:
        return None
    finally:
        conn.close()

def get_user_by_id(user_id: int) -> Optional[Dict]:
    conn = get_db_connection()
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT id, email, nom, prenom, phone_number, solde, created_at FROM users WHERE id = ?", (user_id,))
    user = cursor.fetchone()
    conn.close()
    return dict(user) if user else None

def verify_password(email: str, password: str) -> Optional[Dict]:
    conn = get_db_connection()
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
    user = cursor.fetchone()
    
    if not user:
        conn.close()
        return None
        
    user_dict = dict(user)
    if user_dict["password_hash"] == hash_password(password):
        cursor.execute("UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE id = ?", (user_dict["id"],))
        conn.commit()
        conn.close()
        user_dict.pop("password_hash")
        return user_dict
    
    conn.close()
    return None

def update_user_balance(user_id: int, amount: float):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET solde = solde + ? WHERE id = ?", (amount, user_id))
    conn.commit()
    conn.close()

def create_transaction(user_id: int, tx_type: str, amount: float, recipient: str = None, region: str = None):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO transactions (user_id, type, amount, recipient, region)
        VALUES (?, ?, ?, ?, ?)
    """, (user_id, tx_type, amount, recipient, region))
    conn.commit()
    conn.close()

def get_user_transactions(user_id: int) -> List[Dict]:
    conn = get_db_connection()
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM transactions WHERE user_id = ? ORDER BY created_at DESC", (user_id,))
    txs = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return txs

init_db()
