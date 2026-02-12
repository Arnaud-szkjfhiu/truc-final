import tkinter as tk
from tkinter import messagebox
from tkinter import ttk
from tkinter import simpledialog
import csv
import os

#Fichiers de données
FICHIER_DEVIS = "Devis.csv"
FICHIER_CLIENTS = "Clients.csv"

#Données de calcul pour configurateur de devis
PRIX_MATIERE_KG = {"ACIER": 10, "ALU": 15, "FONTE": 12}
VITESSE_COUPE = {"ACIER": 40, "ALU": 60, "FONTE": 30}
PRIX_LAME_FORFAIT = {"HSS (Standard)": 5, "BIMETAL (Avancé)": 10, "CARBURE (Expert)": 20}
COEFF_FORME = {"ROND": 1.0, "CARRE": 1.2, "COMPLEXE": 2.0}
TAUX_HORAIRE = 60 

def verifier_client_existe(nom_recherche, rs_recherche):
    """Vérifie si le couple nom et raison sociale existe dans Clients.csv"""
    if not os.path.exists(FICHIER_CLIENTS):
        return False
    with open(FICHIER_CLIENTS, mode='r', encoding='utf-8') as file:
        reader = csv.DictReader(file, delimiter=';')
        for row in reader:
            #les deux doivent correspondre sur la même ligne
            if row["NOM"].upper() == nom_recherche.upper() and row["RAISON_SOCIALE"].upper() == rs_recherche.upper():
                return True
    return False

def calculer_prix_temps_reel(*args):
    """Calcule le prix dynamiquement sans enregistrer"""
    try:
        #Récupération des valeurs sélectionnées et saisies
        matiere = combo_matiere.get()
        lame = combo_lame.get()
        forme = combo_forme.get()
        long_str = entry_dimension.get().strip()
        qte_str = entry_quantite.get().strip()
        #Conversion sécurisée des champs numériques
        longueur = float(long_str) if long_str else 0
        quantite = int(qte_str) if qte_str else 0
        #Calcul que si tous les champs sont remplis correctement
        if matiere and lame and forme and longueur > 0 and quantite > 0:
            #Calcul du temps d'usinage
            vitesse = VITESSE_COUPE.get(matiere, 40)
            temps_usinage = longueur / vitesse
            cout_mo = (temps_usinage / 60) * TAUX_HORAIRE
            #Calcul du coût matière
            cout_matiere = PRIX_MATIERE_KG.get(matiere, 10) * (longueur / 1000)
            #Calcul du coût lame
            cout_lame = PRIX_LAME_FORFAIT.get(lame, 5)
            coeff = COEFF_FORME.get(forme, 1.0)
            #Ajout des frais fixes et des coeff
            total = (cout_mo + cout_matiere + cout_lame) * coeff * quantite
            label_total.config(text=f"TOTAL DEVIS : {total:.2f} €", fg="#27ae60")
            return total
        else:
            label_total.config(text="TOTAL DEVIS : 0.00 €", fg="#7f8c8d")
            return 0
    except ValueError:
        label_total.config(text="Saisie invalide (nombres attendus)", fg="#e74c3c")
        return 0

def enregistrer_devis():
    """Vérifie le client et enregistre officiellement le devis"""
    nom = entry_nom.get().upper().strip()
    rs = entry_rs.get().upper().strip()
    prix = calculer_prix_temps_reel()
    #Sécurité avant écriture
    if not nom or not rs:
        messagebox.showwarning("Attention", "Veuillez saisir le NOM et la RAISON SOCIALE.")
        return
    
    if prix <= 0:
        messagebox.showwarning("Attention", "Le devis doit avoir un montant supérieur à 0€.")
        return
    #On force la vérification dans la base client
    if not verifier_client_existe(nom, rs):
        messagebox.showerror("Erreur", f"Le client '{nom}' de l'entreprise '{rs}' est inconnu.\nEnregistrez-le d'abord dans 'Gestion Clients'.")
        return

    try:
        fichier_existe = os.path.exists(FICHIER_DEVIS)
        with open(FICHIER_DEVIS, mode='a', newline='', encoding='utf-8') as file:
            writer = csv.writer(file, delimiter=';')
            #On écrit l'en-tête si le fichier n'existe pas encore
            if not fichier_existe:
                writer.writerow(["NOM", "RAISON_SOCIALE", "MATIERE", "LAME", "FORME", "LONGUEUR", "QTE", "PRIX_TOTAL"])
            writer.writerow([nom, rs, combo_matiere.get(), combo_lame.get(), combo_forme.get(), 
                             entry_dimension.get(), entry_quantite.get(), round(prix, 2)])
        messagebox.showinfo("Succès", f"Devis de {round(prix, 2)}€ enregistré pour {nom} ({rs}) !")
    except Exception as e:
        messagebox.showerror("Erreur", f"Échec de l'enregistrement : {e}")

