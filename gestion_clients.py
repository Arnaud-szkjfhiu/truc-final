import tkinter as tk
from tkinter import messagebox, ttk, simpledialog # Ajout de simpledialog pour le mdp
import csv
import os

#importattion du dico externe pour les villes
try:
    from donnees_villes import VILLES_PAR_DEP
except ImportError:
    #Si le fichier n'est pas trouvé on initialise un dictionnaire vide pour éviter les erreurs
    VILLES_PAR_DEP = {}
FICHIER_CLIENTS = "Clients.csv"

#Validation des touches clavier pour blindage de l'application
def valider_texte(char):
    """Autorise uniquement les lettres et symboles de ponctuation"""
    return char.isalpha() or char in " -'" or char == ""

def valider_dep(texte_futur):
    """Autorise uniquement les chiffres et limite à 2 caractères"""
    return texte_futur.isdigit() and len(texte_futur) <= 2 or texte_futur == ""

def valider_tel(texte_futur):
    """Autorise uniquement les chiffres et limite à 10 caractères"""
    return texte_futur.isdigit() and len(texte_futur) <= 10 or texte_futur == ""

#logique pour les villes
def maj_villes(event):
    """Filtre les villes du dictionnaire selon le numéro de département"""
    dep = entry_dep.get().strip()
    if dep in VILLES_PAR_DEP:
        combo_ville['values'] = VILLES_PAR_DEP[dep]
    else:
        combo_ville['values'] = []

#gestion des clients
def client_existe_deja(nom_neuf, prenom_neuf):
    """Parcours le CSV pour éviter d'enregistrer deux fois le même client"""
    if not os.path.exists(FICHIER_CLIENTS): return False
    try:
        with open(FICHIER_CLIENTS, mode='r', encoding='utf-8') as file:
            reader = csv.DictReader(file, delimiter=';')
            for row in reader:
                if row["NOM"].upper() == nom_neuf.upper() and row["PRENOM"].upper() == prenom_neuf.upper():
                    return True
    except: return False
    return False

def nettoyer_champs():
    """Remet le formulaire à zéro"""
    entry_nom.delete(0, tk.END)
    entry_prenom.delete(0, tk.END)
    entry_rs.delete(0, tk.END)
    entry_adresse.delete(0, tk.END)
    entry_dep.delete(0, tk.END)
    combo_ville.set("")
    entry_tel.delete(0, tk.END)
    entry_email.delete(0, tk.END)

def enregistrer_client():
    """Vérifie lz conformité et écrit dans le CSV"""
    nom = entry_nom.get().upper().strip()
    prenom = entry_prenom.get().upper().strip()
    raison_sociale = entry_rs.get().upper().strip()
    adresse = entry_adresse.get().upper().strip()
    dep = entry_dep.get().strip()
    ville = combo_ville.get().upper().strip()
    tel = entry_tel.get().strip()
    email = entry_email.get().upper().strip()

    if not nom or not dep or not ville:
        messagebox.showerror("Erreur", "Champs obligatoires manquants (Nom, Département, Ville).")
        return
    
    if len(tel) != 10:
        messagebox.showerror("Erreur", "Le numéro de téléphone doit comporter exactement 10 chiffres.")
        return

    if client_existe_deja(nom, prenom):
        messagebox.showwarning("Doublon", f"Le contact {nom} {prenom} existe déjà.")
        return

    try:
        ex = os.path.exists(FICHIER_CLIENTS)
        with open(FICHIER_CLIENTS, mode='a', newline='', encoding='utf-8') as f:
            w = csv.writer(f, delimiter=';')
            if not ex:
                w.writerow(["NOM", "PRENOM", "RAISON_SOCIALE", "ADRESSE", "DEP", "VILLE", "TEL", "EMAIL"])
            w.writerow([nom, prenom, raison_sociale, adresse, dep, ville, tel, email])
        
        messagebox.showinfo("Succès", f"Fiche de {nom} enregistrée !")
        nettoyer_champs()
    except Exception as e:
        messagebox.showerror("Erreur", f"Erreur : {e}")

