# Open-Source On-Orbit Spacecraft Asset Catalog v0 (External Asset Entry)

> Doc role: external open-source asset catalog (single entry) | Type: reference
> Language/authority: **English mirror** — Chinese `external_onorbit_asset_catalog.md` is authoritative; keep entries consistent
> Version: v0 | Last synced: 2026-07-08
> Stage principle: additive only this round; this catalog only registers and judges assets, it does not download/copy them.

This is the project's formal entry point for **external open-source on-orbit / on-orbit-servicing resources**, replacing the earlier chat-only list. **66 entries**, produced by a multi-agent web sweep + per-item URL/license verification, grouped into 9 project roles. Existing primary references (OreSat / BIRDS / PyCubed / SpaceRobotEnv / SPOT / LibreCube) are in `source_manifest.md`; this catalog supplements them.

**Companion docs**: license tiers → [`license_gate_v0.md`](./license_gate_v0.md); mapping to CAD deliverables → [`cad_asset_mapping_v0.md`](./cad_asset_mapping_v0.md); gap risks → [`external_asset_gap_risks_v0.md`](./external_asset_gap_risks_v0.md).

**Gate flags** (see license_gate): A=usable pool / A-=usable pool w/ note / B=research-only / C=isolate (strong copyleft) / D=to-confirm (no license/restricted). **Only A/A- may enter deliverables.**

---

## Coverage snapshot

| Role | Coverage | Gap |
|---|---|---|
| servicer bus/GNC | strong (software/sim) | no 300–500kg full manufacturable CAD (RA-001) |
| arm dynamics/sim | very strong | — |
| target satellite geometry | strong | no measured inertia truth (RA-003) |
| debris / tumbling upper stage | improved | no measured inertia truth (RA-003) |
| cooperative interface | strong (markers) | no manufacturing-level docking ring CAD (RA-002) |
| rendezvous pose dataset | very strong | scarce real on-orbit imagery (RA-006) |
| ground testbed | mostly filled | some unclear licenses (RA-005) |
| grapple/end-effector | improved | no space-qualified manufacturing CAD (RA-004) |
| mission/aggregator | covered | Chinese-native scarce (RA-007) |

## ★ Core must-use (P0)
Basilisk (servicer dynamics/GNC) | Astrobee (free-flying base) | SPART (arm GJM/RNS) | SpaceDyn (GJM cross-check, research-only) | SPEED+ (pose dataset, research-only) | IDSS (docking interface baseline).

---

## Compound-license verification note (2026-07-09, per-repo, with evidence)

Per-repo verification of the *actually-usable asset* (hardware/CAD, not firmware/software) for the 4 compound-license rows, so GPL/NC components are not misread by an "only A/A- enters deliverable" filter. **Only one real downgrade: ATMOS air-bearing CAD A- → C.**

| Resource | Usable-asset true license | Gate (corrected) | Key evidence |
|---|---|---|---|
| UPSat structure | CERN-OHL-1.2 (structure CAD only, **not GPL**) | A- (unchanged; misleading "/GPL" removed) | GitLab `LICENSE`="CERN Open Hardware Licence v1.2"; repo moved GitHub→GitLab |
| ATMOS/DISCOWER | Air-bearing CAD(`w3_atmos`)=**GPL-3.0** ｜ flight-ctrl(`PX4-Space-Systems`)=BSD-3 | **C (CAD, was A-, downgraded)** / A (flight-ctrl) | `w3_atmos` GitHub license API=GPL-3.0; PX4 `LICENSE`=BSD-3-Clause |
| OpenGrab EPM | Hardware CAD(`/hardware`)=**CC-BY-SA-4.0** ｜ firmware=GPL-3.0 | A-(hw)/C(fw) (original split correct) | README="hardware sources … CC BY-SA 4.0"; root `LICENSE`=GPL-3.0 |
| LEAP Hand | Hand CAD=**CC-BY-NC-SA** (NC, request via leaphand.com) ｜ code README says MIT but sole `LICENSE`=CC-BY-NC-4.0, GitHub=NOASSERTION | B(CAD, research-only, **primary use**)/A*(code, to-confirm) | `LICENSE`=CC-BY-NC-4.0; `readme.md`="Code: MIT / CAD: CC BY-NC-SA" |

> Of the hardware/CAD this project would actually use, only ATMOS air-bearing CAD is strong copyleft (GPL) → isolate, not in the competition deliverable. UPSat structure CAD = CERN-OHL (A-, commercial-OK but share-alike); OpenGrab hardware CAD = CC-BY-SA (A-); LEAP hand CAD = NC (B, research-only). `license_gate_v0.md` and `cad_asset_mapping_v0.md` updated accordingly.