def reinitialiser_devis():
    """Demande un mot de passe et supprime l'historique des devis après confirmation"""
    mdp = simpledialog.askstring("Vérification", "Entrez le mot de passe administrateur :", show='*')
    if mdp == "admin123":
        if messagebox.askyesno("Confirmation", "Supprimer tout l'historique des devis ?"):
            if os.path.exists(FICHIER_DEVIS):
                os.remove(FICHIER_DEVIS)
                messagebox.showinfo("Succès", "Historique vidé.")
                label_total.config(text="TOTAL DEVIS : 0.00 €", fg="#7f8c8d")
    else:
        messagebox.showerror("Erreur", "Mot de passe incorrect !")

#Interface graphique
fenetre = tk.Tk()
fenetre.title("Configurateur de Devis Dynamique")
fenetre.geometry("450x720")
fenetre.configure(padx=20, pady=20)

#Section Client
tk.Label(fenetre, text="IDENTIFICATION CLIENT", font=("Arial", 10, "bold")).pack()

tk.Label(fenetre, text="Nom :").pack(pady=(5,0))
entry_nom = tk.Entry(fenetre, font=("Arial", 11), width=30)
entry_nom.pack(pady=5)

tk.Label(fenetre, text="Raison Sociale :").pack(pady=(5,0))
entry_rs = tk.Entry(fenetre, font=("Arial", 11), width=30)
entry_rs.pack(pady=5)

tk.Label(fenetre, text="------------------------------------------", fg="grey").pack()

#Section Configuration
tk.Label(fenetre, text="MATIÈRE :").pack()
combo_matiere = ttk.Combobox(fenetre, values=list(PRIX_MATIERE_KG.keys()), state="readonly")
combo_matiere.pack(pady=5)
combo_matiere.bind("<<ComboboxSelected>>", calculer_prix_temps_reel)

tk.Label(fenetre, text="TYPE DE LAME :").pack()
combo_lame = ttk.Combobox(fenetre, values=list(PRIX_LAME_FORFAIT.keys()), state="readonly")
combo_lame.pack(pady=5)
combo_lame.bind("<<ComboboxSelected>>", calculer_prix_temps_reel)

tk.Label(fenetre, text="FORME DE LA PIÈCE :").pack()
combo_forme = ttk.Combobox(fenetre, values=list(COEFF_FORME.keys()), state="readonly")
combo_forme.pack(pady=5)
combo_forme.bind("<<ComboboxSelected>>", calculer_prix_temps_reel)

tk.Label(fenetre, text="LONGUEUR DE COUPE (mm) :").pack()
entry_dimension = tk.Entry(fenetre)
entry_dimension.pack(pady=5)
entry_dimension.bind("<KeyRelease>", calculer_prix_temps_reel)

tk.Label(fenetre, text="QUANTITÉ :").pack()
entry_quantite = tk.Entry(fenetre)
entry_quantite.pack(pady=5)
entry_quantite.bind("<KeyRelease>", calculer_prix_temps_reel)

#Affichage du prix dynamique
label_total = tk.Label(fenetre, text="TOTAL DEVIS : 0.00 €", font=("Arial", 18, "bold"), fg="#7f8c8d")
label_total.pack(pady=20)

#bouton validation
bouton_ok = tk.Button(
    fenetre, 
    text="✅ VALIDER ET ENREGISTRER", 
    command=enregistrer_devis, 
    bg="#1e8449", 
    fg="black",
    font=("Arial", 12, "bold"),
    relief="raised",
    bd=4,
    height=2,
    width=25,
    cursor="hand2")
bouton_ok.pack(pady=10)

#zone admin pour vider base de données devis
tk.Label(fenetre, text="--- ADMINISTRATION ---", fg="red", font=("Arial", 9, "bold")).pack(pady=5)
tk.Button(
    fenetre, 
    text="Vider la base de données devis", 
    command=reinitialiser_devis, 
    fg="red", 
    font=("Arial", 9),
    width=30 
).pack(pady=5)

fenetre.mainloop()