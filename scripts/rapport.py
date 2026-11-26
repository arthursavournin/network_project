"""
Génère le rapport Word du projet final : rapport_projet_final.docx
Usage (depuis le dossier "Projet final") :
    python3 scripts/rapport.py

Les passages surlignés en jaune dans le document sont à compléter.
"""
import csv
import os
from collections import defaultdict

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX
from docx.shared import Cm, Pt

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)
FIG = os.path.join(RACINE, "resultats", "figures")
SORTIE = os.path.join(RACINE, "rapport_projet_final.docx")

doc = Document()
style = doc.styles["Normal"]
style.font.name = "Calibri"
style.font.size = Pt(11)
for s in doc.sections:
    s.left_margin = s.right_margin = Cm(2.2)


# ---------- petites fonctions d'aide ----------
def titre(texte, niveau=1):
    doc.add_heading(texte, level=niveau)


def para(texte, a_completer=False):
    p = doc.add_paragraph()
    r = p.add_run(texte)
    if a_completer:
        r.font.highlight_color = WD_COLOR_INDEX.YELLOW
    p.paragraph_format.space_after = Pt(6)
    return p


def puces(liste):
    for t in liste:
        doc.add_paragraph(t, style="List Bullet")


def tableau(entetes, lignes, a_completer_cols=()):
    t = doc.add_table(rows=1, cols=len(entetes))
    t.style = "Light Grid Accent 1"
    for i, h in enumerate(entetes):
        t.rows[0].cells[i].text = h
    for ligne in lignes:
        cells = t.add_row().cells
        for i, v in enumerate(ligne):
            cells[i].text = str(v)
            if i in a_completer_cols and str(v).startswith("à "):
                for r in cells[i].paragraphs[0].runs:
                    r.font.highlight_color = WD_COLOR_INDEX.YELLOW
    doc.add_paragraph()


def figure(fichier, legende, largeur=15):
    chemin = os.path.join(FIG, fichier)
    if os.path.exists(chemin):
        doc.add_picture(chemin, width=Cm(largeur))
        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    p = doc.add_paragraph(legende)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.runs[0].italic = True


def code(texte):
    p = doc.add_paragraph()
    r = p.add_run(texte)
    r.font.name = "Courier New"
    r.font.size = Pt(9)


# ---------- lecture des mesures ----------
mesures = defaultdict(lambda: defaultdict(list))
with open(os.path.join(RACINE, "resultats", "mesures.csv"), encoding="utf-8") as f:
    for l in csv.DictReader(f):
        mesures[l["experience"]][l["variante"]].append(l)


def stats(exp, var):
    lignes = mesures[exp][var]
    if not lignes:
        return None
    p = [int(l["perdus"]) for l in lignes]
    r = sum(1 for l in lignes if l["retabli"] == "oui")
    return {"n": len(p), "moy": sum(p) / len(p), "min": min(p), "max": max(p), "retablis": r}


def cellules(exp, var):
    s = stats(exp, var)
    if s is None:
        return ["à mesurer"] * 5
    return [s["n"], f"{s['moy']:.1f}", s["min"], s["max"], f"{s['retablis']}/{s['n']}"]


# =====================================================================
# PAGE DE GARDE
# =====================================================================
doc.add_heading("Conception et évaluation du réseau d'une petite entreprise", 0)
para("Projet final – Network (MESIIN475226) – Sujet 15")
para("Groupe : Arthur, Dov, Noah", a_completer=True)
para("Enseignant : Dr. Hrishikesh Dutta – ESILV")
para("Code et fichiers Packet Tracer : https://github.com/arthursavournin/network_project")
doc.add_page_break()

# =====================================================================
# 1. PROBLÈME ET OBJECTIFS
# =====================================================================
titre("1. Problème et objectifs")
para(
    "Une petite entreprise (PME) d'environ 35 salariés occupe un bâtiment de trois niveaux. "
    "Elle a besoin d'un réseau qui relie tous ses postes, qui donne accès à ses serveurs internes "
    "(un site intranet et les services d'infrastructure) et à Internet, et qui propose un Wi-Fi "
    "pour les salariés ainsi qu'un Wi-Fi séparé pour les visiteurs. Le réseau doit aussi continuer "
    "à fonctionner si un câble entre deux étages est coupé."
)
para(
    "Le sujet 15 demande de concevoir ce réseau dans Cisco Packet Tracer, puis de l'évaluer : "
    "il ne suffit pas de montrer que les machines se « pinguent », il faut justifier les choix "
    "et mesurer le comportement du réseau, en particulier en cas de panne."
)
titre("1.1 Question étudiée", 2)
para(
    "Dans notre réseau, quel mode de routage est le plus adapté : un routage statique, "
    "configuré à la main, ou un routage dynamique OSPF, qui calcule les chemins tout seul avec "
    "l'algorithme de Dijkstra ? Nous comparons les deux en fonctionnement normal et lorsqu'un "
    "lien entre deux routeurs tombe en panne."
)
titre("1.2 Cahier des charges", 2)
tableau(
    ["#", "Exigence"],
    [
        ["F1", "Chaque niveau a son propre sous-réseau."],
        ["F2", "Tous les postes communiquent entre eux et avec les serveurs."],
        ["F3", "Les postes reçoivent leur adresse IP automatiquement (DHCP)."],
        ["F4", "L'intranet est accessible par son nom (intranet.pme.local) grâce au DNS."],
        ["F5", "Le plan d'adressage permet à l'entreprise de doubler de taille."],
        ["F6", "Tout le réseau de l'entreprise accède à Internet avec une seule adresse publique (NAT)."],
        ["F7", "Un Wi-Fi salariés sécurisé (WPA2) donne les mêmes droits qu'un poste filaire."],
        ["F8", "Un Wi-Fi invités sécurisé (WPA2) donne accès à Internet seulement, pas à l'intranet."],
        ["R1", "La coupure d'un lien entre routeurs ne doit isoler aucun étage."],
        ["R2", "Le réseau doit se rétablir tout seul après une panne, sans intervention humaine."],
        ["P1", "Le trafic doit passer par les liens rapides ; le lien lent ne sert que de secours."],
    ],
)
titre("1.3 Objectifs", 2)
puces([
    "Concevoir un réseau simple, réaliste et explicable, qui respecte le cahier des charges.",
    "Construire ce réseau dans Packet Tracer et vérifier qu'il fonctionne.",
    "Comparer le routage statique (notre référence, ou « baseline ») et OSPF.",
    "Mesurer, pour chacun, ce qui se passe quand le lien entre R1 et R2 est coupé, puis réparé.",
    "Identifier les limites de notre conception.",
])

