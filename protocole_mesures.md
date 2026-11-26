# Protocole de mesure – Projet final (sujet 15)

**Question étudiée :** routage statique (baseline) ou OSPF, lequel convient le mieux à notre réseau de PME, en fonctionnement normal et en cas de panne ?

**Fichiers utilisés :** `pme_statique.pkt` et `pme_ospf.pkt`, dans le dossier `Projet final`.

> **Mise à jour après les premières mesures (statique, 25/11) :**
> - On envoie les pings **depuis PC2-1 vers PC1-1** (même lien R1–R2 traversé). C'est plus pratique : on garde la fenêtre de PC2-1 ouverte à gauche et celle de R1 à droite (case « Top » cochée).
> - Pour couper le lien, on utilise R1 > onglet **Config** > **GigabitEthernet0/1** > case **Port Status**. Décocher revient à `shutdown`, cocher à `no shutdown`.
> - Un ping sans réponse met environ 4 secondes à s'afficher dans Packet Tracer. On compte donc les **pings perdus**, sans les convertir en secondes.
> - En statique, le résultat est toujours le même (pas de rétablissement) : **3 essais suffisent**. En OSPF, on garde **10 essais**.
> - Utiliser `ping -n 20` (ou 30) : 20 pings suffisent largement.

---

## Avant chaque expérience (à faire à chaque ouverture d'un fichier)

1. Ouvrir le fichier dans Packet Tracer et rester en mode **Realtime** (en bas à droite).
2. Attendre **1 minute**, le temps que les routeurs démarrent.
3. **En OSPF seulement :** sur R1, onglet CLI, taper `show ip ospf neighbor`. Il faut 2 voisins en `FULL`, sinon attendre encore.
4. Sur **PC1-1** et **PC2-1** : *Desktop > Command Prompt*, taper `ipconfig /renew`. Si la réponse est « DHCP request failed », recommencer une fois.
5. Noter l'adresse IP de PC2-1, normalement **172.16.20.50**. C'est la destination de toutes les mesures.

**Ce qui reste identique dans toutes les expériences :** source PC1-1, destination PC2-1, lien coupé R1–R2, et même manière de le couper.

---

## Expérience 1 – Chemin en fonctionnement normal

**But :** voir par où passe le trafic quand tout marche.

1. Sur PC1-1 : `tracert 172.16.20.50`
2. Noter la liste des adresses traversées.
3. Faire de même vers les serveurs : `tracert 172.16.30.20`

**Une seule mesure suffit :** le chemin ne varie pas d'un essai à l'autre.

| Fichier | Chemin vers PC2-1 | Nb de sauts | Chemin vers SRV-WEB | Nb de sauts |
|---|---|---|---|---|
| Statique | | | | |
| OSPF | | | | |

**Attendu :** les deux passent par R2 (172.16.255.2).

---

## Expérience 2 – Panne du lien R1–R2

**But :** mesurer combien de temps la communication est coupée.

**Comment on coupe le lien :** on éteint le port de R1. L'effet est le même que débrancher le câble, et on le rallume plus facilement. Sur R1, onglet CLI :
```
enable
configure terminal
interface GigabitEthernet0/1
shutdown
```
Pour le rallumer (expérience 3) : même chose avec `no shutdown` à la place de `shutdown`.

**Déroulé d'un essai :**
1. Sur PC1-1, lancer `ping -n 60 172.16.20.50`. Cela envoie 60 pings, à peu près 1 par seconde.
2. Après environ 10 réponses, aller sur R1 et taper `shutdown` (voir ci-dessus).
3. Laisser le ping se terminer.
4. Noter les chiffres de la dernière ligne : *Sent*, *Received*, *Lost*.
5. Sur PC1-1 : `tracert 172.16.20.50`, et noter le nouveau chemin.
6. Remettre le lien (`no shutdown`) et attendre **1 minute** avant l'essai suivant.

