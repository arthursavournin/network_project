"""
Charts for the final project (topic 15).

Choose the language with the LANGUE variable below:
    LANGUE = "FR"  -> reads fr/resultats/mesures.csv, writes to fr/resultats/figures/
    LANGUE = "EN"  -> reads en/results/measurements.csv, writes to en/results/figures/

Usage (from the repository root):
    pip install matplotlib
    python3 graphique.py

To add measurements: add rows to the CSV file, then run the script again.
"""
import csv
import os
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

LANGUE = "FR"  # "FR" or "EN"

ICI = os.path.dirname(os.path.abspath(__file__))

# Everything that depends on the language: file paths, CSV column names,
# values used in the CSV and texts shown on the charts.
TEXTES = {
    "FR": {
        "csv": os.path.join(ICI, "fr", "resultats", "mesures.csv"),
        "sortie": os.path.join(ICI, "fr", "resultats", "figures"),
        "col": {"experience": "experience", "variante": "variante", "essai": "essai",
                "envoyes": "envoyes", "recus": "recus", "perdus": "perdus", "retabli": "retabli"},
        "oui": "oui", "non": "non",
        "statique": "statique",
        "noms": {"statique": "Statique", "ospf": "OSPF"},
        "panne": "panne_R1R2", "retour": "retour_lien",
        "non_retabli": "non rétabli", "retabli_txt": "rétabli",
        "essai_txt": "Essai", "perdus_txt": "Pings perdus",
        "moy_txt": "Pings perdus (moyenne)", "titre_moy": "Pings perdus en moyenne",
        "nom_panne": "Panne du lien R1–R2", "nom_retour": "Retour du lien",
        "titre_panne": "Panne du lien R1–R2 : pings perdus par essai",
        "titre_retour": "Retour du lien R1–R2 : pings perdus par essai",
        "fichiers": ("panne_par_essai.png", "retour_par_essai.png", "moyennes.png"),
        "fini": "Figures enregistrées dans",
    },
    "EN": {
        "csv": os.path.join(ICI, "en", "results", "measurements.csv"),
        "sortie": os.path.join(ICI, "en", "results", "figures"),
        "col": {"experience": "experiment", "variante": "variant", "essai": "trial",
                "envoyes": "sent", "recus": "received", "perdus": "lost", "retabli": "recovered"},
        "oui": "yes", "non": "no",
        "statique": "static",
        "noms": {"static": "Static", "ospf": "OSPF"},
        "panne": "link_failure_R1R2", "retour": "link_recovery",
        "non_retabli": "still down", "retabli_txt": "restored",
        "essai_txt": "Trial", "perdus_txt": "Lost pings",
        "moy_txt": "Lost pings (average)", "titre_moy": "Average lost pings",
        "nom_panne": "R1–R2 link failure", "nom_retour": "Link recovery",
        "titre_panne": "R1–R2 link failure: lost pings per trial",
        "titre_retour": "R1–R2 link recovery: lost pings per trial",
        "fichiers": ("link_failure_per_trial.png", "link_recovery_per_trial.png", "averages.png"),
        "fini": "Figures saved in",
    },
}
# Settings for the chosen language
T = TEXTES[LANGUE]
C = T["col"]
STATIQUE = T["statique"]
COULEURS = {STATIQUE: "#d97a32", "ospf": "#2a7ab9"}
os.makedirs(T["sortie"], exist_ok=True)


def lire():
    """Reads the CSV into data[experiment][variant] = [rows]."""
    data = defaultdict(lambda: defaultdict(list))
    with open(T["csv"], newline="", encoding="utf-8") as f:
        for ligne in csv.DictReader(f):
            for k in ("envoyes", "recus", "perdus"):
                ligne[C[k]] = int(ligne[C[k]])
            data[ligne[C["experience"]]][ligne[C["variante"]]].append(ligne)
    return data


def moyenne(valeurs):
    """Average of a list (0 if the list is empty)."""
    return sum(valeurs) / len(valeurs) if valeurs else 0


def figure_pertes_par_essai(data, experience, titre, fichier):
    """Bar chart: lost pings for each trial, one colour per variant."""
    exp = data.get(experience, {})
    if not exp:
        return
    fig, ax = plt.subplots(figsize=(7, 4))
    variantes = [v for v in (STATIQUE, "ospf") if v in exp]
    largeur = 0.38
    for i, v in enumerate(variantes):
        lignes = exp[v]
        x = [int(l[C["essai"]]) + (i - (len(variantes) - 1) / 2) * largeur for l in lignes]
        y = [l[C["perdus"]] for l in lignes]
        barres = ax.bar(x, y, width=largeur, color=COULEURS[v], label=T["noms"][v])
        for b, l in zip(barres, lignes):
            etiquette = T["non_retabli"] if l[C["retabli"]] == T["non"] else T["retabli_txt"]
            ax.annotate(etiquette, (b.get_x() + b.get_width() / 2, b.get_height()),
                        ha="center", va="bottom", fontsize=7, xytext=(0, 2),
                        textcoords="offset points")
    essais = sorted({int(l[C["essai"]]) for v in variantes for l in exp[v]})
    ax.set_xticks(essais)
    ax.set_xlabel(T["essai_txt"])
    ax.set_ylabel(T["perdus_txt"])
    ax.set_title(titre)
    ax.legend()
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(T["sortie"], fichier), dpi=200)
    plt.close(fig)


def figure_moyennes(data, fichier):
    """Bar chart: average lost pings per experiment and per variant."""
    experiences = [(T["panne"], T["nom_panne"]), (T["retour"], T["nom_retour"])]
    fig, ax = plt.subplots(figsize=(7, 4))
    largeur = 0.38
    for i, v in enumerate((STATIQUE, "ospf")):
        xs, ys = [], []
        for j, (e, _) in enumerate(experiences):
            lignes = data.get(e, {}).get(v, [])
            if lignes:
                xs.append(j + (i - 0.5) * largeur)
                ys.append(moyenne([l[C["perdus"]] for l in lignes]))
        if xs:
            barres = ax.bar(xs, ys, width=largeur, color=COULEURS[v], label=T["noms"][v])
            for b in barres:
                ax.annotate(f"{b.get_height():.1f}", (b.get_x() + b.get_width() / 2, b.get_height()),
                            ha="center", va="bottom", fontsize=8, xytext=(0, 2),
                            textcoords="offset points")
    ax.set_xticks(range(len(experiences)), [n for _, n in experiences])
    ax.set_ylabel(T["moy_txt"])
    ax.set_title(T["titre_moy"])
    ax.legend()
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(T["sortie"], fichier), dpi=200)
    plt.close(fig)


def resume(data):
    """Prints a numeric summary of the measurements."""
    for e, variantes in data.items():
        for v, lignes in variantes.items():
            perdus = [l[C["perdus"]] for l in lignes]
            ok = sum(1 for l in lignes if l[C["retabli"]] == T["oui"])
            print(f"  {e:18} {v:9} n={len(lignes):2}  moy/avg={moyenne(perdus):5.1f}"
                  f"  min={min(perdus):3}  max={max(perdus):3}  {ok}/{len(lignes)}")


if __name__ == "__main__":
    # Read the measurements, draw the three charts, print the summary
    d = lire()
    f1, f2, f3 = T["fichiers"]
    figure_pertes_par_essai(d, T["panne"], T["titre_panne"], f1)
    figure_pertes_par_essai(d, T["retour"], T["titre_retour"], f2)
    figure_moyennes(d, f3)
    resume(d)
    print(T["fini"], T["sortie"])
