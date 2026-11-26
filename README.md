# Projet final Network – Sujet 15 : réseau d'une petite entreprise

Conception, construction (Cisco Packet Tracer 9.0.1) et évaluation du réseau d'une PME de 3 niveaux.
**Question étudiée :** routage statique ou OSPF, lequel convient le mieux, notamment en cas de panne d'un lien ?

## Contenu

| Élément | Rôle |
|---|---|
| `pme_base.pkt` | Réseau complet, **sans** routage entre les étages (base commune) |
| `pme_statique.pkt` | Base + routage statique (référence / baseline) |
| `pme_ospf.pkt` | Base + OSPF |
| `configs/` | Configurations des routeurs (à coller dans le CLI) + README de construction pas à pas |
| `protocole_mesures.md` | Protocole des expériences, étape par étape |
| `resultats/mesures.csv` | Mesures brutes |
| `resultats/figures/` | Graphiques |
| `scripts/graphiques.py` | Génère les graphiques à partir du CSV |
| `scripts/rapport.py` | Génère le rapport Word |
| `rapport_projet_final.docx` | Rapport |
| `presentation_projet_final.pptx` | Présentation (10 slides) |

## Reproduire les résultats

1. Ouvrir `pme_statique.pkt` ou `pme_ospf.pkt` dans Packet Tracer 9.0.1 et attendre 1 minute.
2. Suivre `protocole_mesures.md`.
3. Ajouter les mesures dans `resultats/mesures.csv`.
4. Générer les graphiques et le rapport (Python 3, `matplotlib`, `python-docx`) :
   ```bash
   pip install matplotlib python-docx
   python3 scripts/graphiques.py
   python3 scripts/rapport.py
   ```

## Le réseau en bref

- 3 routeurs (R1, R2, R3) en triangle, un par étage, plus un routeur FAI.
- Bloc 172.16.0.0/16 : un /24 par étage, un /30 par lien entre routeurs.
- DHCP et DNS sur SRV-INFRA, intranet sur SRV-WEB, NAT/PAT sur R3 vers Internet.
- Wi-Fi salariés (2 points d'accès, WPA2) et Wi-Fi invités isolé (WRT300N branché chez le FAI).
