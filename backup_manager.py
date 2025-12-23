import os
import tarfile
import shutil
from datetime import datetime
from utils import logger
from database import DatabaseManager

class BackupManager:
    def __init__(self, source_dir, dest_root_dir):
        self.source_dir = source_dir
        self.dest_root_dir = dest_root_dir
        self.db = DatabaseManager()
        
        # Vérification et création des dossiers si nécessaire
        if not os.path.exists(self.source_dir):
            try:
                os.makedirs(self.source_dir)
                logger.info(f"Dossier source créé : {self.source_dir}")
            except OSError as e:
                logger.error(f"Erreur création source: {e}")

        if not os.path.exists(self.dest_root_dir):
            try:
                os.makedirs(self.dest_root_dir)
                logger.info(f"Dossier destination créé : {self.dest_root_dir}")
            except OSError as e:
                logger.error(f"Erreur création destination: {e}")

    def create_structure(self, timestamp):
        """Crée la structure de dossiers Année/Mois/Semaine/Jour."""
        year = timestamp.strftime("%Y")
        month = timestamp.strftime("%m")
        # Semaine de l'année (ISO)
        week = timestamp.strftime("%V")
        day = timestamp.strftime("%d")
        
        path = os.path.join(self.dest_root_dir, year, month, f"Week_{week}", day)
        if not os.path.exists(path):
            os.makedirs(path, exist_ok=True)
        return path

    def perform_backup(self):
        """Exécute le processus de sauvegarde : Archiver -> Compresser -> Stocker -> DB -> Supprimer Source."""
        # 1. Vérifier s'il y a des fichiers à sauvegarder
        if not os.path.exists(self.source_dir):
            logger.warning(f"Le dossier source n'existe pas : {self.source_dir}")
            return False, "Source inexistante"

        files = os.listdir(self.source_dir)
        if not files:
            # logger.info("Aucun fichier à sauvegarder dans le dossier source.") # Trop verbeux pour le scheduler
            return False, "Aucun fichier"

        now = datetime.now()
        target_dir = self.create_structure(now)
        
        # Nom de l'archive : backup_YYYY-MM-DD_HH-MM.tar.gz
        archive_name = f"backup_{now.strftime('%Y-%m-%d_%H-%M')}.tar.gz"
        archive_path = os.path.join(target_dir, archive_name)
        
        try:
            # 2. Création de l'archive tar.gz
            logger.info(f"Début de l'archivage vers {archive_path}...")
            
            with tarfile.open(archive_path, "w:gz") as tar:
                tar.add(self.source_dir, arcname=os.path.basename(self.source_dir))
            
            file_size = os.path.getsize(archive_path)
            
            # 3. Enregistrement en Base de Données
            self.db.add_backup(archive_name, archive_path, file_size, now.isoformat())
            
            logger.info("Archivage terminé et enregistré en base.")
            
            # 4. Suppression des fichiers sources (Nettoyage)
            self._clean_source_dir()
            
            return True, archive_path
            
        except Exception as e:
            logger.error(f"Echec de la sauvegarde : {e}")
            # En cas d'erreur, on essaie de supprimer l'archive partielle si elle existe
            if os.path.exists(archive_path):
                try:
                    os.remove(archive_path)
                except:
                    pass
            return False, str(e)

    def _clean_source_dir(self):
        """Supprime le contenu du dossier source après sauvegarde réussie."""
        logger.info("Nettoyage du dossier source...")
        for filename in os.listdir(self.source_dir):
            file_path = os.path.join(self.source_dir, filename)
            try:
                if os.path.isfile(file_path) or os.path.islink(file_path):
                    os.unlink(file_path)
                elif os.path.isdir(file_path):
                    shutil.rmtree(file_path)
            except Exception as e:
                logger.error(f"Erreur lors de la suppression de {file_path}: {e}")
        logger.info("Dossier source vidé.")

    def list_archives(self):
        """Retourne la liste des archives depuis la Base de Données."""
        # Optionnel : On pourrait vérifier ici si les fichiers existent encore physiquement
        return self.db.get_all_backups()

    def delete_archive(self, path):
        """Supprime une archive physiquement ET de la base de données."""
        try:
            if os.path.exists(path):
                os.remove(path)
                logger.info(f"Fichier supprimé : {path}")
            else:
                logger.warning(f"Fichier introuvable pour suppression physique : {path}")
            
            # Suppression DB
            self.db.delete_backup(path)
            return True, "Suppression réussie"
        except Exception as e:
            logger.error(f"Erreur lors de la suppression : {e}")
            return False, str(e)
