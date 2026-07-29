# Stage-2 v0 Simulation Baseline

> Role: v0 digital-prototype simulation baseline | Last synced: 2026-07-09
> Physics implemented directly in numpy/scipy (Basilisk/SPART/42 not installed locally;
> they are the future cross-validation upgrade). All sims read mass/CoM/inertia from
> `../20_engineering/stage1_spacecraft_layout/04_mass_inertia_budget/mass_inertia_budget_v1.csv`
> and use the frozen coordinate SSOT (frames S/M/T/D). Run with the Anaconda python.

## Layout
```
30_simulation/common/rigid_body.py      shared: inertia loader, torque-free Euler + quaternion, H/E diagnostics
30_simulation/sim_01_free_flight/       servicer_12U_v0 uncontrolled attitude drift
30_simulation/sim_02_target_tumble/     target_debris_v0 tumble + grasp-feature visibility
30_simulation/sim_03_arm_reaction/      manipulator-induced base reaction (reduced free-floating model)
```
Each `sim_XX/` has its script and `results/{*.csv,*.png}`. One-click: `python 30_simulation/sim_XX_*/sim_XX_*.py`.

## Results & validation

| sim | headline result | physics check |
|---|---|---|
| sim_01 | 120 s attitude/rate history for the 12U servicer | angular momentum \|H\| and rotational KE E conserved to ~0 (machine precision) |
| sim_02 | tumbling debris grasp feature visible only ~50% of the time to a +X-approaching servicer | \|H\|, E conserved |
| sim_03 | **arm reach induces ~13.1 deg peak base attitude disturbance**, returning to 0 after a reciprocal retract | exact angular-momentum conservation (reversible) |

## Key v0 finding
Manipulator motion cannot be neglected: on the 12U v0 configuration with a simplified planar arm,
a single reach swings the free-floating base by ~13 deg. A 5 deg base-pointing budget is therefore
**infeasible with naive (non-reaction-aware) arm motion** — motivating reaction-null-space / momentum-
compensated planning (see sim_04 capture corridor).

## Modeling honesty
- sim_03 is a **reduced planar free-floating model** (angular-momentum conservation about the instantaneous
  system CoM; base translation neglected). Full 3D generalized-Jacobian dynamics via SPART is future work.
- Target/debris inertia is self-defined (confidence low), never claimed as measured (risk RA-003).