# =====================================================================
# 2. NOTIONS RÉSEAU UTILISÉES
# =====================================================================
titre("2. Notions réseau utilisées")
titre("2.1 Couches et équipements", 2)
para(
    "Le cours présente le réseau en couches. Les switchs travaillent avec les adresses MAC "
    "(couche liaison) : ils relient les machines d'un même réseau local. Les routeurs travaillent "
    "avec les adresses IP (couche réseau) : ils relient des réseaux différents et choisissent le "
    "chemin d'un paquet grâce à leur table de routage. Un point d'accès Wi-Fi est un pont de "
    "couche 2 : il prolonge un réseau local par radio, sans changer d'adresse. Un routeur Wi-Fi "
    "(comme une box) est au contraire un routeur de couche 3 qui crée son propre réseau."
)
titre("2.2 Adressage IPv4, masques et sous-réseaux", 2)
para(
    "Une adresse IPv4 fait 32 bits. Le masque indique quelle partie de l'adresse désigne le réseau "
    "et quelle partie désigne la machine. En faisant un ET logique entre une adresse et son masque, "
    "on obtient l'adresse du réseau. Si deux machines obtiennent le même résultat, elles sont sur le "
    "même réseau et se parlent directement ; sinon, elles passent par leur passerelle (le routeur). "
    "Découper un grand bloc d'adresses en plusieurs sous-réseaux (le « subnetting ») permet de "
    "séparer les étages tout en gardant une organisation logique. Avec h bits pour la partie "
    "machine, un sous-réseau contient 2^h − 2 adresses utilisables."
)
titre("2.3 Routage : Bellman-Ford et Dijkstra", 2)
para(
    "Le cours présente deux familles d'algorithmes de routage. Avec Bellman-Ford (vecteur de "
    "distance, utilisé par RIP), chaque routeur échange avec ses voisins sa distance vers chaque "
    "destination et choisit le voisin qui donne la plus petite distance. Avec Dijkstra (état de "
    "liens, utilisé par OSPF), chaque routeur connaît la carte complète du réseau et calcule "
    "lui-même les plus courts chemins. OSPF utilise comme poids des liens un coût calculé à partir "
    "de la bande passante : coût = 10^8 / bande passante. Un lien Gigabit coûte donc 1 et un lien "
    "à 10 Mb/s coûte 10."
)
para(
    "Le routage statique est l'approche la plus simple : l'administrateur écrit à la main, sur "
    "chaque routeur, par où envoyer chaque réseau. Il n'y a aucun échange entre routeurs, mais "
    "aussi aucune adaptation en cas de panne."
)
para(
    "Quand un routeur apprend la même destination par plusieurs sources, il garde celle qui a la "
    "plus petite « distance administrative » : 1 pour une route statique, 110 pour OSPF, 120 pour "
    "RIP. C'est pour cela que nous avons créé un fichier Packet Tracer séparé par mode de routage : "
    "une route statique oubliée aurait sinon pris le dessus sur OSPF."
)
titre("2.4 Services : DHCP, DNS et NAT", 2)
puces([
    "DHCP : un poste qui démarre demande une adresse en envoyant un message à tout le monde "
    "(broadcast). Comme un routeur ne laisse pas passer les broadcasts, on configure sur chaque "
    "routeur d'étage un « relais DHCP » (ip helper-address) qui transmet la demande au serveur.",
    "DNS : il traduit un nom (intranet.pme.local) en adresse IP (172.16.30.20).",
    "NAT/PAT : les adresses privées (172.16.x.x, 192.168.x.x) ne circulent pas sur Internet. "
    "Le routeur de sortie remplace l'adresse privée par son adresse publique et distingue les "
    "conversations grâce aux numéros de port (c'est le « PAT », ou NAT avec surcharge).",
])

titre("2.5 Wi-Fi et sécurité", 2)
para(
    "Un réseau Wi-Fi est identifié par son nom, le SSID. Pour s'y connecter, un appareil doit "
    "connaître ce nom et la clé du réseau. Avec WPA2-PSK (« Pre-Shared Key »), tous les appareils "
    "utilisent la même clé, qui sert à chiffrer les échanges avec l'algorithme AES : sans la clé, "
    "on ne peut ni se connecter ni lire le trafic. Nous utilisons deux clés différentes pour les "
    "salariés et pour les invités, afin qu'un invité ne puisse pas rejoindre le réseau des salariés."
)
titre("2.6 Liaison série et WAN", 2)
para(
    "Le lien entre l'entreprise et son fournisseur d'accès est un lien longue distance (WAN). "
    "Nous l'avons représenté par une liaison série, comme on en trouve dans les liaisons louées à "
    "un opérateur. Sur une liaison série, les deux extrémités doivent émettre au même rythme : un "
    "seul côté, appelé DCE, fournit ce rythme (l'horloge, réglée par la commande clock rate) et "
    "l'autre, le DTE, le suit. Dans la réalité, c'est l'opérateur qui fournit l'horloge ; nous "
    "avons donc placé le côté DCE sur le routeur du FAI."
)

