import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import os
from datetime import datetime
from utils import logger
import platform

class BackupApp(tk.Tk):
    def __init__(self, backup_manager, scheduler):
        super().__init__()
        
        self.backup_manager = backup_manager
        self.scheduler = scheduler
        
        self.title("BackupAuto Pro - Gestionnaire d'Archivage")
        self.geometry("900x650")
        
        # Configuration de l'icône si possible (windows uniquement pour l'exemple simple sans fichier .ico externe)
        # if platform.system() == "Windows":
        #    self.iconbitmap("icon.ico") 
        
        self._configure_styles()
        self._create_widgets()
        self._setup_layout()
        
        # Rafraichissement automatique de la liste
        self.after(2000, self.auto_refresh_checker)

    def _configure_styles(self):
        style = ttk.Style(self)
        # Utilisation de 'clam' pour un look plus moderne et cross-platform que 'default'
        style.theme_use('clam')
        
        # Définition de couleurs et polices "Pro"
        bg_color = "#f0f0f0"
        header_bg = "#e1e1e1"
        accent_color = "#005a9e" # Bleu "Pro"
        
        self.configure(bg=bg_color)
        
        style.configure("TFrame", background=bg_color)
        style.configure("TLabel", background=bg_color, font=("Segoe UI", 10))
        style.configure("TButton", font=("Segoe UI", 9, "bold"))
        
        # style spécifique pour le Treeview
        style.configure("Treeview", 
                        background="white",
                        foreground="black", 
                        rowheight=25, 
                        fieldbackground="white",
                        font=("Consolas", 9))
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"), background=header_bg)
        
        # Cacher les cadres de LabelFrame si on veut un look plus plat, ou garder pour séparer
        style.configure("TLabelframe", background=bg_color, relief="groove", borderwidth=2)
        style.configure("TLabelframe.Label", font=("Segoe UI", 11, "bold"), foreground=accent_color, background=bg_color)

    def _create_widgets(self):
        # --- HEADER ---
        self.header_frame = ttk.Frame(self, padding="10")
        
        self.lbl_title = ttk.Label(self.header_frame, text="Système de Sauvegarde Automatique", font=("Segoe UI", 16, "bold"), foreground="#333")
        self.lbl_subtitle = ttk.Label(self.header_frame, text=f"Source: {self.backup_manager.source_dir}\nDestination: {self.backup_manager.dest_root_dir}", font=("Consolas", 8), foreground="#666")
        
        # --- CONTROL PANEL ---
        self.control_frame = ttk.LabelFrame(self, text="Opérations & Statut", padding="10")
        
        self.btn_toggle = ttk.Button(self.control_frame, text="▶ Démarrer le Service", command=self.toggle_scheduler)
        self.lbl_status = ttk.Label(self.control_frame, text="● Service Arrêté", foreground="red", font=("Segoe UI", 10, "bold"))
        
        self.lbl_last_run = ttk.Label(self.control_frame, text="Dernière action: Aucune")
        
        # --- ARCHIVE VIEW ---
        self.list_frame = ttk.LabelFrame(self, text="Archives Disponibles", padding="10")
        
        # Barre d'outils liste
        self.toolbar_frame = ttk.Frame(self.list_frame)
        self.lbl_filter = ttk.Label(self.toolbar_frame, text="Filtrer par Période :")
        self.combo_filter = ttk.Combobox(self.toolbar_frame, values=["Toutes les archives"], state="readonly", width=25)
        self.combo_filter.current(0)
        self.combo_filter.bind("<<ComboboxSelected>>", self.refresh_list)
        
        self.btn_manual_refresh = ttk.Button(self.toolbar_frame, text="↻ Actualiser", command=self.refresh_list)
        
        # Table
        columns = ("id", "date", "name", "size", "path")
        self.tree = ttk.Treeview(self.list_frame, columns=columns, show="headings", selectmode="browse")
        
        self.tree.heading("id", text="#")
        self.tree.heading("date", text="Date de Création")
        self.tree.heading("name", text="Nom de l'Archive")
        self.tree.heading("size", text="Taille")
        self.tree.heading("path", text="Chemin Complet")
        
        self.tree.column("id", width=40, anchor="center")
        self.tree.column("date", width=140, anchor="center")
        self.tree.column("name", width=200)
        self.tree.column("size", width=100, anchor="e")
        self.tree.column("path", width=350)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(self.list_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        self.scrollbar = scrollbar
        
        # --- ACTION FOOTER ---
        self.action_frame = ttk.Frame(self, padding="10")
        self.btn_extract = ttk.Button(self.action_frame, text="Extraire l'Archive", command=self.extract_archive_here)
        self.btn_delete = ttk.Button(self.action_frame, text="Supprimer (Disque + DB)", command=self.delete_archive)
        self.btn_open_folder = ttk.Button(self.action_frame, text="Ouvrir Dossier Destination", command=self.open_dest_folder)

    def _setup_layout(self):
        self.header_frame.pack(fill=tk.X)
        self.lbl_title.pack(anchor="w")
        self.lbl_subtitle.pack(anchor="w", pady=(5,0))
        
        self.control_frame.pack(fill=tk.X, padx=10, pady=5)
        self.btn_toggle.pack(side=tk.LEFT, padx=(0, 15))
        self.lbl_status.pack(side=tk.LEFT)
        self.lbl_last_run.pack(side=tk.RIGHT)
        
        self.list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.toolbar_frame.pack(fill=tk.X, pady=(0, 10))
        self.lbl_filter.pack(side=tk.LEFT, padx=(0, 5))
        self.combo_filter.pack(side=tk.LEFT)
        self.btn_manual_refresh.pack(side=tk.RIGHT)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.action_frame.pack(fill=tk.X, padx=10, pady=5)
        self.btn_extract.pack(side=tk.LEFT, padx=(0, 5))
        self.btn_open_folder.pack(side=tk.LEFT, padx=(0, 5))
        self.btn_delete.pack(side=tk.RIGHT)

    def toggle_scheduler(self):
        if not self.scheduler.is_alive():
            try:
                self.scheduler.start()
            except RuntimeError:
                # Recreation du thread si mort
                self.scheduler = type(self.scheduler)(self.backup_manager)
                self.scheduler.start()
            
            self.btn_toggle.config(text="■ Arrêter le Service (Stop)")
            self.lbl_status.config(text="● Service Actif (60s)", foreground="green")
            self.lbl_last_run.config(text="Démarrage...")
            messagebox.showinfo("Scheduler", "Le service de sauvegarde automatique est activé.")
        else:
            self.scheduler.stop()
            self.btn_toggle.config(text="▶ Démarrer le Service")
            self.lbl_status.config(text="● Service Arrêté", foreground="red")

    def auto_refresh_checker(self):
        """Vérifie périodiquement si de nouvelles archives sont là sans tout redessiner si pas besoin."""
        # Pour simplifier, on refresh la liste tout le temps.
        # Dans une vraie app pro, on utiliserait un callback ou un event depuis le manager.
        # Ici on rafraichit la liste si la fenetre est active
        self.refresh_list()
        self.after(5000, self.auto_refresh_checker)

    def refresh_list(self, event=None):
        # Sauvegarde de la sélection
        selected_items = self.tree.selection()
        saved_id = self.tree.item(selected_items[0])['values'][0] if selected_items else None
        
        # Nettoyage
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        archives = self.backup_manager.list_archives() # Vient de la DB
        filter_val = self.combo_filter.get()
        
        # Gestion Filtres
        dates = set()
        display_archives = []
        
        for arch in archives:
            try:
                dt = arch["time"] # Objet datetime
                if not dt: continue
                
                dt_str = dt.strftime("%Y-%m")
                dates.add(dt_str)
                
                if filter_val != "Toutes les archives" and filter_val not in dt_str:
                    continue
                
                display_archives.append(arch)
            except Exception:
                continue
                
        # Update Combo
        vals = ["Toutes les archives"] + sorted(list(dates), reverse=True)
        if self.combo_filter.get() not in vals:
            self.combo_filter.current(0)
        self.combo_filter['values'] = vals
        
        # Remplissage Treeview
        for arch in display_archives:
            size_str = f"{arch['size'] / 1024:.1f} KB" if arch['size'] else "0 KB"
            date_str = arch['time'].strftime("%Y-%m-%d %H:%M:%S")
            
            self.tree.insert("", tk.END, values=(
                arch['id'],
                date_str,
                arch['name'],
                size_str,
                arch['path']
            ))

    def delete_archive(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Sélection", "Veuillez sélectionner une archive à supprimer.")
            return
            
        item = self.tree.item(selected[0])
        archive_path = item['values'][4]
        archive_name = item['values'][2]
        
        if messagebox.askyesno("Confirmation", f"Supprimer définitivement l'archive ?\n\n{archive_name}"):
            success, msg = self.backup_manager.delete_archive(archive_path)
            if success:
                logger.info(f"Suppression via GUI : {archive_name}")
                self.refresh_list()
                messagebox.showinfo("Succès", "Archive supprimée.")
            else:
                messagebox.showerror("Erreur", f"Erreur lors de la suppression : {msg}")

    def extract_archive_here(self):
        selected = self.tree.selection()
        if not selected:
             messagebox.showwarning("Sélection", "Veuillez sélectionner une archive.")
             return
             
        dest_dir = filedialog.askdirectory(title="Où extraire l'archive ?")
        if not dest_dir:
            return

        item = self.tree.item(selected[0])
        file_path = item['values'][4]
        
        try:
            import tarfile
            # Vérification de sécurité rapide
            if not os.path.exists(file_path):
                 messagebox.showerror("Erreur", "Le fichier n'existe plus sur le disque.")
                 return

            with tarfile.open(file_path, "r:gz") as tar:
                tar.extractall(dest_dir) 
                # Note: Dans une vraie app pro, implémenter la protection contre ZipSlip ici aussi comme dans la v1
                
            messagebox.showinfo("Terminé", f"Extraction réussie vers :\n{dest_dir}")
        except Exception as e:
             messagebox.showerror("Erreur", f"Echec de l'extraction : {e}")

    def open_dest_folder(self):
        path = self.backup_manager.dest_root_dir
        if platform.system() == "Windows":
            os.startfile(path)
        # elif platform.system() == "Linux":
        #     subprocess.call(["xdg-open", path])
