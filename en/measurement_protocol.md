# Measurement protocol – Final project (topic 15)

**Research question:** static routing (baseline) or OSPF, which one fits our SME network best, under normal operation and when a failure occurs?

**Files used:** `network_static.pkt` and `network_ospf.pkt`. The two files are identical except for routing.

**Raw results:** `results/measurements.csv` (lost pings) and `results/paths.csv` (tracert paths). The charts are created from them by `graphique.py`, at the root of the repository.

---

## Before each experiment (every time a file is opened)

1. Open the file in Packet Tracer and stay in **Realtime** mode (bottom right).
2. Wait **1 minute** for the routers to start.
3. **OSPF only:** on R1, CLI tab, type `show ip ospf neighbor`. There must be 2 neighbours in `FULL`; otherwise wait a bit longer.
4. On **PC1-1** and **PC2-1**: *Desktop > Command Prompt*, type `ipconfig /renew`. If the answer is "DHCP request failed", try once more (the first request can fail while the routers learn their neighbours' MAC addresses).
5. Write down the IP address of PC1-1 (`ipconfig`). It is given by DHCP: in our measurements it was **172.16.10.50** in the OSPF file and 172.16.10.52 in the static file. It is the destination of every ping below.

**What stays the same in every experiment:** source PC2-1 (floor 2), destination PC1-1 (floor 1), R1–R2 link cut, and the same way of cutting it.

---

## Experiment 1 – Path under normal operation

**Goal:** see which way the traffic goes when everything works.

1. On PC2-1: `tracert <PC1-1 address>`
2. On PC1-1: `tracert 172.16.30.20` (towards SRV-WEB)
3. **OSPF only:** on R1, `show ip route` and look at the line for 172.16.30.0/24.

**One measurement is enough:** the path does not change from one trial to the next.

| File | PC2-1 → PC1-1 | Hops | PC1-1 → SRV-WEB | Hops |
|---|---|---|---|---|
| Static | R2 → R1 → PC1-1 | 3 | R1 → R2 → R3 → SRV-WEB | 4 |
| OSPF | R2 → R1 → PC1-1 | 3 | R1 → R2 → R3 → SRV-WEB | 4 |

In OSPF, R1's routing table reaches 172.16.30.0/24 through R2 with a cost of 3, not through the slow link to R3.

---

## Experiment 2 – R1–R2 link failure

**Goal:** see whether communication comes back after the link is cut, and how many pings are lost.

**How the link is cut:** click R1 > *Config* tab > *GigabitEthernet0/1*, and untick **Port Status**. It has the same effect as the `shutdown` command or as unplugging the cable, and it is undone in one click.

**Steps of one trial:**
1. On PC2-1, run `ping -n 20 <PC1-1 address>` (20 pings, about one per second).
2. After about 8 replies, untick *Port Status* on R1's GigabitEthernet0/1.
3. Let the ping finish and write down the last line: *Sent*, *Received*, *Lost*.
4. Write down the TTL of the replies after the cut (126 = direct path, 125 = one more router).
5. On PC2-1: `tracert <PC1-1 address>`, and write down the new path.
6. Tick *Port Status* again and wait about **1 minute** before the next trial.

**Repetitions:** 3 trials in static (the result is identical every time: communication never comes back), 10 trials in OSPF. The first static trial used `ping -n 30`.

| Variant | Trials | Lost pings (avg.) | Min | Max | Restored |
|---|---|---|---|---|---|
| Static | 3 | 14.7 | 12 | 20 | 0/3 |
| OSPF | 10 | 1.0 | 1 | 1 | 10/10 |

Path after the failure (OSPF): 172.16.20.1 (R2) → 172.16.255.6 (R3) → 172.16.255.9 (R1, slow link) → PC1-1. TTL goes from 126 to 125.
Static: no path, R2 keeps sending to R1 over the dead link.

---

## Experiment 3 – Link recovery

**Goal:** check what happens when the link comes back.

1. With the link down, run `ping -n 20 <PC1-1 address>` on PC2-1.
2. During the ping, tick *Port Status* again on R1's GigabitEthernet0/1.
3. Write down the lost pings and the TTL, then run `tracert <PC1-1 address>` a little later.

**Repetitions:** 2 trials in static, 3 in OSPF.

| Variant | Trials | Lost pings (avg.) | Restored |
|---|---|---|---|
| Static | 2 | 4.0 | 2/2 |
| OSPF | 3 | 0.0 | 3/3 |

Static: the 4 lost pings are those sent while the link was still down. OSPF: traffic was already on the backup path, so nothing is lost; it goes back to the direct R2 → R1 path once the OSPF adjacency between R1 and R2 is FULL again.

---

## Experiment 4 – Failure of a whole router (not measured)

**Goal:** show the limit of our design.

This case was not measured, because the result follows from the topology: every floor 2 workstation has R2 as its only gateway. If R2 is turned off (*Physical* tab, power switch), floor 2 is isolated with both static routing and OSPF. R2 is a **single point of failure** for floor 2.

---

## Experiment 5 – Internet access and guest Wi-Fi

**Goal:** check NAT and guest isolation. One file is enough (for example OSPF).

| Test | Command | Expected | Result |
|---|---|---|---|
| PC1-1 → Internet | `ping www.internet.test` | Replies | OK |
| NAT translation | On R3: `show ip nat translations` | 172.16.x.x translated to 203.0.113.2 | OK |
| Laptop-Invite → Internet | `ping 198.51.100.10` | Replies | OK |
| Laptop-Invite → intranet | `ping 172.16.30.20` | **No reply** | Blocked (expected) |