# =====================================================================
# 3. MÉTHODOLOGIE ET CHOIX DE CONCEPTION
# =====================================================================
titre("3. Méthodologie et choix de conception")
titre("3.1 Démarche", 2)
puces([
    "Écrire le cahier des charges (section 1.2).",
    "Concevoir la topologie et le plan d'adressage.",
    "Écrire les configurations des routeurs dans des fichiers texte (dossier configs/).",
    "Construire le réseau dans Packet Tracer : un fichier de base sans routage entre étages "
    "(pme_base.pkt), puis deux variantes (pme_statique.pkt et pme_ospf.pkt).",
    "Vérifier le bon fonctionnement (DHCP, DNS, Internet, Wi-Fi).",
    "Réaliser des expériences contrôlées en ne changeant qu'une chose à la fois : le mode de routage.",
])
titre("3.2 Topologie", 2)
figure("topologie.png", "Figure 1 – Topologie du réseau dans Packet Tracer", 16)
para(
    "Chaque niveau du bâtiment a son propre routeur : R1 pour l'étage 1 (administratif), R2 pour "
    "l'étage 2 (technique et commercial) et R3 pour le rez-de-chaussée (salle serveurs). Les trois "
    "routeurs sont reliés en triangle. Ce choix est central : avec une simple ligne R1–R2–R3, la "
    "coupure d'un câble isolerait un étage ; avec un triangle, il existe toujours un second chemin "
    "(exigence R1)."
)
para(
    "Le lien direct R1–R3 est déclaré comme un lien lent de 10 Mb/s (commande bandwidth 10000). "
    "Il joue le rôle de lien de secours. Physiquement, dans Packet Tracer, il reste un câble "
    "Gigabit : seule la valeur utilisée par OSPF pour calculer le coût change."
)
para(
    "R3 est aussi le routeur de bordure : il est relié au routeur du fournisseur d'accès (FAI) par "
    "une liaison série, comme une liaison WAN louée à un opérateur. Le FAI est relié à un serveur "
    "qui représente « Internet » et à la box Wi-Fi des invités."
)
titre("3.3 Choix des équipements", 2)
tableau(
    ["Équipement", "Rôle", "Pourquoi ce choix"],
    [
        ["Routeur Cisco 2911 (×4)", "R1, R2, R3, FAI", "3 ports Gigabit : exactement 1 LAN + 2 liens du triangle. Gère statique, OSPF, NAT, relais DHCP."],
        ["Module HWIC-2T", "Port série sur R3 et FAI", "R3 n'avait plus de port libre ; une liaison série représente une liaison WAN opérateur."],
        ["Switch Cisco 2960 (×3)", "Un par étage", "Relie les machines d'un même LAN sans collisions (contrairement à un hub)."],
        ["SRV-INFRA", "DHCP + DNS", "Services d'infrastructure regroupés sur une machine, courant en PME."],
        ["SRV-WEB", "Intranet", "Site interne de l'entreprise."],
        ["SRV-INTERNET", "Site web + DNS « public »", "Simule Internet pour tester le NAT."],
        ["AccessPoint-PT (×2)", "Wi-Fi salariés", "Pont de couche 2 : le laptop est un poste du LAN comme un autre."],
        ["WRT300N", "Wi-Fi invités", "Routeur avec NAT et DHCP : crée un réseau séparé pour les invités."],
    ],
)
titre("3.4 Plan d'adressage", 2)
para(
    "Nous utilisons le bloc privé 172.16.0.0/16. Chaque LAN reçoit un /24 (254 adresses "
    "utilisables, largement assez pour 25 postes et pour doubler l'entreprise). Chaque lien entre "
    "deux routeurs reçoit un /30 : 2^2 − 2 = 2 adresses, une par routeur, sans gaspillage. "
    "Dans chaque LAN, l'adresse .1 est la passerelle, .2 à .49 sont réservées aux équipements à "
    "adresse fixe et .50 à .250 sont distribuées par DHCP."
)
tableau(
    ["Réseau", "Adresse", "Passerelle / adresses"],
    [
        ["LAN étage 1 (administratif)", "172.16.10.0/24", "172.16.10.1 (R1)"],
        ["LAN étage 2 (technique)", "172.16.20.0/24", "172.16.20.1 (R2)"],
        ["LAN RDC (serveurs)", "172.16.30.0/24", "172.16.30.1 (R3) ; SRV-INFRA .10 ; SRV-WEB .20"],
        ["Lien R1–R2", "172.16.255.0/30", "R1 .1 ; R2 .2"],
        ["Lien R2–R3", "172.16.255.4/30", "R2 .5 ; R3 .6"],
        ["Lien R1–R3 (lent)", "172.16.255.8/30", "R1 .9 ; R3 .10"],
        ["Lien R3–FAI (série)", "203.0.113.0/30", "FAI .1 ; R3 .2 (adresse publique de l'entreprise)"],
        ["Lien FAI–Wi-Fi invités", "203.0.113.4/30", "FAI .5 ; WRT300N .6"],
        ["« Internet »", "198.51.100.0/24", "FAI .1 ; SRV-INTERNET .10"],
        ["Wi-Fi invités", "192.168.0.0/24", "WRT300N .1 ; invités à partir de .100"],
    ],
)
para(
    "Les plages 203.0.113.0/24 et 198.51.100.0/24 sont réservées à la documentation : elles "
    "jouent le rôle d'adresses publiques sans en utiliser de vraies."
)
titre("3.5 Wi-Fi salariés et Wi-Fi invités", 2)
para(
    "Les salariés utilisent deux points d'accès (AP-1 à l'étage 1, AP-2 à l'étage 2) avec le même "
    "nom de réseau, PME-Salaries, protégé en WPA2. Un laptop connecté reçoit une adresse du LAN "
    "de l'étage et a les mêmes droits qu'un poste filaire."
)
para(
    "Les invités utilisent un routeur Wi-Fi WRT300N (réseau PME-Invites, autre mot de passe). "
    "Ce routeur n'est pas branché sur le réseau de l'entreprise mais directement chez le FAI, "
    "comme une seconde ligne Internet. Les invités sont donc physiquement séparés de l'intranet : "
    "le FAI ne connaît pas les adresses 172.16.x.x, et le NAT de R3 bloque les connexions qui "
    "arrivent de l'extérieur. Cette solution évite d'avoir à écrire des listes de contrôle d'accès "
    "(ACL), que nous n'avons pas vues en cours."
)
titre("3.6 Configuration des routeurs", 2)
para(
    "Toutes les configurations sont dans le dossier configs/ du dépôt. La base commune contient "
    "les adresses, le relais DHCP et le NAT. Voici par exemple la partie NAT de R3 :"
)
code(
    "access-list 1 permit 172.16.0.0 0.0.255.255\n"
    "ip nat inside source list 1 interface Serial0/0/0 overload\n"
    "ip route 0.0.0.0 0.0.0.0 203.0.113.1"
)
para("La variante statique ajoute 2 à 3 routes par routeur, par exemple sur R1 :")
code(
    "ip route 172.16.20.0 255.255.255.0 172.16.255.2\n"
    "ip route 172.16.30.0 255.255.255.0 172.16.255.2\n"
    "ip route 0.0.0.0 0.0.0.0 172.16.255.2"
)
para("La variante OSPF ajoute 3 lignes par routeur, par exemple sur R1 :")
code(
    "router ospf 1\n"
    " router-id 1.1.1.1\n"
    " network 172.16.0.0 0.0.255.255 area 0"
)
para(
    "Sur R3, la commande default-information originate annonce en plus la route vers Internet "
    "aux deux autres routeurs. En nombre de lignes, les deux variantes sont proches (environ "
    "8 lignes pour le statique, 10 pour OSPF), mais le statique doit être réécrit à chaque "
    "ajout de réseau, alors qu'OSPF découvre les réseaux tout seul."
)