---

## 1. servicer_bus_ref — servicer platform / bus / GNC
| Resource | URL | License | P | Gate | Use |
|---|---|---|---|---|---|
| Basilisk (AVS Lab) | https://github.com/AVSLab/basilisk | ISC | P0 | A | Primary full-spacecraft att/orbit dynamics + GNC sim |
| NASA Astrobee | https://github.com/nasa/astrobee | Apache-2.0 | P0 | A | ISS free-flyer RPO software pattern |
| 42 (NASA GSFC) | https://github.com/ericstoneking/42 | NOSA | P1 | A- | Multi-body relative dynamics + contact (cross: debris) |
| OSSAT/KISPE | https://github.com/Open-Source-Satellite/OSSAT_OBC_Dev_Board | CC-BY-SA | P1 | A- | Closest mass-class (microsat) open bus |
| MuSCAT (JPL) | https://github.com/nasa/muscat | Apache-2.0 | P2 | A | Full-spacecraft subsystem budget / trade study |
| KubOS/Cube-OS | https://github.com/Cube-OS/cubeOS | Apache-2.0 | P2 | A | Flight-software middleware architecture |
| UPSat (Libre Space) | https://gitlab.com/librespacefoundation/upsat/upsat-structural | CERN-OHL-1.2 | P2 | A- | Fully-open flown 2U structure CAD (structure CAD = CERN-OHL hardware licence, **not GPL**; repo moved GitHub→GitLab; see verification note) |
| Quetzal-1 (UVG) | https://github.com/Quetzal-1-CubeSat-Team/quetzal1-hardware | CC-BY-SA-4.0 | P2 | A- | Flight-proven EPS/ADCS + telemetry |
| Delfi-PQ (TU Delft) | https://github.com/DelfiSpace | GPL/LGPL | P2 | C | Modular PQ9 bus interface |
| Sapling (Stanford SSI) | https://github.com/stanford-ssi/sapling | no LICENSE | P2 | D | PyCubed-ecosystem integration lessons (lead only) |

## 2. arm_dynamics_sim — free-floating manipulator dynamics/sim
| Resource | URL | License | P | Gate | Use |
|---|---|---|---|---|---|
| SPART (NPS-SRL) | https://github.com/NPS-SRL/SPART | LGPL-3.0 | P0 | A- | URDF→GJM/RNS toolkit (reBot primary tool) |
| SpaceDyn (Tohoku) | https://github.com/Space-Robotics-Laboratory/SpaceDyn | academic/non-commercial | P0 | B | GJM/RNS theory cross-check (not in deliverable) |
| Space Robotics Bench | https://github.com/AndrejOrsula/space_robotics_bench | MIT/Apache/CC0 | P1 | A | Isaac Sim RL, includes debris_capture |
| SpaceOctopus (Tsinghua) | https://github.com/Tsinghua-Space-Robot-Learning-Group/SpaceOctopus | Apache-2.0 | P1 | A | Multi-arm free-floating + zero-reaction RL (CN anchor) |
| Space ROS + demos | https://github.com/space-ros/demos | Apache-2.0 | P1 | A | Canadarm2 ROS2 grapple sim |
| OnOrbitROS | https://github.com/OnOrbitROS/Simulation | MIT | P2 | A | ETS-VII on-orbit arm ROS sim |
| TraceableRobotModels | https://github.com/vyas-shubham/TraceableRobotModels | GPL-3.0 | P2 | C | SSRMS/Canadarm/ETS-VII URDF |
| SoftQLearning4SpaceRobots | https://github.com/ycz0512/SoftQLearning4SpaceRobots | no LICENSE | P2 | D | Capture RL approach (lead only) |

## 3. target_satellite — failed satellite geometry
| Resource | URL | License | P | Gate | Use |
|---|---|---|---|---|---|
| NASA 3D Resources | https://github.com/nasa/NASA-3D-Resources | Public Domain | P1 | A- | Agena cylinder target + satellite geometry (check per model) |
| ESA SCIFLEET | https://scifleet.esa.int/ | CC-BY-SA IGO | P1 | A- | Large-satellite high-fidelity geometry |
| SPE3R (Stanford) | https://purl.stanford.edu/pk719hm4806 | CC BY-NC-SA | P1 | B | 64 spacecraft 3D models (research-only) |
| ESA/Hubble 3D | https://esahubble.org/products/models3d/ | ESA media | P2 | A- | Large serviceable target reference |
| SATLLA-0/2B | https://github.com/kcglab/satllazero | GPL-3.0 | P2 | C | Downloadable structure STL |
| FOSSASAT-1 | https://github.com/FOSSASystems/FOSSASAT-1 | GPL-3.0 | P2 | C | Minimal target body geometry |
| SatelliteDataset | https://github.com/Yurushia1998/SatelliteDataset | no LICENSE | P2 | D | Part detection/segmentation (lead only) |
| Spacecraft-DS (SEU) | https://github.com/spacecraftds/Spacecraft-DS | no LICENSE | P2 | D | Real HIL part recognition (lead only) |

