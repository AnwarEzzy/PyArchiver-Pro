import threading
import time
from utils import logger

class BackupScheduler(threading.Thread):
    def __init__(self, backup_manager, interval=60):
        super().__init__()
        self.backup_manager = backup_manager
        self.interval = interval
        self.running = False
        self.daemon = True # Le thread s'arrêtera si le programme principal quitte
        
    def run(self):
        """Boucle principale du thread."""
        self.running = True
        logger.info(f"Scheduler démarré. Intervalle : {self.interval} secondes.")
        
        while self.running:
            # On effectue une attente fractionnée pour permettre un arrêt rapide
            for _ in range(self.interval):
                if not self.running:
                    break
                time.sleep(1)
            
            if self.running:
                logger.debug("Lancement de la tâche planifiée...")
                try:
                    success, result = self.backup_manager.perform_backup()
                    if success:
                        logger.info(f"Sauvegarde automatique réussie : {result}")
                    elif result: # S'il y a un message d'erreur ou si c'est juste "rien à faire"
                         if "Aucun fichier" not in str(result): # On évite de spammer si vide
                            logger.warning(f"Message de la sauvegarde : {result}")
                except Exception as e:
                    logger.error(f"Erreur inattendue dans le scheduler : {e}")

    def stop(self):
        """Arrêté proprement le thread."""
        self.running = False
        logger.info("Arrêt du scheduler demandé...")