titre("3.7 Configuration des serveurs et des points d'accès", 2)
para(
    "Les serveurs et les équipements Wi-Fi se configurent dans l'interface graphique de Packet "
    "Tracer. SRV-INFRA a une adresse fixe (172.16.30.10) et porte deux services. Le service DHCP "
    "contient un « pool » (une réserve d'adresses) par étage : le pool LAN1 distribue les adresses "
    "172.16.10.50 et suivantes avec la passerelle 172.16.10.1, le pool LAN2 fait de même pour "
    "l'étage 2. Quand une demande arrive par le relais d'un routeur, le serveur sait de quel réseau "
    "elle vient (le routeur indique sa propre adresse dans la demande) et choisit le bon pool. Le "
    "service DNS contient deux entrées : intranet.pme.local vers 172.16.30.20 et www.internet.test "
    "vers 198.51.100.10."
)
para(
    "Les deux points d'accès salariés sont configurés avec le nom de réseau PME-Salaries, la "
    "sécurité WPA2-PSK et le chiffrement AES. Le routeur Wi-Fi invités reçoit une adresse publique "
    "fixe (203.0.113.6) côté FAI, garde son réseau interne 192.168.0.0/24 et distribue lui-même "
    "les adresses aux invités. Les laptops ont reçu une carte Wi-Fi (WPC300N) à la place de leur "
    "carte Ethernet, car un laptop Packet Tracer n'a pas de Wi-Fi par défaut."
)
titre("3.8 Difficultés rencontrées pendant la construction", 2)
puces([
    "Câblage : le câble « automatique » de Packet Tracer choisit les ports au hasard. Nous avons "
    "câblé port par port, avec des câbles droits entre équipements différents (routeur–switch, "
    "switch–PC) et croisés entre équipements de même nature (routeur–routeur, routeur–serveur).",
    "Liaison série : le câble « Serial DCE » doit être posé en cliquant d'abord sur le FAI, qui "
    "fournit l'horloge du lien (commande clock rate). Sinon, le lien ne monte pas.",
    "Modules : il faut éteindre le routeur pour ajouter un module (HWIC-2T), puis le rallumer.",
    "Wi-Fi invités : le serveur DHCP du WRT300N ne proposait qu'une seule adresse par défaut "
    "(voir section 5.6).",
    "Premières demandes DHCP qui échouent : dues à l'apprentissage ARP au démarrage ; un "
    "« ipconfig /renew » suffit.",
])

