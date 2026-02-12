import tkinter as tk
import subprocess
import sys

def lancer_script(nom_fichier):
    """
    Fonction qui permet d'ouvrir un module .py dans un processus séparéet permettant 
    au menu de rester ouvert pendant qu'on travaille sur un devis ou la gestion clients.
    """
    python_path = "/usr/local/bin/python3.13"
    subprocess.Popen([python_path, nom_fichier])

#Interface graphique menu principal
root = tk.Tk()
root.title("Logiciel de Gestion de Devis")
root.geometry("300x400")
root.configure(bg="#2c3e50")

#titre du menu
tk.Label(root, text="MENU PRINCIPAL", font=("Arial", 16, "bold"), fg="white", 
        bg="#2c3e50").pack(pady=20)

#Bouton1: fichier gestion client
tk.Button(root, text="1. Gérer les Clients", 
          command=lambda: lancer_script("gestion_clients.py"),
          width=20, height=2, bg="#ecf0f1").pack(pady=10)

#Bouton2: configurateur devis
tk.Button(root, text="2. Calculer un Devis", 
          command=lambda: lancer_script("gestion_devis.py"),
          width=20, height=2, bg="#ecf0f1").pack(pady=10)

#Bouton3: visualisation de données
tk.Button(root, text="3. Voir le Reporting", 
          command=lambda: lancer_script("reporting.py"),
          width=20, height=2, bg="#ecf0f1").pack(pady=10)

#pied de page
tk.Label(root, text="Arnaud RAMBOZ Capucine DAILLAN- 2025", fg="grey",
          bg="#2c3e50").pack(side="bottom", pady=10)

#lancement loop pour maintenir le menu affiché
root.mainloop()