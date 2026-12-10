# Network final project – Topic 15: a small business network

Design, build (Cisco Packet Tracer 9.0.1) and evaluation of the network of a small business (SME) on 3 levels.
**Research question:** static routing or OSPF, which one fits best, especially when a link fails?

## Contents

| Item | Purpose |
|---|---|
| `network_base.pkt` | Full network, **without** routing between floors (common base) |
| `network_static.pkt` | Base + static routing (reference / baseline) |
| `network_ospf.pkt` | Base + OSPF |
| `configs/` | Router configurations (to paste into the CLI) |
| `measurement_protocol.md` | Experiment protocol, step by step |
| `results/measurements.csv` | Raw measurements |
| `results/figures/topology.png` | Network screenshot (the charts are created by `graphique.py`) |
| `final_project_report.docx` | Report |
| `final_presentation.pptx` | Presentation (10 slides) |

## Reproducing the results

1. Open `network_static.pkt` or `network_ospf.pkt` in Packet Tracer 9.0.1 and wait 1 minute.
2. Follow `measurement_protocol.md`.
3. Add the measurements to `results/measurements.csv`.
4. Recreate the charts with the `graphique.py` script, at the root of the repository (set `LANGUE = "EN"` at the top of the file), then update the report:
   ```bash
   pip install matplotlib
   python3 graphique.py
   ```

## The network in brief

- 3 routers (R1, R2, R3) in a triangle, one per floor, plus an ISP router.
- Block 172.16.0.0/16: one /24 per floor, one /30 per link between routers.
- DHCP and DNS on SRV-INFRA, intranet on SRV-WEB, NAT/PAT on R3 to the Internet.
- Staff Wi-Fi (2 access points, WPA2) and isolated guest Wi-Fi (WRT300N plugged in at the ISP).

## Names kept from the French version

The Packet Tracer files were built in French, so a few device and network names are French:

| Name | Meaning |
|---|---|
| `FAI` | ISP router (*Fournisseur d'Accès à Internet*) |
| `PME` (in `PME-Salaries-E1`, `intranet.pme.local`) | SME (small business) |
| `PME-Salaries-E1`, `PME-Salaries-E2` | Staff Wi-Fi networks (SSID), one per floor |
| `PME-Invites`, `WIFI-INVITES`, `Laptop-Invite` | Guest Wi-Fi network, guest Wi-Fi router, guest laptop |
| `Laptop-Salarie-1/2` | Staff laptops |