# =====================================================================
# 4. PROTOCOLE EXPÉRIMENTAL
# =====================================================================
titre("4. Mise en place des expériences")
titre("4.1 Outils et conditions", 2)
puces([
    "Cisco Packet Tracer 9.0.1, mode Realtime.",
    "Deux fichiers identiques sauf le routage : pme_statique.pkt et pme_ospf.pkt.",
    "Source des pings : PC2-1 (étage 2, 172.16.20.51). Destination : PC1-1 (étage 1, 172.16.10.52).",
    "Lien coupé : R1–R2, en désactivant le port GigabitEthernet0/1 de R1 (équivalent de la commande "
    "shutdown, et de débrancher le câble).",
    "Mesure : nombre de pings perdus, et rétablissement ou non de la communication.",
    "Avant chaque série : attente du démarrage des routeurs et, en OSPF, des voisins à l'état FULL.",
    "Le détail pas à pas est dans le fichier protocole_mesures.md du dépôt.",
])
titre("4.2 Expériences", 2)
tableau(
    ["#", "Expérience", "Ce qu'on mesure"],
    [
        ["1", "Chemin en fonctionnement normal", "Chemin (tracert) et nombre de sauts"],
        ["2", "Panne du lien R1–R2 pendant un ping", "Pings perdus, rétablissement ou non"],
        ["3", "Retour du lien pendant un ping", "Pings perdus avant le retour"],
        ["4", "Panne du routeur R2 (bonus)", "L'étage 2 reste-t-il joignable ?"],
        ["5", "Internet et Wi-Fi invités", "Accès Internet, NAT, isolation des invités"],
    ],
)
titre("4.3 Déroulé d'un essai", 2)
para(
    "Pour l'expérience 2, chaque essai se déroule ainsi. Sur PC2-1, on lance la commande "
    "« ping -n 20 172.16.10.50 », qui envoie 20 pings vers PC1-1. Après environ huit réponses, "
    "on décoche la case « Port Status » de l'interface GigabitEthernet0/1 de R1, ce qui coupe le "
    "lien R1–R2. On laisse le ping se terminer et on relève la dernière ligne : nombre de paquets "
    "envoyés, reçus et perdus. On note aussi le TTL des réponses : il diminue de 1 à chaque routeur "
    "traversé, ce qui permet de voir si le trafic a changé de chemin. On lance ensuite un tracert "
    "pour connaître le nouveau chemin, puis on rallume le lien et on attend environ une minute que "
    "le réseau revienne à son état normal avant l'essai suivant."
)
para(
    "Pour l'expérience 3, on part du lien coupé, on lance un nouveau ping de 20 paquets et on "
    "rallume le lien pendant ce ping. On relève le nombre de pings perdus et le chemin final."
)
para(
    "En statique, le résultat est identique à chaque essai (la communication ne revient jamais) : "
    "trois essais suffisent. En OSPF, où le nombre de pings perdus pouvait varier, nous avons fait "
    "dix essais pour l'expérience 2 et trois pour l'expérience 3."
)
titre("4.4 Hypothèses", 2)
puces([
    "En statique, la communication ne doit pas revenir après la panne, car aucune route n'utilise "
    "le lien de secours.",
    "En OSPF, la communication doit revenir après quelques pings perdus, par le chemin "
    "R2 → R3 → (lien lent) → R1.",
    "Quand tout fonctionne, les deux variantes prennent le même chemin, car nous avons écrit les "
    "routes statiques en choisissant les liens rapides, comme OSPF.",
])

