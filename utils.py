import logging
import os
import sys

def setup_logging(log_file="backup_app.log"):
    """Configure le système de logging pour écrire dans un fichier et la console."""
    # Créer le logger
    logger = logging.getLogger("BackupApp")
    logger.setLevel(logging.INFO)
    
    # Formatteur
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    
    # Handler fichier
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    # Handler console
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    return logger

# Instance globale
logger = setup_logging()
