# Measurement protocol – Final project (topic 15)

**Research question:** static routing (baseline) or OSPF, which one fits our SME network best, under normal operation and when a failure occurs?

**Files used:** `network_static.pkt` and `network_ospf.pkt`.

---

## Before each experiment (every time a file is opened)

1. Open the file in Packet Tracer and stay in **Realtime** mode (bottom right).
2. Wait **1 minute** for the routers to start.
3. **OSPF only:** on R1, CLI tab, type `show ip ospf neighbor`. There must be 2 neighbours in `FULL`; otherwise wait a bit longer.
4. On **PC1-1** and **PC2-1**: *Desktop > Command Prompt*, type `ipconfig /renew`. If the answer is "DHCP request failed", try once more.
5. Write down the IP address of PC2-1, normally **172.16.20.50**. It is the destination of every measurement.

**What stays the same in every experiment:** source PC1-1, destination PC2-1, R1–R2 link cut, and the same way of cutting it.

---

## Experiment 1 – Path under normal operation

**Goal:** see which way the traffic goes when everything works.

1. On PC1-1: `tracert 172.16.20.50`
2. Write down the list of addresses crossed.
3. Do the same towards the servers: `tracert 172.16.30.20`

**One measurement is enough:** the path does not change from one trial to the next.

| File | Path to PC2-1 | Hops | Path to SRV-WEB | Hops |
|---|---|---|---|---|
| Static | | | | |
| OSPF | | | | |

**Expected:** both go through R2 (172.16.255.2).

---

## Experiment 2 – R1–R2 link failure

**Goal:** measure how long communication is cut.

**How the link is cut:** we shut down the R1 port. The effect is the same as unplugging the cable, and it is easier to turn back on. On R1, CLI tab:
```
enable
configure terminal
interface GigabitEthernet0/1
shutdown
```
To turn it back on (experiment 3): the same with `no shutdown` instead of `shutdown`.

**Steps of one trial:**
1. On PC1-1, run `ping -n 60 172.16.20.50`. This sends 60 pings, roughly 1 per second.
2. After about 10 replies, go to R1 and type `shutdown` (see above).
3. Let the ping finish.
4. Write down the numbers on the last line: *Sent*, *Received*, *Lost*.
5. On PC1-1: `tracert 172.16.20.50`, and write down the new path.
6. Bring the link back (`no shutdown`) and wait **1 minute** before the next trial.

**Measurements:**
- **Lost pings** = *Lost*
- **Outage time** ≈ lost pings × 1 second
- If the ping never comes back before the end, write "not recovered"

**Repetitions:** 10 trials per file.

| Trial | Static: lost pings | Static: recovered? | OSPF: lost pings | OSPF: recovered? |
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
| **Average** | | | | |
| **Min / Max** | | | | |

| File | Path after the failure (tracert) |
|---|---|
| Static | |
| OSPF | |

**Expected:**
- **Static:** traffic does not come back, since no route uses the backup link.
- **OSPF:** traffic comes back after a few lost pings, going through R1 → R3 (slow link) → R2.

---

## Experiment 3 – Link recovery

**Goal:** check that the network goes back to the normal path once the link is repaired.

1. With the link down, run `ping -n 60 172.16.20.50` on PC1-1.
2. After about 10 replies (or 10 failures in static), type `no shutdown` on R1.
3. Write down the lost pings, then run `tracert 172.16.20.50`.

**Repetitions:** 5 trials per file.

| Trial | Static: lost pings | Static: final path | OSPF: lost pings | OSPF: final path |
|---|---|---|---|---|
| 1 | | | | |
| 2 | | | | |
| 3 | | | | |
| 4 | | | | |
| 5 | | | | |

**Expected:** both come back through R2. In static, communication also comes back, since the route written by hand becomes usable again.

---

## Experiment 4 – Failure of a whole router

**Goal:** show the limit of our design.

1. Run `ping -n 30 172.16.20.50` on PC1-1.
2. Turn **R2** off: *Physical* tab, click the power switch.
3. Write down whether the ping comes back.

| File | Does the ping come back? | Why |
|---|---|---|
| Static | | |
| OSPF | | |

**Expected:** no, in both cases. The whole of floor 2 goes through R2: it is a **single point of failure** -> one of the limits of our project.

Turn R2 back on afterwards and wait 1 minute.

---

## Experiment 5 – Internet access and guest Wi-Fi

**Goal:** check NAT and guest isolation. One file is enough (for example OSPF).

| Test | Command | Expected | Result |
|---|---|---|---|
| PC1-1 → Internet | `ping www.internet.test` | Replies | |
| NAT translation | On R3: `show ip nat translations` | 172.16.10.x translated to 203.0.113.2 | |
| Laptop-Invite → Internet | `ping 198.51.100.10` | Replies | |
| Laptop-Invite → intranet | `ping 172.16.30.20` | **No reply** | |
| PC1-1 → Laptop-Invite | `ping 192.168.0.101` | **No reply** | |

---