**Mesures :**
- **Pings perdus** = *Lost*
- **Temps de coupure** ≈ pings perdus × 1 seconde
- Si le ping ne revient jamais avant la fin, noter « pas de rétablissement »

**Répétitions :** 10 essais par fichier.

| Essai | Statique : pings perdus | Statique : rétabli ? | OSPF : pings perdus | OSPF : rétabli ? |
|---|---|---|---|---|
| 1 | | | | |
| 2 | | | | |
| 3 | | | | |
| 4 | | | | |
| 5 | | | | |
| 6 | | | | |
| 7 | | | | |
| 8 | | | | |
| 9 | | | | |
| 10 | | | | |
| **Moyenne** | | | | |
| **Min / Max** | | | | |

| Fichier | Chemin après la panne (tracert) |
|---|---|
| Statique | |
| OSPF | |

**Attendu :**
- **Statique :** le trafic ne revient pas, puisqu'aucune route ne passe par le lien de secours.
- **OSPF :** le trafic revient après quelques pings perdus, en passant par R1 → R3 (lien lent) → R2.

---

## Expérience 3 – Retour du lien

**But :** vérifier que le réseau revient au chemin normal une fois le lien réparé.

1. Lien coupé, lancer `ping -n 60 172.16.20.50` sur PC1-1.
2. Après environ 10 réponses (ou 10 échecs en statique), taper `no shutdown` sur R1.
3. Noter les pings perdus, puis faire un `tracert 172.16.20.50`.

**Répétitions :** 5 essais par fichier.

| Essai | Statique : pings perdus | Statique : chemin final | OSPF : pings perdus | OSPF : chemin final |
|---|---|---|---|---|
| 1 | | | | |
| 2 | | | | |
| 3 | | | | |
| 4 | | | | |
| 5 | | | | |

**Attendu :** les deux reviennent par R2. En statique, la communication revient aussi, puisque la route écrite à la main redevient utilisable.

---

## Expérience 4 – Panne d'un routeur entier (bonus)

**But :** montrer la limite de notre design.

1. Lancer `ping -n 30 172.16.20.50` sur PC1-1.
2. Éteindre **R2** : onglet *Physical*, cliquer sur l'interrupteur.
3. Noter si le ping revient.

| Fichier | Le ping revient ? | Pourquoi |
|---|---|---|
| Statique | | |
| OSPF | | |

**Attendu :** non, dans les deux cas. Tout l'étage 2 passe par R2, c'est un **point de défaillance unique**. À mettre dans les limites du rapport.

Rallumer R2 ensuite et attendre 1 minute.

---

## Expérience 5 – Accès Internet et Wi-Fi invités

**But :** vérifier le NAT et l'isolation des invités. Un seul fichier suffit (par exemple OSPF).

| Test | Commande | Attendu | Résultat |
|---|---|---|---|
| PC1-1 → Internet | `ping www.internet.test` | Répond | |
| Traduction NAT | Sur R3 : `show ip nat translations` | 172.16.10.x traduit en 203.0.113.2 | |
| Laptop-Invite → Internet | `ping 198.51.100.10` | Répond | |
| Laptop-Invite → intranet | `ping 172.16.30.20` | **Ne répond pas** | |
| PC1-1 → Laptop-Invite | `ping 192.168.0.101` | **Ne répond pas** | |

---

## Limites à signaler dans le rapport

- **Le temps n'est pas exact.** Le temps de Packet Tracer n'est pas parfaitement réel, donc les temps de coupure sont **approximatifs**. On compare surtout le statique et OSPF entre eux.
- **Le lien lent n'est lent que sur le papier.** `bandwidth 10000` change le choix d'OSPF, mais le câble reste Gigabit : le RTT ne sera pas plus long par ce lien.
- **Les premiers pings perdus sont normaux** au début d'un test, le temps que les routeurs apprennent les adresses MAC (ARP). Ne pas les compter comme une panne.
