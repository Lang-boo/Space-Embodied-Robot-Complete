# Mass Inertia Budget v0 Notes

## 1. Data Maturity

The Stage 1-C mass and inertia budget is an estimate template. Blank cells, `TBD`, and `stage1_estimate` entries are acceptable. No value should be described as measured unless it comes from a documented CAD mass property export, weighing result, or verified datasheet.

## 2. How to Obtain Mass Properties

| source | method | required traceability |
|---|---|---|
| CAD mass properties | assign material and density, export mass, center of mass, and inertia tensor | CAD file name, configuration, material, density, export date |
| datasheet | use vendor mass and envelope where applicable | datasheet name, version, and confidence |
| bounding primitive estimate | approximate as box, cylinder, shell, or composite primitive | formula, dimensions, material density, confidence |
| allocation placeholder | reserve mass and volume before component selection | allocation reason and owner |

## 3. Center of Mass and Inertia Rules

- Record the reference frame for `x_m,y_m,z_m`; default is servicer body frame `S`.
- Record the inertia tensor reference point and orientation; do not mix center-of-mass inertia with CAD-origin inertia without stating it.
- Use the parallel-axis theorem when shifting inertia from component COM to the servicer reference point.
- Keep product of inertia terms `Ixy,Ixz,Iyz` even when they are initially zero or unknown.

## 4. Why These Parameters Matter

For a free-floating servicer with a moving manipulator, arm motion changes the coupled momentum distribution. Mass, center of mass, and inertia affect:

- base translation and attitude reaction.
- end-effector tracking under free-floating constraints.
- validity of the generalized Jacobian matrix.
- effectiveness of reaction null-space planning.
- comparison between naive planning and RNS planning.

## 5. Stage 2 Traceability

The Stage 2 GJM/RNS work requires:

- servicer total mass, center of mass, and inertia tensor.
- robot arm mass properties from `reBot-DevArm_fixend.urdf` or documented equivalent model.
- adapter mass, center of mass, and inertia.
- target mass, center of mass, and inertia.
- transforms `T_SM` (servicer body → arm mount, the old `T_SB` bridge), `T_SB` (free-flyer/mother base), `T_SC`, and initial `T_ST` / `T_SD`.

Any missing field must be carried forward as a blocking item rather than silently filled.

## 6. Frame SSOT and CSV columns (2026-07-09 sync)

Coordinate frames come from the single source of truth [`coordinate_frame_definition_v0.md`](./coordinate_frame_definition_v0.md) (`S/B/M/T/D/C`); this file does not redefine frames. The template `mass_inertia_budget_v0_template.csv` now carries explicit `frame`, `reference_point`, and `status` columns (header and rows realigned to 21 fields). Blocking rule: any object missing `mass_kg`, center-of-mass `x/y/z`, inertia, `frame`, or `reference_point` must have `status = blocking_TBD` and must not enter Stage 2 dynamics (Basilisk / SPART / 42 / SmallSatSim). The Chinese main notes `mass_inertia_budget_notes.md` §7–§8 are authoritative for these field rules.
