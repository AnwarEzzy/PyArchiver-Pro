import sqlite3
import os
from datetime import datetime
from utils import logger

DB_FILE = "backups.db"

class DatabaseManager:
    def __init__(self, db_path=DB_FILE):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        """Initialise la table si elle n'existe pas."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS backups (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT NOT NULL,
                path TEXT NOT NULL,
                size INTEGER,
                created_at TIMESTAMP
            )
        ''')
        conn.commit()
        conn.close()

    def add_backup(self, filename, path, size, created_at):
        """Ajoute une entrée de sauvegarde."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO backups (filename, path, size, created_at)
                VALUES (?, ?, ?, ?)
            ''', (filename, path, size, created_at))
            conn.commit()
            conn.close()
            logger.info(f"Sauvegarde enregistrée en base : {filename}")
        except Exception as e:
            logger.error(f"Erreur DB add_backup : {e}")

    def get_all_backups(self):
        """Récupère toutes les sauvegardes triées par date décroissante."""
        backups = []
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM backups ORDER BY created_at DESC')
            rows = cursor.fetchall()
            for row in rows:
                backups.append({
                    "id": row["id"],
                    "name": row["filename"],
                    "path": row["path"],
                    "size": row["size"],
                    "time": datetime.fromisoformat(row["created_at"]) if row["created_at"] else None
                })
            conn.close()
        except Exception as e:
            logger.error(f"Erreur DB get_all_backups : {e}")
        return backups

    def delete_backup(self, path):
        """Supprime une sauvegarde de la base via son chemin."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('DELETE FROM backups WHERE path = ?', (path,))
            conn.commit()
            conn.close()
            logger.info(f"Sauvegarde supprimée de la base : {path}")
        except Exception as e:
            logger.error(f"Erreur DB delete_backup : {e}")
