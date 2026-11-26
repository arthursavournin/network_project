# Configs du réseau PME (Packet Tracer)

```
Projet final/
├── pme_base.pkt       réseau complet, SANS routage entre étages
├── pme_statique.pkt   base + routage statique (baseline)
├── pme_ospf.pkt       base + OSPF (Dijkstra)
└── configs/
    ├── 1_base/        config commune (adresses, DHCP relais, NAT)
    │   ├── R1.txt  R2.txt  R3.txt  FAI.txt
    └── 2_routage/     une variante de routage à ajouter par-dessus
        ├── statique.txt   (utilisé)
        └── ospf.txt       (utilisé)
```

**Choix retenu : statique (baseline) + OSPF.**

Les fichiers se collent tels quels dans l'onglet **CLI** de chaque routeur. Les lignes qui commencent par `!` sont des commentaires, IOS les ignore.

## 1. Construire la topologie

**Matériel :** 4 routeurs 2911 (R1, R2, R3, FAI), 3 switchs 2960 (SW1, SW2, SW3), 3 serveurs (SRV-INFRA, SRV-WEB, SRV-INTERNET), 2 AccessPoint-PT (AP-1, AP-2), 1 WRT300N (Wi-Fi invités), des PC et des laptops.

Avant de câbler, **ajoutez un module HWIC-2T sur R3 et sur le FAI** (onglet Physical : éteindre, glisser le module dans le 1er slot HWIC, rallumer).

**Câblage.** N'utilisez pas le câble « automatique » : il choisit les ports au hasard et les configs ne correspondraient plus.

| De | Vers | Câble |
|---|---|---|
| R1 G0/0 | SW1 G0/1 | droit |
| R1 G0/1 | R2 G0/1 | croisé |
| R1 G0/2 | R3 G0/2 | croisé (lien « lent ») |
| R2 G0/0 | SW2 G0/1 | droit |
| R2 G0/2 | R3 G0/1 | croisé |
| R3 G0/0 | SW3 G0/1 | droit |
| **FAI** S0/0/0 | R3 S0/0/0 | **Serial DCE, en cliquant d'abord sur le FAI** |
| FAI G0/0 | SRV-INTERNET Fa0 | croisé |
| FAI G0/1 | WRT300N port *Internet* | croisé |
| SW1 / SW2 Fa0/x | PC, AP-1 / AP-2 | droit |
| SW3 Fa0/1, Fa0/2 | SRV-INFRA, SRV-WEB | droit |

## 2. Appliquer la config de base
Collez `1_base/R1.txt` dans R1, puis faites de même pour R2, R3 et le FAI. Configurez ensuite les autres équipements (section 5). Enregistrez sous **`pme_base.pkt`**.