## 4. target_debris — debris / tumbling upper stage (see also 42, SmallSatSim)
| Resource | URL | License | P | Gate | Use |
|---|---|---|---|---|---|
| space_robot (Tsinghua) | https://github.com/Mingrui-Yu/space_robot | no LICENSE | P1 | D | Loadable tumbling-target URDF+gripper (lead only, needs permission) |
| MATLAB dual-arm debris capture | https://github.com/Space-Robotics-Laboratory/MATLAB_space_debri_capturing_sim | MIT | P1 | A | Detumble+caging capture implementation (with SpaceDyn) |
| SPARK dataset | https://zenodo.org/records/6599762 | registration-gated | P1 | D | Only dataset with a "debris" class (register/confirm) |
| MMT/RoBo6/LCDC | https://huggingface.co/datasets/kyselica/RoBo6 | MIT | P2 | A | Upper-stage real tumble-rate calibration |

## 5. cooperative_interface — cooperative docking interface / markers
| Resource | URL | License | P | Gate | Use |
|---|---|---|---|---|---|
| IDSS standard | https://www.internationaldockingstandard.com/ | public ICD | P0 | A | Authoritative docking-ring geometry/loads baseline |
| AstraTag | https://github.com/astradyn/astratag | Apache-2.0/CC BY | P1 | A | Only on-orbit-specific fiducial (multi-range/curved) |
| AprilTag + imgs | https://github.com/AprilRobotics/apriltag | BSD-2 | P1 | A | De-facto marker + 6DOF pose |
| OpenCV ArUco/ChArUco | https://github.com/opencv/opencv | Apache-2.0 | P1 | A | Marker generation/detection/pose |
| speedplusbaseline | https://github.com/tpark94/speedplusbaseline | MIT | P1 | A | Keypoint→PnP pose pipeline |
| AprilCube | https://github.com/younghyopark/aprilcube | MIT | P2 | A | Printable 3D marker-cube CAD (alt aruco_3d=AGPL/C) |
| bac-hardware | https://codeberg.org/buildacubesat-project/bac-hardware | CERN-OHL-S/CC-BY-SA | P2 | A- | Mechanical-electrical interconnect standard CAD |
| GrabCAD library | https://grabcad.com/library/tag/cubesat | mixed | P2 | D | Adapter/ring geometry placeholder (confirm per model) |

## 6. rendezvous_pose_dataset — rendezvous pose datasets
| Resource | URL | License | P | Gate | Use |
|---|---|---|---|---|---|
| SPEED+ (Stanford+ESA) | https://purl.stanford.edu/wv398fc4383 | CC BY-NC-SA | P0 | B | Flagship pose + domain adaptation (research-only) |
| SPEED | https://zenodo.org/records/6327547 | CC BY 3.0 | P1 | A | Most permissive (commercial-OK), entry standard |
| SPEED-UE-Cube | https://purl.stanford.edu/hw812wb1641 | CC BY 4.0 | P1 | A | 3U CubeSat scale + time series |
| SwissCube (EPFL) | https://github.com/cvlab-epfl/wide-depth-range-pose | BSD-3 | P1 | A | CubeSat per-part CAD + wide depth |
| URSO / UrsoNet | https://github.com/pedropro/UrsoNet | MIT/CC BY 4.0 | P1 | A | Soyuz/Dragon/Envisat, commercial-OK |
| SHIRT (Stanford) | https://purl.stanford.edu/zq716br5462 | CC BY-NC-SA | P1 | B | Tumbling-target approach trajectories (research-only) |
| SPIN (UAM) | https://github.com/vpulab/SPIN | GPL-3.0 | P1 | C | Custom data generation for reBot config (isolate) |