# =====================================================================
# 5. RÉSULTATS
# =====================================================================
titre("5. Résultats")
titre("5.1 Vérification du fonctionnement", 2)
tableau(
    ["Test", "Résultat"],
    [
        ["Obtention d'une adresse par DHCP (PC des étages 1 et 2)", "OK (ex. 172.16.10.52, 172.16.20.51)"],
        ["ping intranet.pme.local (DNS + routage)", "OK"],
        ["ping www.internet.test depuis l'entreprise (NAT)", "OK"],
        ["Laptop invité → Internet (198.51.100.10)", "OK"],
        ["Laptop invité → intranet (172.16.30.20)", "Bloqué (attendu)"],
        ["Voisins OSPF sur R1", "2.2.2.2 et 3.3.3.3 à l'état FULL"],
    ],
)
para(
    "Remarque : au tout premier démarrage du réseau, la première demande DHCP d'un poste échoue "
    "parfois. Les routeurs n'ont pas encore appris les adresses MAC de leurs voisins (ARP) ; la "
    "deuxième demande réussit. C'est le même phénomène qui fait perdre le premier ping d'une série."
)
titre("5.2 Expérience 1 – Chemin en fonctionnement normal", 2)
tableau(
    ["Variante", "Trajet", "Chemin observé", "Sauts"],
    [
        ["Statique", "PC2-1 → PC1-1", "R2 → R1 → PC1-1", "3"],
        ["Statique", "PC1-1 → SRV-WEB", "R1 → R2 → R3 → SRV-WEB", "4"],
        ["OSPF", "PC2-1 → PC1-1", "R2 → R1 → PC1-1", "3"],
        ["OSPF", "PC1-1 → SRV-WEB", "R1 → R2 → R3 → SRV-WEB", "4"],
    ],
)
para(
    "En OSPF, la table de routage de R1 indique que le réseau des serveurs (172.16.30.0/24) est "
    "joint par R2 avec un coût de 3, et non par le lien direct vers R3. Le passage par R2 coûte "
    "1 + 1 (+1 pour le LAN), alors que le lien lent coûte à lui seul 10. OSPF choisit donc le "
    "chemin le plus rapide et non le plus court en nombre de sauts : c'est exactement la "
    "différence entre « plus court chemin » et « chemin le moins coûteux » vue en cours avec "
    "Dijkstra. Le routage statique prend le même chemin, mais seulement parce que nous l'avons "
    "écrit ainsi."
)
titre("5.3 Expérience 2 – Panne du lien R1–R2", 2)
tableau(
    ["Variante", "Essais", "Pings perdus (moy.)", "Min", "Max", "Rétabli"],
    [
        ["Statique"] + cellules("panne_R1R2", "statique"),
        ["OSPF"] + cellules("panne_R1R2", "ospf"),
    ],
    a_completer_cols=(1, 2, 3, 4, 5),
)
figure("panne_par_essai.png", "Figure 2 – Pings perdus après la coupure du lien R1–R2, par essai")
para(
    "En statique, dès que le lien est coupé, plus aucun ping n'aboutit jusqu'à la fin de la série : "
    "12 à 20 pings perdus selon la longueur de la série, et aucun rétablissement dans les trois "
    "essais. Le nombre de pings perdus dépend seulement du nombre de pings restant après la "
    "coupure ; ce qui compte est que la communication ne revient jamais. R2 continue d'envoyer le "
    "trafic vers R1 par le lien mort, puisque c'est la seule route qu'il connaît. Le lien de "
    "secours R1–R3 existe physiquement, mais il ne sert à rien : l'exigence R1 n'est pas respectée."
)
para(
    "En OSPF, le résultat est le même sur les dix essais : un seul ping perdu, puis la "
    "communication reprend. Les réponses qui suivent ont un TTL de 125 au lieu de 126 : le paquet "
    "traverse un routeur de plus. Le tracert effectué juste après la panne le confirme : "
    "172.16.20.1 (R2) → 172.16.255.6 (R3) → 172.16.255.9 (R1, par le lien lent) → 172.16.10.50. "
    "Le trafic contourne donc la panne par R3 et le lien de secours, exactement comme prévu."
)
para(
    "Le journal de R1 montre le mécanisme. Dès que le port est coupé, R1 affiche "
    "« Nbr 2.2.2.2 … from FULL to DOWN, Neighbor Down: Interface down » : il sait immédiatement "
    "qu'il a perdu son voisin R2, parce que l'interface elle-même est tombée. Il prévient les "
    "autres routeurs (R3), et chacun relance Dijkstra sur la nouvelle carte du réseau, où le lien "
    "R1–R2 n'existe plus. Le seul chemin restant entre l'étage 1 et l'étage 2 passe par R3. "
    "Le ping perdu correspond au court instant pendant lequel les tables de routage sont mises à jour."
)
para(
    "Il faut nuancer ce résultat. Dans notre expérience, la panne est détectée instantanément "
    "parce que le port du routeur passe à l'état « down ». Si la panne était invisible pour les "
    "routeurs (par exemple un switch intermédiaire qui tombe en laissant les ports allumés), OSPF "
    "devrait attendre l'expiration du délai « dead interval » (40 secondes par défaut) avant de "
    "déclarer le voisin mort, et beaucoup plus de pings seraient perdus."
)
titre("5.4 Expérience 3 – Retour du lien", 2)
tableau(
    ["Variante", "Essais", "Pings perdus (moy.)", "Min", "Max", "Rétabli"],
    [
        ["Statique"] + cellules("retour_lien", "statique"),
        ["OSPF"] + cellules("retour_lien", "ospf"),
    ],
    a_completer_cols=(1, 2, 3, 4, 5),
)
figure("retour_par_essai.png", "Figure 3 – Pings perdus pendant le retour du lien, par essai")
para(
    "En statique, la communication revient immédiatement après le rallumage du lien : les seuls "
    "pings perdus (4) sont ceux envoyés pendant que le lien était encore coupé. C'est logique : "
    "la route écrite à la main n'a jamais été supprimée, elle redevient utilisable dès que "
    "l'interface remonte."
)
para(
    "En OSPF, aucun ping n'est perdu pendant le retour du lien (0 sur les trois essais). Ce chiffre "
    "n'est pas directement comparable à celui du statique : en OSPF, pendant que le lien était "
    "coupé, le trafic passait déjà par le chemin de secours, donc il n'y avait rien à « rattraper »."
)
para(
    "On observe aussi que le trafic ne revient pas tout de suite sur le chemin rapide : pendant "
    "les 20 pings qui suivent le rallumage du lien, le TTL reste à 125, donc le trafic passe "
    "encore par R3. R1 et R2 doivent d'abord se redécouvrir (messages « hello ») et échanger leurs "
    "informations avant que le voisinage revienne à l'état FULL. Ce n'est qu'ensuite que Dijkstra "
    "retrouve le chemin le moins coûteux. Un tracert lancé un peu plus tard montre de nouveau "
    "le chemin direct R2 → R1. Lors de l'essai 8 de l'expérience 2, ce basculement s'est même "
    "produit pendant un ping, sans aucune perte (TTL passant de 125 à 126). Le retour au chemin "
    "normal est donc plus lent que la réaction à la panne, mais il est sans danger, puisque le "
    "chemin de secours continue de fonctionner pendant ce temps."
)
figure("moyennes.png", "Figure 4 – Moyenne des pings perdus par expérience et par variante")
titre("5.5 Expérience 4 – Panne du routeur R2", 2)
para(
    "Cette expérience n'a pas été mesurée dans Packet Tracer, car son résultat découle directement "
    "de la topologie. Tous les postes de l'étage 2 ont R2 comme passerelle unique : si R2 s'arrête, "
    "ils ne peuvent plus sortir de leur réseau local, quel que soit le protocole de routage. OSPF "
    "permettrait seulement aux étages 1 et RDC de continuer à communiquer entre eux par le lien "
    "R1–R3. R2 est donc un point de défaillance unique pour l'étage 2, comme R1 pour l'étage 1 et "
    "R3 pour les serveurs et Internet. C'est une limite de notre conception (voir section 7.2)."
)
titre("5.6 Expérience 5 – Internet et Wi-Fi invités", 2)
para(
    "Depuis le réseau de l'entreprise, www.internet.test répond : le paquet quitte R3 avec "
    "l'adresse publique 203.0.113.2 grâce au NAT. Le laptop invité obtient l'adresse "
    "192.168.0.101 du routeur Wi-Fi, joint Internet (198.51.100.10), mais ne joint pas "
    "l'intranet (172.16.30.20) : l'isolation fonctionne."
)
para(
    "Nous avons rencontré un problème de configuration instructif : par défaut, le serveur DHCP "
    "du WRT300N dans Packet Tracer 9 ne propose qu'une seule adresse (192.168.0.5). Le laptop "
    "invité affichait « DHCP request failed ». Nous avons élargi la plage (à partir de .100, "
    "50 clients) et ajouté le DNS public."
)

