import sys
import os
from backup_manager import BackupManager
from scheduler import BackupScheduler
from gui import BackupApp
from utils import logger
import tkinter as tk

# Configuration des chemins selon la demande utilisateur
SOURCE_DIR = r"C:\Users\Anwar\Desktop\Education\Unix\source"
DEST_DIR = r"C:\Users\Anwar\Desktop\Education\Unix\destination"

def main():
    logger.info("Démarrage de l'application BackupAuto...")
    
    # 1. Initialisation Manager
    manager = BackupManager(SOURCE_DIR, DEST_DIR)
    
    # 2. Initialisation Scheduler
    scheduler = BackupScheduler(manager, interval=60)
    
    # 3. Initialisation GUI
    app = BackupApp(manager, scheduler)
    
    # Gestion de la fermeture propre
    def on_closing():
        if scheduler.is_alive():
            scheduler.stop()
        app.destroy()
        sys.exit(0)
        
    app.protocol("WM_DELETE_WINDOW", on_closing)
    
    # Lancement boucle événementielle
    app.mainloop()

if __name__ == "__main__":
    main()
