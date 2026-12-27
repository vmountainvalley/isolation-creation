# Civilian learning and verification lab

**Design and verification environment, not a deployed or qualified operational network.**

| Platform | Role and current evidence |
|---|---|
| Apple Silicon Mac Studio | Primary development and native macOS verification host. Current app GUI qualification remains held. |
| Apple Silicon Mac mini | Native Foundation CLI feasibility: five synthetic checks passed and separate comparison passed; full Xcode absent, no GUI qualification. |
| Planned x86 Linux host | Planned upgraded target: 128 GB RAM and 12 physical CPU cores, owner-reported; not commissioned or qualified. Intended for isolated synthetic Linux and portability evaluation. |
| Connected Windows x64 host | Available for Windows compatibility and portable-document, checksum and data QA; connection and basic tooling independently verified, not a Windows app test. No Windows app qualification, release claim or native macOS GUI test credit. |

Use invented data, distinct workload boundaries and clean recoverable test states. Keep personal data, credentials and live networks outside synthetic exercises. Record exact build identity and actual CI/independent QA evidence; only independent verified results count toward qualification. Relevant human expert review remains necessary.

## Educational network concepts

Planned general networking lessons are IPv4-only. IPv6 is reserved for the planned 4G/5G mobile-access learning scope. Neither is qualified as a working network capability.

- QinQ (IEEE 802.1ad Provider Bridges): an inner customer VLAN tag identifies a local network, while an outer service tag identifies transport across shared infrastructure. It can preserve multiple separate VLAN identifiers during transport. [IEEE Provider Bridges reference](https://www.ieee802.org/1/pages/802.1ad.html).
- Transit VLANs: a logical link between routing devices, separate from ordinary user or management networks. A transit segment carries traffic between routers in the abstract learning model.

Both are educational interoperability concepts only. VLAN tags are neither encryption nor a sufficient security boundary: isolation requires independently verified policy and controls. No private network layout or configuration is published; interoperability qualification is NOT_RUN.

The proposed lab equipment list names FortiGate, FortiSwitch, a Cisco switch and Ubiquiti UniFi access points as reference equipment families; no model, installed-device details or compatibility result is asserted. A beginner could choose an empty fictional drawing or a sample with two fictional endpoints and multiple named transport segments, optionally displaying illustrative QinQ tags and flagging duplicate fictional labels in the same educational scope. These are conceptual visual aids, not a real network diagram, live topology, device configuration or executable lab. The drawing never sends commands or connects to hardware. Planned civilian learning topics include switching and logical transport separation, routing and transit concepts, firewall-policy and VPN concepts, basic server and platform literacy, fictional phone and group records, and read-only review of synthetic reports.

**Wireless learning priority:** A fictional wireless network name (SSID) illustrates how authorized clients can belong to a logical network segment (VLAN) at an access point. A switch carries segmented traffic, and the gateway or firewall governs permitted communication between segments. Invented Trusted, Guest and IoT examples teach strong supported Wi-Fi authentication and encryption, guest separation, restricted management access and a default-deny policy between segments. VLAN tags alone provide neither encryption nor authorization. This is educational design only; no live wireless configuration or qualification is claimed. See the [beginner Wi-Fi troubleshooting guide](WI-FI-TROUBLESHOOTING.md).

A proposed **Network Agent report** would present read-only observations from explicitly supplied fictional records, with known, unknown and unverified findings kept distinct. It would not discover or scan devices, collect traffic, change configuration, or execute recommendations. A proposed **local-only prompt check** would flag potentially private material or suspicious instructions for a person's review before sharing or acting; it is not a security guarantee, cannot prove that material is safe, and never sends or executes anything automatically. Both concepts fit existing network education, inventory, AI and review boundaries; no new pack record or qualification is added.

## Proposed Hermes review profiles

Red examines threat scenarios in fictional or approved synthetic exercises, without exploit execution or open-ended offensive automation. Blue provides defensive assessment and hardening recommendations. Purple reconciles findings and verified fix evidence. Owner controls authorized decisions and accountable approvals. Profiles are design-only, not deployed, with no unrestricted profile, access grant, execution authority or production qualification.

## Qualification

The laboratory plan is not evidence of actual app operation, secure connectivity, binding voting, real-data privacy or deployed services. See [current status](STATUS.md), [technical stack](TECH-STACK.md), and [project](PROJECT.md).
