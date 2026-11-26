"""
Graphiques du projet final (sujet 15).

Lit resultats/mesures.csv et produit les figures dans resultats/figures/.
Usage (depuis le dossier "Projet final") :
    python3 scripts/graphiques.py

Pour ajouter des mesures : ajouter des lignes dans resultats/mesures.csv
puis relancer le script.
"""
import csv
import os
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)
CSV = os.path.join(RACINE, "resultats", "mesures.csv")
SORTIE = os.path.join(RACINE, "resultats", "figures")
os.makedirs(SORTIE, exist_ok=True)

COULEURS = {"statique": "#d97a32", "ospf": "#2a7ab9"}
NOMS = {"statique": "Statique", "ospf": "OSPF"}


def lire():
    data = defaultdict(lambda: defaultdict(list))  # data[experience][variante] = [lignes]
    with open(CSV, newline="", encoding="utf-8") as f:
        for ligne in csv.DictReader(f):
            for k in ("envoyes", "recus", "perdus"):
                ligne[k] = int(ligne[k])
            data[ligne["experience"]][ligne["variante"]].append(ligne)
    return data


def moyenne(valeurs):
    return sum(valeurs) / len(valeurs) if valeurs else 0


def figure_pertes_par_essai(data, experience, titre, fichier):
    """Barres : pings perdus pour chaque essai, une couleur par variante."""
    exp = data.get(experience, {})
    if not exp:
        return
    fig, ax = plt.subplots(figsize=(7, 4))
    variantes = [v for v in ("statique", "ospf") if v in exp]
    largeur = 0.38
    for i, v in enumerate(variantes):
        lignes = exp[v]
        x = [int(l["essai"]) + (i - (len(variantes) - 1) / 2) * largeur for l in lignes]
        y = [l["perdus"] for l in lignes]
        barres = ax.bar(x, y, width=largeur, color=COULEURS[v], label=NOMS[v])
        for b, l in zip(barres, lignes):
            etiquette = "non rétabli" if l["retabli"] == "non" else "rétabli"
            ax.annotate(etiquette, (b.get_x() + b.get_width() / 2, b.get_height()),
                        ha="center", va="bottom", fontsize=7, xytext=(0, 2),
                        textcoords="offset points")
    essais = sorted({int(l["essai"]) for v in variantes for l in exp[v]})
    ax.set_xticks(essais)
    ax.set_xlabel("Essai")
    ax.set_ylabel("Pings perdus")
    ax.set_title(titre)
    ax.legend()
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(SORTIE, fichier), dpi=200)
    plt.close(fig)


def figure_moyennes(data, fichier):
    """Barres : moyenne des pings perdus par expérience et par variante."""
    experiences = [("panne_R1R2", "Panne du lien R1–R2"), ("retour_lien", "Retour du lien")]
    fig, ax = plt.subplots(figsize=(7, 4))
    largeur = 0.38
    for i, v in enumerate(("statique", "ospf")):
        xs, ys = [], []
        for j, (e, _) in enumerate(experiences):
            lignes = data.get(e, {}).get(v, [])
            if lignes:
                xs.append(j + (i - 0.5) * largeur)
                ys.append(moyenne([l["perdus"] for l in lignes]))
        if xs:
            barres = ax.bar(xs, ys, width=largeur, color=COULEURS[v], label=NOMS[v])
            for b in barres:
                ax.annotate(f"{b.get_height():.1f}", (b.get_x() + b.get_width() / 2, b.get_height()),
                            ha="center", va="bottom", fontsize=8, xytext=(0, 2),
                            textcoords="offset points")
    ax.set_xticks(range(len(experiences)), [n for _, n in experiences])
    ax.set_ylabel("Pings perdus (moyenne)")
    ax.set_title("Pings perdus en moyenne")
    ax.legend()
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(SORTIE, fichier), dpi=200)
    plt.close(fig)


def resume(data):
    print("Résumé des mesures :")
    for e, variantes in data.items():
        for v, lignes in variantes.items():
            perdus = [l["perdus"] for l in lignes]
            retablis = sum(1 for l in lignes if l["retabli"] == "oui")
            print(f"  {e:12} {v:9} essais={len(lignes):2}  perdus moy={moyenne(perdus):5.1f}"
                  f"  min={min(perdus):3}  max={max(perdus):3}  rétabli {retablis}/{len(lignes)}")


if __name__ == "__main__":
    d = lire()
    figure_pertes_par_essai(d, "panne_R1R2", "Panne du lien R1–R2 : pings perdus par essai", "panne_par_essai.png")
    figure_pertes_par_essai(d, "retour_lien", "Retour du lien R1–R2 : pings perdus par essai", "retour_par_essai.png")
    figure_moyennes(d, "moyennes.png")
    resume(d)
    print(f"Figures enregistrées dans {SORTIE}")
