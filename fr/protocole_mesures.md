# Protocole de mesure – Projet final (sujet 15)

**Question étudiée :** routage statique (baseline) ou OSPF, lequel convient le mieux à notre réseau de PME, en fonctionnement normal et en cas de panne ?

**Fichiers utilisés :** `pme_statique.pkt` et `pme_ospf.pkt`. Les deux fichiers sont identiques, sauf pour le routage.

**Résultats bruts :** `resultats/mesures.csv` (pings perdus) et `resultats/chemins.csv` (chemins tracert). Les graphiques sont créés à partir de ces fichiers par `graphique.py`, à la racine du dépôt.

---

## Avant chaque expérience (à faire à chaque ouverture d'un fichier)

1. Ouvrir le fichier dans Packet Tracer et rester en mode **Realtime** (en bas à droite).
2. Attendre **1 minute**, le temps que les routeurs démarrent.
3. **En OSPF seulement :** sur R1, onglet CLI, taper `show ip ospf neighbor`. Il faut 2 voisins en `FULL`, sinon attendre encore.
4. Sur **PC1-1** et **PC2-1** : *Desktop > Command Prompt*, taper `ipconfig /renew`. Si la réponse est « DHCP request failed », recommencer une fois (la première demande peut échouer pendant que les routeurs apprennent les adresses MAC de leurs voisins).
5. Noter l'adresse IP de PC1-1 (`ipconfig`). Elle est donnée par DHCP : dans nos mesures, c'était **172.16.10.50** dans le fichier OSPF et 172.16.10.52 dans le fichier statique. C'est la destination de tous les pings ci-dessous.

**Ce qui reste identique dans toutes les expériences :** source PC2-1 (étage 2), destination PC1-1 (étage 1), lien coupé R1–R2, et même manière de le couper.

---

## Expérience 1 – Chemin en fonctionnement normal

**But :** voir par où passe le trafic quand tout marche.

1. Sur PC2-1 : `tracert <adresse de PC1-1>`
2. Sur PC1-1 : `tracert 172.16.30.20` (vers SRV-WEB)
3. **En OSPF seulement :** sur R1, `show ip route` et regarder la ligne de 172.16.30.0/24.

**Une seule mesure suffit :** le chemin ne varie pas d'un essai à l'autre.

| Fichier | PC2-1 → PC1-1 | Sauts | PC1-1 → SRV-WEB | Sauts |
|---|---|---|---|---|
| Statique | R2 → R1 → PC1-1 | 3 | R1 → R2 → R3 → SRV-WEB | 4 |
| OSPF | R2 → R1 → PC1-1 | 3 | R1 → R2 → R3 → SRV-WEB | 4 |

En OSPF, la table de routage de R1 joint 172.16.30.0/24 par R2 avec un coût de 3, et non par le lien lent vers R3.

---

## Expérience 2 – Panne du lien R1–R2

**But :** voir si la communication revient après la coupure du lien, et combien de pings sont perdus.

**Comment couper le lien :** cliquer sur R1 > onglet *Config* > *GigabitEthernet0/1*, et décocher **Port Status**. L'effet est le même que la commande `shutdown` ou que débrancher le câble, et on le rétablit en un clic.

**Déroulement d'un essai :**
1. Sur PC2-1, lancer `ping -n 20 <adresse de PC1-1>` (20 pings, environ un par seconde).
2. Après environ 8 réponses, décocher *Port Status* sur GigabitEthernet0/1 de R1.
3. Laisser le ping finir et noter la dernière ligne : *Sent*, *Received*, *Lost*.
4. Noter le TTL des réponses après la coupure (126 = chemin direct, 125 = un routeur de plus).
5. Sur PC2-1 : `tracert <adresse de PC1-1>`, et noter le nouveau chemin.
6. Recocher *Port Status* et attendre environ **1 minute** avant l'essai suivant.

**Répétitions :** 3 essais en statique (le résultat est identique à chaque fois : la communication ne revient jamais), 10 essais en OSPF. Le premier essai statique a utilisé `ping -n 30`.

| Variante | Essais | Pings perdus (moy.) | Min | Max | Rétabli |
|---|---|---|---|---|---|
| Statique | 3 | 14,7 | 12 | 20 | 0/3 |
| OSPF | 10 | 1,0 | 1 | 1 | 10/10 |

Chemin après la panne (OSPF) : 172.16.20.1 (R2) → 172.16.255.6 (R3) → 172.16.255.9 (R1, lien lent) → PC1-1. Le TTL passe de 126 à 125.
Statique : aucun chemin, R2 continue d'envoyer vers R1 par le lien mort.

---

## Expérience 3 – Retour du lien

**But :** vérifier ce qui se passe quand le lien revient.

1. Lien coupé, lancer `ping -n 20 <adresse de PC1-1>` sur PC2-1.
2. Pendant le ping, recocher *Port Status* sur GigabitEthernet0/1 de R1.
3. Noter les pings perdus et le TTL, puis lancer `tracert <adresse de PC1-1>` un peu plus tard.

**Répétitions :** 2 essais en statique, 3 en OSPF.

| Variante | Essais | Pings perdus (moy.) | Rétabli |
|---|---|---|---|
| Statique | 2 | 4,0 | 2/2 |
| OSPF | 3 | 0,0 | 3/3 |

Statique : les 4 pings perdus sont ceux envoyés pendant que le lien était encore coupé. OSPF : le trafic passait déjà par le chemin de secours, donc rien n'est perdu ; il revient sur le chemin direct R2 → R1 une fois l'adjacence OSPF entre R1 et R2 de nouveau en FULL.

---

## Expérience 4 – Panne d'un routeur entier (non mesurée)

**But :** montrer la limite de notre conception.

Ce cas n'a pas été mesuré, car le résultat découle de la topologie : tous les postes de l'étage 2 ont R2 comme seule passerelle. Si R2 est éteint (onglet *Physical*, interrupteur), l'étage 2 est isolé, en statique comme en OSPF. R2 est un **point de défaillance unique** pour l'étage 2.

---

## Expérience 5 – Accès Internet et Wi-Fi invités

**But :** vérifier le NAT et l'isolation des invités. Un seul fichier suffit (par exemple OSPF).

| Test | Commande | Attendu | Résultat |
|---|---|---|---|
| PC1-1 → Internet | `ping www.internet.test` | Répond | OK |
| Traduction NAT | Sur R3 : `show ip nat translations` | 172.16.x.x traduit en 203.0.113.2 | OK |
| Laptop-Invite → Internet | `ping 198.51.100.10` | Répond | OK |
| Laptop-Invite → intranet | `ping 172.16.30.20` | **Pas de réponse** | Bloqué (attendu) |