titre("5.7 Synthèse des résultats", 2)
tableau(
    ["Expérience", "Statique", "OSPF"],
    [
        ["1. Chemin normal", "R2 → R1 (3 sauts)", "R2 → R1 (3 sauts)"],
        ["2. Panne du lien R1–R2", "12 à 20 pings perdus, jamais rétabli (0/3)", "1 ping perdu, rétabli (10/10)"],
        ["2. Chemin après la panne", "Aucun", "R2 → R3 → R1 (lien lent), 4 sauts"],
        ["3. Retour du lien", "4 pings perdus avant le retour, puis rétabli", "0 perdu, retour au chemin rapide après quelques secondes"],
        ["4. Panne de R2", "Étage 2 isolé", "Étage 2 isolé"],
        ["5. Internet / invités", "OK / invités isolés", "OK / invités isolés"],
    ],
)
para(
    "En résumé : les deux variantes se comportent de la même façon tant que tout fonctionne et "
    "quand un routeur entier tombe. La seule différence, mais elle est décisive, concerne la panne "
    "d'un lien : le routage statique laisse un étage coupé, OSPF le reconnecte presque sans perte."
)

# =====================================================================
# 6. DISCUSSION
# =====================================================================
titre("6. Discussion")
titre("6.1 Statique ou OSPF ?", 2)
para(
    "Quand tout fonctionne, les deux variantes sont équivalentes : même chemin, même délai. La "
    "différence apparaît en cas de panne. Le routage statique ne s'adapte pas : la redondance "
    "physique (le triangle) ne sert à rien si personne n'a écrit de route de secours. OSPF, au "
    "contraire, utilise automatiquement le lien de secours et respecte l'exigence R1."
)
para(
    "On pourrait améliorer le statique avec des « routes flottantes » (une seconde route vers le "
    "même réseau avec une distance administrative plus grande, qui ne sert qu'en cas de panne). "
    "Cela ajoute des lignes de configuration sur chaque routeur et devient vite difficile à "
    "maintenir quand le réseau grandit. Pour une PME qui veut un réseau qui se répare seul, "
    "OSPF est donc le choix le plus adapté, pour un surcoût de configuration très faible."
)
titre("6.2 Comparaison sur d'autres critères", 2)
tableau(
    ["Critère", "Statique", "OSPF"],
    [
        ["Lignes de configuration (3 routeurs)", "8 routes", "10 lignes"],
        ["Réaction à la panne d'un lien", "Aucune : étage isolé", "Détour automatique, 1 ping perdu"],
        ["Retour du lien", "Immédiat (route inchangée)", "Après reformation du voisinage, sans perte"],
        ["Ajout d'un nouveau réseau", "Une route à écrire sur chaque routeur", "Rien à faire si l'adresse est dans 172.16.0.0/16"],
        ["Trafic entre routeurs", "Aucun", "Petits messages « hello » réguliers"],
        ["Choix du chemin", "Celui écrit par l'administrateur", "Le moins coûteux selon la bande passante"],
        ["Risque d'erreur humaine", "Élevé (une route oubliée suffit)", "Faible"],
    ],
)
para(
    "Le routage statique garde un avantage : il est totalement prévisible et ne consomme aucune "
    "ressource. Dans un réseau sans aucune redondance (une seule route possible), il est "
    "parfaitement adapté. Mais dès qu'on ajoute un chemin de secours pour la fiabilité, comme "
    "notre triangle, un protocole dynamique devient nécessaire pour en profiter."
)
titre("6.3 Lien avec le cours", 2)
para(
    "Nos résultats illustrent plusieurs notions du cours. Le calcul des chemins d'OSPF est une "
    "application directe de Dijkstra : le graphe a pour sommets les routeurs et pour poids les "
    "coûts des liens ; après la panne, l'arête R1–R2 disparaît et le nouvel arbre des plus courts "
    "chemins passe par R3. Le choix du lien rapide plutôt que du lien direct montre que « plus "
    "court en nombre de sauts » et « moins coûteux » ne sont pas la même chose. L'adressage "
    "(découpage en /24 et /30, calcul réseau = adresse ET masque) et la logique de la table de "
    "routage (route connectée, route apprise, route par défaut) correspondent aussi au cours sur "
    "TCP/IP."
)
titre("6.4 Résultats inattendus", 2)
puces([
    "Premier ping perdu et première demande DHCP qui échoue : dus à l'apprentissage des adresses "
    "MAC (ARP) au démarrage, pas à un défaut de configuration.",
    "Les deux AP salariés ont le même nom de réseau : un laptop peut s'associer à l'AP de l'autre "
    "étage et recevoir une adresse de cet étage. Ce n'est pas une erreur, c'est le comportement "
    "normal d'un Wi-Fi d'entreprise (itinérance).",
    "Les pings perdus durent plus longtemps qu'une seconde chacun : dans Packet Tracer, un ping "
    "sans réponse attend un délai avant d'être déclaré perdu. Nous comptons donc les pings "
    "perdus plutôt que de convertir en secondes.",
])

