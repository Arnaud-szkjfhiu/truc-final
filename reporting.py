import matplotlib.pyplot as plt
import csv
import os
from tkinter import messagebox

def generer_reporting():
    """Fonction principale qui regroupe les deux analyses"""
    #Traitement des devis
    prix_liste = []
    if os.path.exists("Devis.csv"):
        with open("Devis.csv", mode='r', encoding='utf-8') as file:
            reader = csv.DictReader(file, delimiter=';')
            for row in reader:
                try:
                    prix_liste.append(float(row["PRIX_TOTAL"]))
                except (ValueError, KeyError):
                    continue
    
    #Traitement des clients
    departements = {}
    if os.path.exists("Clients.csv"):
        with open("Clients.csv", mode='r', encoding='utf-8') as file:
            reader = csv.DictReader(file, delimiter=';')
            for row in reader:
                try:
                    dept = str(row["DEP"]).strip()
                    if dept:
                        departements[dept] = departements.get(dept, 0) + 1
                except KeyError:
                    continue
    if not prix_liste and not departements:
        print("Erreur : Aucun fichier trouvé ou fichiers vides.")
        return

    plt.figure(figsize=(12, 6))
    plt.style.use('ggplot')

    #Graphique1
    plt.subplot(1, 2, 1)
    cat_1 = sum(1 for p in prix_liste if p <= 1000)
    cat_2 = sum(1 for p in prix_liste if 1000 < p <= 5000)
    cat_3 = sum(1 for p in prix_liste if 5000 < p <= 10000)
    cat_4 = sum(1 for p in prix_liste if p > 10000)
    labels_prix = ['0-1k€', '1k-5k€', '5k-10k€', '>10k€']
    valeurs_prix = [cat_1, cat_2, cat_3, cat_4]
    plt.bar(labels_prix, valeurs_prix, color=['#2ecc71', '#f1c40f', '#e67e22', '#e74c3c'])
    plt.title("Répartition des montants Devis")
    plt.ylabel("Nombre de devis")
    plt.xlabel("Tranches de prix")

    #Graphique2
    plt.subplot(1, 2, 2)
    if departements:
        colors = ['#3498db', '#9b59b6', '#95a5a6', '#f39c12', '#1abc9c']
        plt.pie(departements.values(), labels=departements.keys(), autopct='%1.1f%%', 
                startangle=140, colors=colors, shadow=True)
        plt.title("Clients par Département")
    else:
        plt.text(0.5, 0.5, "Aucune donnée client", ha='center')
    plt.tight_layout()
    print("Affichage des graphiques en cours...")
    plt.show()

if __name__ == "__main__":
    generer_reporting()