def rechercher_client():
    """Parcourt la BDD pour trouver un client par son nom ou son entreprise et affiche les résultats"""
    recherche = entry_recherche.get().upper().strip()
    if not recherche: return
    trouve = False
    resultat = ""
    if os.path.exists(FICHIER_CLIENTS):
        with open(FICHIER_CLIENTS, mode='r', encoding='utf-8') as file:
            #On utilise DictReader pour lire les colonnes par leurs noms
            reader = csv.DictReader(file, delimiter=';')
            for row in reader:
                if row["NOM"] == recherche or row["RAISON_SOCIALE"] == recherche:
                    resultat += f"{row['NOM']} {row['PRENOM']} ({row['RAISON_SOCIALE']}) - {row['VILLE']}\n"
                    trouve = True
    if trouve:
        messagebox.showinfo("Résultat", resultat)
    else:
        messagebox.showinfo("Résultat", "Aucun client trouvé.")

def reinitialiser_base():
    """Demande un mot de passe et supprime le fichier CSV après confirmation"""
    mdp = simpledialog.askstring("Vérification", "Entrez le mot de passe administrateur :", show='*')
    if mdp == "admin123":
        if messagebox.askyesno("Confirmation", "Voulez-vous vraiment supprimer tous les clients ?"):
            if os.path.exists(FICHIER_CLIENTS):
                #Suppression physique du fichier sur le disque dur
                os.remove(FICHIER_CLIENTS)
                messagebox.showinfo("Nettoyage", "La base de données clients a été supprimée.")
    else:
        messagebox.showerror("Erreur", "Mot de passe incorrect !")

#Interface graphique
fenetre = tk.Tk()
fenetre.title("ISTP - Gestion Clients V2")
fenetre.geometry("400x850")

#Enregistrement des validations avec Tkinter
v_txt = fenetre.register(valider_texte)
v_dep = fenetre.register(valider_dep)
v_num = fenetre.register(valider_tel)

#Formulaire d'enregistrement
#Chaque champ texte utilise 'validatecommand' pour bloquer les mauvais caractères en temps réel
tk.Label(fenetre, text="Nom (Obligatoire) :").pack(pady=2)
entry_nom = tk.Entry(fenetre, validate="key", validatecommand=(v_txt, '%S')); entry_nom.pack()

tk.Label(fenetre, text="Prénom :").pack(pady=2)
entry_prenom = tk.Entry(fenetre, validate="key", validatecommand=(v_txt, '%S')); entry_prenom.pack()

tk.Label(fenetre, text="Raison Sociale :").pack(pady=2)
entry_rs = tk.Entry(fenetre, validate="key", validatecommand=(v_txt, '%S')); entry_rs.pack()

tk.Label(fenetre, text="Adresse :").pack(pady=2)
entry_adresse = tk.Entry(fenetre); entry_adresse.pack()

tk.Label(fenetre, text="Département (2 chiffres max) :").pack(pady=2)
entry_dep = tk.Entry(fenetre, validate="key", validatecommand=(v_dep, '%P'))
entry_dep.pack()
entry_dep.bind("<KeyRelease>", maj_villes)

tk.Label(fenetre, text="Ville :").pack(pady=2)
combo_ville = ttk.Combobox(fenetre, validate="key", validatecommand=(v_txt, '%S'))
combo_ville.pack()

tk.Label(fenetre, text="Téléphone (10 chiffres max) :").pack(pady=2)
entry_tel = tk.Entry(fenetre, validate="key", validatecommand=(v_num, '%P')); entry_tel.pack()

tk.Label(fenetre, text="Email :").pack(pady=2)
entry_email = tk.Entry(fenetre); entry_email.pack()

#Boutons d'action
tk.Button(fenetre, text="Enregistrer Client", command=enregistrer_client, 
          bg="#1e8449", fg="black", font=("Arial", 10, "bold"), height=2, width=20).pack(pady=10)
tk.Button(fenetre, text="Nettoyer Formulaire", command=nettoyer_champs).pack()

#Zone de recherche
tk.Label(fenetre, text="--- RECHERCHE ---", font=("Arial", 10, "bold")).pack(pady=15)
entry_recherche = tk.Entry(fenetre); entry_recherche.pack()
tk.Button(fenetre, text="Chercher par Nom ou Entreprise", command=rechercher_client).pack(pady=5)

#Zone administration pour vider base de données clients
tk.Label(fenetre, text="--- ADMINISTRATION ---", fg="red").pack(pady=15)
tk.Button(fenetre, text="Vider la base de données", command=reinitialiser_base, fg="red").pack()

fenetre.mainloop()