## 7. ground_testbed — air-bearing / verification (reBot + SPOT supplement)
| Resource | URL | License | P | Gate | Use |
|---|---|---|---|---|---|
| ATMOS/DISCOWER (KTH) | https://github.com/DISCOWER | GPL-3.0(CAD)/BSD-3(flight-SW) | P1 | C(CAD)/A(flight-SW) | Air-bearing CAD(w3_atmos)=GPL-3.0 **isolate, not in deliverable**; PX4 flight-control=BSD-3 usable (was A-, downgraded per verification; see note) |
| bsk-ros2-bridge | https://github.com/DISCOWER/bsk-ros2-bridge | BSD-3 | P1 | A | Basilisk↔air-bearing HIL bridge |
| SmallSatSim (JPL/UMich) | https://github.com/usclaser/smallsat-sim | Apache-2.0 | P1 | A | MuJoCo contact sim (cross: debris) |
| The Slider (LTU) | https://github.com/LTU-RAI/The_Slider-Low_Friction_Platform | no LICENSE | P1 | D | Full 2D air-bearing platform CAD (lead only) |
| OSF spherical air-bearing | https://osf.io/k5zb8/ | GPL-3.0 | P2 | C | 3-axis attitude air-bearing CAD |
| open-air-bearings | https://github.com/0x23/open-air-bearings | MIT | P2 | A | Air-bearing fabrication process |
| M-STAR control allocation | https://github.com/ynakka/spacecraft_control_allocation | MIT | P2 | A | Thruster allocation algorithm |
| CubeSat gimbal testbed | https://github.com/dylanballback/CubeSat_Attitude_Control | no LICENSE | P2 | D | Non-air-bearing attitude table (lead only) |
| reaction_wheel | https://github.com/CGrassin/reaction_wheel | MIT | P2 | A | Printable reaction-wheel part |
| Cold-Gas-Thruster | https://github.com/jprks/Cold-Gas-Thruster | no LICENSE | P2 | D | Cold-gas nozzle design (lead only) |

## 8. docking_grapple_mechanism — grapple / end-effector
| Resource | URL | License | P | Gate | Use |
|---|---|---|---|---|---|
| SoftCapture (CMU) | https://github.com/RoboticExplorationLab/SoftCapture | MIT | P1 | A | Tumbling-target soft-capture guidance |
| Yale OpenHand | https://www.eng.yale.edu/grablab/openhand/ | CC BY-NC | P1 | B | Adaptive gripper CAD (research-only) |
| OpenGrab EPM | https://github.com/Zubax/opengrab_epm_v3 | CC-BY-SA-4.0(hw)/GPL-3.0(fw) | P2 | A-(hw CAD)/C(fw) | EPM capture; hardware CAD(STEP/IGS/SLDPRT)=CC-BY-SA usable, firmware GPL isolate (see note) |
| Robonaut2/Valkyrie URDF | https://github.com/gkjohnson/nasa-urdf-robots | NOSA | P2 | A- | Flight-heritage dexterous hand |
| OpenManipulator-X | https://github.com/ROBOTIS-GIT/open_manipulator | Apache-2.0 | P2 | A | Arm+gripper full CAD/URDF |
| LEAP Hand (CMU) | https://github.com/leap-hand/LEAP_Hand_API | CC-BY-NC-SA(CAD)/MIT?(code) | P2 | B(CAD)/A*(code) | 16-DOF dexterous hand; hand CAD=NC non-commercial **research-only** (B, primary use); code README says MIT but repo LICENSE is CC-BY-NC-4.0, *to-confirm (see note) |
| DexHand | https://github.com/iotdesignshop/dexhand-mechanical-build | CC BY-NC-SA | P2 | B | Full mechanical CAD/BOM (research-only) |
| astrobee_media | https://github.com/nasa/astrobee_media | NASA media | P2 | A- | Perching arm / ISS handrail meshes |

## 9. mission_reference — mission / aggregator
| Resource | URL | License | P | Gate | Use |
|---|---|---|---|---|---|
| Awesome Space Robotics | https://github.com/AndrejOrsula/awesome-space-robotics | CC0 | P2 | A | OOS/manipulator resource aggregator entry |
| SUCHAI/SPEL (Chile) | https://github.com/spel-uchile | GPL-3.0 | P2 | C | On-orbit attitude ground-truth dataset |
| MOVE-II (TUM) | https://github.com/MOVE-II | GPL-3.0 | P2 | C | CDH software stack |

---

## Gaps (not solved by more searching; converted to risks — see `external_asset_gap_risks_v0.md`)
1. No 300–500kg full manufacturable servicer structure CAD (RA-001)
2. No manufacturing-level soft-capture / docking-ring CAD (RA-002)
3. No measured mass-inertia truth for targets/debris (RA-003)
4. No space-qualified end-effector manufacturing CAD (RA-004)
5. License risk (RA-005) / scarce real on-orbit imagery (RA-006) / scarce Chinese-native assets (RA-007)