# =====================================================================
# 7. CONCLUSION, LIMITES, PERSPECTIVES
# =====================================================================
titre("7. Conclusion, limites et perspectives")
titre("7.1 Conclusion", 2)
para(
    "Nous avons conçu et construit le réseau d'une PME de trois niveaux qui respecte le cahier des "
    "charges : sous-réseaux par étage, DHCP, DNS, accès Internet par NAT, Wi-Fi salariés et Wi-Fi "
    "invités isolé. La comparaison entre routage statique et OSPF montre que la redondance "
    "physique n'a de valeur que si le routage sait l'utiliser : en statique, la coupure d'un seul "
    "lien isole durablement un étage (aucun rétablissement sur trois essais), alors qu'OSPF "
    "rétablit la communication tout seul en ne perdant qu'un seul ping (dix essais sur dix). "
    "Pour un surcoût de configuration minime (trois lignes par routeur), OSPF est donc le choix "
    "que nous recommandons pour cette entreprise."
)
titre("7.2 Limites", 2)
puces([
    "Simulation : le temps de Packet Tracer n'est pas parfaitement réel ; les durées sont "
    "approximatives et ce sont surtout les écarts entre variantes qui comptent.",
    "Lien lent déclaré : bandwidth 10000 change le choix d'OSPF mais pas la vitesse réelle du "
    "câble dans la simulation.",
    "Point de défaillance unique : chaque étage dépend d'un seul routeur, et toute l'entreprise "
    "dépend de R3 pour Internet et les serveurs.",
    "DNS simplifié : Packet Tracer ne sait pas relayer une requête DNS vers le DNS du FAI ; "
    "l'entrée du site Internet a été ajoutée à la main dans le DNS interne.",
    "Nombre d'essais limité par le temps de manipulation dans Packet Tracer.",
])
titre("7.3 Perspectives", 2)
puces([
    "Ajouter des routes statiques flottantes pour comparer une baseline « améliorée » à OSPF.",
    "Comparer avec RIP (Bellman-Ford), qui choisirait le lien lent car il compte les sauts.",
    "Utiliser des VLAN pour séparer les services dans un même étage.",
    "Filtrer les accès avec des ACL (par exemple, isoler les invités à l'intérieur du réseau).",
    "Supprimer les points de défaillance uniques avec un second routeur par étage (HSRP).",
])

# =====================================================================
# ANNEXES
# =====================================================================
titre("7.4 Répartition du travail", 2)
para(
    "[à compléter : qui a fait quoi – conception, construction dans Packet Tracer, mesures, "
    "rédaction, présentation]",
    a_completer=True,
)

titre("Annexe A – Configuration de base de R3")
para("Configuration complète du routeur de bordure (fichier configs/1_base/R3.txt, commentaires retirés) :")
code(
    "hostname R3\n"
    "no ip domain-lookup\n"
    "interface GigabitEthernet0/0\n"
    " description LAN RDC - Serveurs\n"
    " ip address 172.16.30.1 255.255.255.0\n"
    " ip nat inside\n"
    " no shutdown\n"
    "interface GigabitEthernet0/1\n"
    " description Lien vers R2\n"
    " ip address 172.16.255.6 255.255.255.252\n"
    " ip nat inside\n"
    " no shutdown\n"
    "interface GigabitEthernet0/2\n"
    " description Lien lent vers R1 (secours)\n"
    " ip address 172.16.255.10 255.255.255.252\n"
    " bandwidth 10000\n"
    " ip nat inside\n"
    " no shutdown\n"
    "interface Serial0/0/0\n"
    " description WAN vers FAI\n"
    " ip address 203.0.113.2 255.255.255.252\n"
    " ip nat outside\n"
    " no shutdown\n"
    "access-list 1 permit 172.16.0.0 0.0.255.255\n"
    "ip nat inside source list 1 interface Serial0/0/0 overload\n"
    "ip route 0.0.0.0 0.0.0.0 203.0.113.1"
)
titre("Annexe B – Extrait du journal de R1 pendant une panne (OSPF)")
code(
    "%LINK-5-CHANGED: Interface GigabitEthernet0/1, changed state to administratively down\n"
    "%LINEPROTO-5-UPDOWN: Line protocol on Interface GigabitEthernet0/1, changed state to down\n"
    "%OSPF-5-ADJCHG: Process 1, Nbr 2.2.2.2 on GigabitEthernet0/1 from FULL to DOWN,\n"
    "    Neighbor Down: Interface down or detached\n"
    "%LINK-5-CHANGED: Interface GigabitEthernet0/1, changed state to up\n"
    "%LINEPROTO-5-UPDOWN: Line protocol on Interface GigabitEthernet0/1, changed state to up\n"
    "%OSPF-5-ADJCHG: Process 1, Nbr 2.2.2.2 on GigabitEthernet0/1 from LOADING to FULL, Loading Done"
)
para(
    "On y lit les trois étapes : le port est coupé, OSPF déclare immédiatement le voisin R2 perdu "
    "(DOWN), puis, après le rallumage, le voisinage se reforme (FULL)."
)

titre("Annexe C – Contenu du dépôt")
puces([
    "pme_base.pkt, pme_statique.pkt, pme_ospf.pkt : fichiers Packet Tracer.",
    "configs/ : configurations des routeurs et README (construction pas à pas).",
    "protocole_mesures.md : protocole de mesure détaillé.",
    "resultats/mesures.csv : mesures brutes ; resultats/figures/ : graphiques.",
    "scripts/graphiques.py : génère les graphiques à partir du CSV ; scripts/rapport.py : génère ce rapport.",
])

cp = doc.core_properties
cp.author = ""
cp.last_modified_by = ""
cp.comments = ""
cp.title = "Conception et évaluation du réseau d'une petite entreprise"
doc.save(SORTIE)

# compte de mots approximatif
mots = sum(len(p.text.split()) for p in doc.paragraphs)
for t in doc.tables:
    for row in t.rows:
        for c in row.cells:
            mots += len(c.text.split())
print(f"Rapport enregistré : {SORTIE} (~{mots} mots)")
