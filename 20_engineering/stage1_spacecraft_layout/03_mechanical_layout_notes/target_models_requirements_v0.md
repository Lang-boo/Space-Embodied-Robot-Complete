# Target Models Requirements v0

## 1. Purpose

This document defines the required target model inputs for Stage 1-C layout and Stage 2 dynamics preparation. Target dimensions, mass, and inertia are not measured values here; they must be entered later from CAD, reference geometry, or documented estimates.

## 2. Common Required Fields

Each target must record:

- geometry fields and CAD origin.
- mass estimate and estimate source.
- center of mass and inertia tensor estimate.
- grasp features and allowed contact regions.
- visual marker or AprilTag location.
- collision envelope and non-grasp keepout regions.
- mission narrative for the competition report.

## 3. Target-1: Failed 6U or 12U Small Satellite

| field | requirement |
|---|---|
| geometry | rectangular small-satellite body with optional solar panels and antenna placeholders; exact outer dimensions `manual_review_required` |
| mass estimate | record as `TBD` until a selected 6U/12U reference geometry and density strategy are chosen |
| inertia estimate | compute from CAD mass properties or bounding-box estimate; record tensor reference point |
| grasp features | non-cooperative edges, rails, or added demonstration grasp patch; contact surfaces must be marked |
| visual markers | AprilTag or visual marker on target-facing panel, away from intended contact point when possible |
| collision envelope | body envelope plus solar panel and antenna keepout volumes |
| report scenario | failed satellite inspection, approach, pre-grasp, capture, and stabilization narrative |

## 4. Target-2: Cylindrical Rocket Adapter or Shell Section

| field | requirement |
|---|---|
| geometry | hollow or solid cylindrical shell/adapter placeholder; radius, length, wall thickness fields remain `TBD` |
| mass estimate | record as `TBD` until material and wall thickness are selected |
| inertia estimate | use CAD mass properties or cylinder/shell analytical estimate with source recorded |
| grasp features | rim, ring edge, local handle, or clampable band region |
| visual markers | AprilTag on flat bracket, local marker plate, or external band; avoid curved-marker ambiguity unless intentionally tested |
| collision envelope | cylinder swept volume plus grasp band and non-grasp surface labels |
| report scenario | debris object identification, approach along cylinder axis or radial direction, controlled contact, and removal narrative |

## 5. Target-3: Cooperative Service Interface Object

| field | requirement |
|---|---|
| geometry | compact service object with handle, ring, fixture, or docking-interface placeholder |
| mass estimate | record as `TBD` until CAD placeholder and material are chosen |
| inertia estimate | compute from CAD or simplified composite primitives |
| grasp features | standard handle, ring, docking rim, or capture interface explicitly marked as allowed contact |
| visual markers | AprilTag near the service interface but not blocked by final grasp pose |
| collision envelope | interface body plus forbidden surfaces around marker, connector, and non-contact zones |
| report scenario | cooperative servicing, tool capture, inspection, and transfer demonstration |

## 6. Traceability

- Target models feed `T_ST`, initial relative pose, collision checking, and Stage 2 mass/inertia inputs.
- Visual markers are for perception and demonstration narrative. They do not imply completed perception code.
- Contact success must not be claimed until a ground demonstration or simulation result exists.