## 3. Créer les variantes
Faites **2 copies** de `pme_base.pkt` (c'est déjà fait : les fichiers sont dans le dossier) :

| Fichier | À coller en plus |
|---|---|
| `pme_statique.pkt` | `2_routage/statique.txt` |
| `pme_ospf.pkt` | `2_routage/ospf.txt` |

**Pourquoi des fichiers séparés et pas un seul où on change de protocole ?** Quand un routeur connaît une même destination par plusieurs sources, il fait confiance à la source qui a la plus petite **distance administrative** : statique = 1, OSPF = 110. Une route statique oubliée prendrait donc le dessus sur OSPF sans prévenir, et fausserait les mesures.

## 4. Vérifier

| Commande (sur un routeur) | Ce qu'on doit voir |
|---|---|
| `show ip interface brief` | Toutes les interfaces utilisées en `up / up` |
| `show ip route` | `C` = directement connecté, `S` = statique, `O` = OSPF, `*` = route par défaut |
| `show ip protocols` | Le protocole actif et les réseaux annoncés |
| `show ip ospf neighbor` | (OSPF) R1, R2 et R3 voisins deux à deux, état `FULL` |
| `show ip nat translations` (R3) | Les adresses 172.16.x.x traduites en 203.0.113.2, après un ping vers Internet |
| `show controllers Serial0/0/0` (FAI) | `DCE` (c'est lui qui donne l'horloge) |

**Résultat attendu de `tracert 172.16.30.20` depuis un PC de l'étage 1 :**

| Variante | Chemin | Pourquoi |
|---|---|---|
| Statique | R1 → R2 → R3 | C'est le chemin écrit à la main |
| OSPF | R1 → R2 → R3 | Coût 1 + 1 = 2 < 10 |

Les deux donnent `172.16.10.1 → 172.16.255.2 → 172.16.255.6 → 172.16.30.20` (vérifié le 25/11). La différence apparaît **en cas de panne** du lien R1–R2 : l'OSPF rebascule sur le lien lent, le statique reste coupé.

**Résultats des tests faits dans Packet Tracer (25/11) :**

| Test | pme_statique | pme_ospf |
|---|---|---|
| `show ip ospf neighbor` sur R1 | — | 2.2.2.2 et 3.3.3.3 en `FULL` |
| `ipconfig /renew` sur un PC de l'étage 1 | ✅ 172.16.10.5x | ✅ 172.16.10.50 |
| `ping intranet.pme.local` | ✅ | — (non refait) |
| `ping www.internet.test` | ✅ | ✅ |
| Laptop-Invite → `ping 198.51.100.10` | ✅ | — |
| Laptop-Invite → `ping 172.16.30.20` | ❌ bloqué (voulu) | — |

**Si un PC affiche une adresse en 169.254.x.x** (pas de DHCP) : ouvrez son *Command Prompt* et tapez `ipconfig /renew`. Au tout premier démarrage, la demande DHCP échoue parfois parce que les routeurs n'ont pas encore appris les adresses MAC de leurs voisins (ARP) ; le deuxième essai fonctionne.

**Laptops salariés** : les deux AP ont le même SSID, donc chaque laptop s'associe à l'AP de son choix (comme une vraie itinérance Wi-Fi). Selon le chargement, Laptop-Salarie-1 peut se retrouver sur AP-2 ; il reçoit alors une adresse de l'étage 2. Ce n'est pas une erreur.

## 5. Autres équipements (configurés dans l'interface graphique)

**SRV-INFRA** : 172.16.30.10 /24, passerelle 172.16.30.1, DNS 172.16.30.10
- *Services > DHCP* :
  - Pool `LAN1` : passerelle 172.16.10.1, DNS 172.16.30.10, début 172.16.10.50, masque 255.255.255.0, 200 utilisateurs max.
  - Pool `LAN2` : idem avec 172.16.20.1 et 172.16.20.50.
  - Le `serverPool` par défaut ne peut pas être supprimé. Mettez son début à 172.16.30.50 : personne ne l'utilisera.
- *Services > DNS* (On) : `intranet.pme.local` → 172.16.30.20 et `www.internet.test` → 198.51.100.10. La seconde entrée est une simplification : Packet Tracer ne sait pas relayer une question DNS vers le DNS du FAI.

**SRV-WEB** : 172.16.30.20 /24, passerelle 172.16.30.1, DNS 172.16.30.10, HTTP activé (page « Intranet PME »).

**SRV-INTERNET** : 198.51.100.10 /24, passerelle 198.51.100.1, DNS 198.51.100.10, HTTP + DNS activés (`www.internet.test` → 198.51.100.10).

**PC filaires** : *Desktop > IP Configuration > DHCP*.

**AP-1, AP-2** (Wi-Fi salariés) : *Config > Port 1* : SSID `PME-Salaries`, WPA2-PSK, mot de passe d'au moins 8 caractères. Ils n'ont pas besoin d'adresse IP : ce sont des ponts.

**WRT300N** (Wi-Fi invités), onglet *GUI* :
- *Internet Setup* : Static IP 203.0.113.6, masque 255.255.255.252, passerelle 203.0.113.5, DNS 198.51.100.10.
- *Network Setup* : on garde 192.168.0.1 et le DHCP activé. **Attention** : par défaut Packet Tracer 9 ne propose qu'**un seul** client (192.168.0.5). Il faut régler *Start IP* = 100, *Maximum number of Users* = 50, *Static DNS 1* = 198.51.100.10, puis cliquer **Save Settings** en bas de la page (onglet *GUI*).
- *Wireless* : SSID `PME-Invites`, WPA2 Personal, un **autre** mot de passe.

**Laptops** : éteindre, remplacer la carte réseau par une **WPC300N**, rallumer. Ensuite, *Config > Wireless0* : SSID + WPA2-PSK + mot de passe, IP en DHCP.

**Clés Wi-Fi utilisées dans `pme_base.pkt`** (valeurs de test, uniquement pour la simulation) :

| SSID | Sécurité | Clé |
|---|---|---|
| `PME-Salaries` (AP-1, AP-2) | WPA2-PSK / AES | `salaries2026` |
| `PME-Invites` (WRT300N « WIFI-INVITES ») | WPA2-PSK / AES | `invites2026` |

## Limite à connaître
`bandwidth 10000` **déclare** 10 Mb/s aux protocoles de routage, mais physiquement le câble reste un lien Gigabit dans Packet Tracer. Le choix du chemin par OSPF change, mais le RTT mesuré ne sera pas plus lent par ce lien. Il faut le dire dans le rapport.
