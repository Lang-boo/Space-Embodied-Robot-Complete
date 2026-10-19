"""Official-PyChrono entry point for the candidate rigid-flexible model.

The importer is deliberately lazy.  A third-party PyPI package named
``pychrono`` is not accepted as evidence of the official Project Chrono FEA
bindings: this module requires the official ``pychrono.fea`` ANCF API at execution time.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
import numpy as np

if __package__:
    from .contracts import load_contract, validate_contract
    from .geometry import wing_geometry, shell_quadrature, rotation_matrix
else:  # Preserve the original standalone command-line tools.
    from contracts import load_contract, validate_contract
    from geometry import wing_geometry, shell_quadrature, rotation_matrix


class ChronoUnavailable(RuntimeError):
    pass


def require_chrono_fea():
    try:
        import pychrono as chrono  # type: ignore
        import pychrono.fea as fea  # type: ignore
    except (ImportError, OSError) as exc:
        raise ChronoUnavailable(
            "OFFICIAL_PROJECT_CHRONO_PYTHON_BINDINGS_WITH_PYCHRONO_FEA_REQUIRED"
        ) from exc
    required = {
        "pychrono": (chrono, ("ChSystemSMC", "ChVector3d")),
        "pychrono.fea": (fea, ("ChMesh", "ChNodeFEAxyzD", "ChElementShellANCF_3423", "ChMaterialShellANCF")),
    }
    for module_name, (module, symbols) in required.items():
        for symbol in symbols:
            if not hasattr(module, symbol):
                raise ChronoUnavailable(f"OFFICIAL_PYCHRONO_API_MISSING:{module_name}.{symbol}")
    return chrono, fea


def chrono_version(chrono) -> str:
    """The official 10.0.0 conda build does not export a version constant."""
    for attribute in ("CHRONO_VERSION", "__version__"):
        if hasattr(chrono, attribute):
            return str(getattr(chrono, attribute))
    module_file = Path(chrono.__file__).resolve()
    for prefix in module_file.parents:
        metadata_dir = prefix / "conda-meta"
        if not metadata_dir.is_dir():
            continue
        relative = module_file.relative_to(prefix).as_posix()
        for path in metadata_dir.glob("pychrono-*.json"):
            record = json.loads(path.read_text(encoding="utf-8"))
            files = [name.replace("\\", "/") for name in record.get("files", [])]
            if record.get("name") == "pychrono" and relative in files:
                return str(record["version"])
    return "UNREPORTED"


def xyz(v):
    return np.array([v.x, v.y, v.z], dtype=float)


@dataclass
class Wing:
    side: str
    mesh: object
    nodes: list
    elements: list
    reference: np.ndarray
    quads: np.ndarray
    roots: np.ndarray
    tips: np.ndarray


class CoupledModel:
    """One free body and two meshes in ONE Chrono constrained system.

    MuJoCo only displays snapshots. Nodes are never fixed to world in flight.
    Shell construction follows the official shellsANCF demo; root links follow
    official demos/fea/cables.py. A root edge has no free rigid rotation; each
    director has two alignment constraints, with thickness stretch left free.
    """
    def __init__(self, contract=None, *, fixed_bus=False, stiffness_scale=1.0, damping=True):
        self.contract = load_contract() if contract is None else contract
        self.chrono, self.fea = c, f = require_chrono_fea()
        if chrono_version(c) != "10.0.0":
            raise ChronoUnavailable("THIS_3423_IMPLEMENTATION_REQUIRES_VERIFIED_CHRONO_10_0_0")
        validate_contract(self.contract)
        if not np.isfinite(stiffness_scale) or stiffness_scale <= 0:
            raise ValueError("stiffness_scale must be finite and positive")
        self.system = c.ChSystemSMC()
        self.system.SetGravitationalAcceleration(c.ChVector3d(*self.contract["time_integration"]["gravity_m_s2"]))
        self.system.SetNumThreads(1)
        assembly, panel = self.contract["spacecraft_rigid_assembly"], self.contract["solar_wings"]
        self.body = c.ChBody()
        self.body.SetMass(assembly["mass_kg"])
        self.body.SetInertiaXX(c.ChVector3d(*assembly["inertia_diag_kg_m2"]))
        self.body.SetFixed(fixed_bus)
        self.body.EnableCollision(False)
        self.system.Add(self.body)
        self.links, self.wings = [], []
        nx, ny = panel["mesh"]["chord_elements"], panel["mesh"]["span_elements"]
        self.density = panel["mass_per_wing_kg"] / (panel["span_m"]*panel["chord_m"]*panel["thickness_m"])
        material = f.ChMaterialShellANCF(self.density, panel["youngs_modulus_pa"]*stiffness_scale,
                                        panel["poisson_ratio"])
        for side in panel["sides"]:
            ref, quads, roots, tips = wing_geometry(self.contract, side)
            mesh = f.ChMesh()
            nodes, elements = [], []
            for point in ref:
                node = f.ChNodeFEAxyzD(c.ChVector3d(*point), c.ChVector3d(0, 0, 1))
                node.SetMass(0)  # Consistent element mass owns ALL panel mass.
                mesh.AddNode(node)
                nodes.append(node)
            for quad in quads:
                element = f.ChElementShellANCF_3423()
                element.SetNodes(*(nodes[int(index)] for index in quad))
                element.SetDimensions(panel["chord_m"]/nx, panel["span_m"]/ny)
                element.AddLayer(panel["thickness_m"], 0, material)
                # Chrono's AlphaDamp scales strain-rate stress (stiffness-proportional).
                element.SetAlphaDamp(panel["rayleigh_damping"]["beta"] if damping else 0)
                mesh.AddElement(element)
                elements.append(element)
            self.system.Add(mesh)
            for index in roots:
                position = f.ChLinkNodeFrame()
                position.Initialize(nodes[int(index)], self.body)
                direction = f.ChLinkNodeSlopeFrame()
                direction.Initialize(nodes[int(index)], self.body)
                self.system.Add(position)
                self.system.Add(direction)
                self.links.extend((position, direction))
            self.wings.append(Wing(side, mesh, nodes, elements, ref, quads, roots, tips))
        settings = self.contract["time_integration"]
        self.system.SetSolver(c.ChSolverSparseQR())
        self.stepper = c.ChTimestepperHHT(self.system)
        self.stepper.SetAlpha(settings["hht_alpha"])
        self.stepper.SetMaxIters(settings["max_iterations"])
        self.stepper.SetAbsTolerances(settings["absolute_tolerance"])
        # Fixed steps make refinement comparisons reproducible. Fail on Newton failure.
        self.stepper.SetStepControl(False)
        self.stepper.AcceptTerminatedStep(False)
        self.system.SetTimestepper(self.stepper)
        self.shape = shell_quadrature(panel["thickness_m"])
        self.gauss_mass = panel["mass_per_wing_kg"] / (nx*ny*8)
        self.system.Setup()

    def wing_arrays(self, wing):
        return tuple(np.array([xyz(getattr(node, method)()) for node in wing.nodes])
                     for method in ("GetPos", "GetSlope1", "GetPosDt", "GetSlope1Dt"))

    def quadrature_state(self):
        """Physical positions and velocities, with consistent ANCF director terms."""
        all_r, all_v = [], []
        for wing in self.wings:
            p, d, v, dd = self.wing_arrays(wing)
            qe = np.stack((p[wing.quads], d[wing.quads]), axis=2).reshape(-1, 8, 3)
            ve = np.stack((v[wing.quads], dd[wing.quads]), axis=2).reshape(-1, 8, 3)
            all_r.append(np.einsum("gi,eij->egj", self.shape, qe).reshape(-1, 3))
            all_v.append(np.einsum("gi,eij->egj", self.shape, ve).reshape(-1, 3))
        return np.concatenate(all_r), np.concatenate(all_v)

    def momentum(self):
        r, v = self.quadrature_state()
        assembly = self.contract["spacecraft_rigid_assembly"]
        mass = assembly["mass_kg"]
        pos, vel, omega = xyz(self.body.GetPos()), xyz(self.body.GetPosDt()), xyz(self.body.GetAngVelLocal())
        rot = rotation_matrix(self.quaternion())
        inertia = np.array(assembly["inertia_diag_kg_m2"])
        total_mass = mass + len(r)*self.gauss_mass
        linear = mass*vel + self.gauss_mass*v.sum(axis=0)
        angular = np.cross(pos, mass*vel) + rot@(inertia*omega) + self.gauss_mass*np.cross(r, v).sum(axis=0)
        com = (mass*pos + self.gauss_mass*r.sum(axis=0)) / total_mass
        kinetic = 0.5*(mass*vel@vel + (inertia*omega)@omega + self.gauss_mass*np.sum(v*v))
        return {"mass_kg": total_mass, "linear_momentum": linear, "angular_momentum_origin": angular,
                "com_m": com, "kinetic_energy_j": float(kinetic)}

    def quaternion(self):
        q = self.body.GetRot()
        return np.array([q.e0, q.e1, q.e2, q.e3])

    def add_rigid_velocity(self, velocity, omega, center=(0, 0, 0)):
        c = self.chrono
        velocity, omega, center = map(np.asarray, (velocity, omega, center))
        pos = xyz(self.body.GetPos())
        self.body.SetPosDt(c.ChVector3d(*(xyz(self.body.GetPosDt()) + velocity + np.cross(omega, pos-center))))
        self.body.SetAngVelParent(c.ChVector3d(*(xyz(self.body.GetAngVelParent()) + omega)))
        for wing in self.wings:
            for node in wing.nodes:
                node.SetPosDt(c.ChVector3d(*(xyz(node.GetPosDt()) + velocity + np.cross(omega, xyz(node.GetPos())-center))))
                node.SetSlope1Dt(c.ChVector3d(*(xyz(node.GetSlope1Dt()) + np.cross(omega, xyz(node.GetSlope1())))))

    def excite(self, tip_speed=None):
        """Compatible bending velocity, then remove total P and H by rigid motion.

        This is a diagnostic initial condition, not a thruster or capture model.
        No external load is applied during the following free response.
        """
        speed = self.contract["demo"]["tip_relative_velocity_m_s"] if tip_speed is None else tip_speed
        wing = next(w for w in self.wings if w.side == self.contract["demo"]["excited_wing"])
        c, span = self.chrono, self.contract["solar_wings"]["span_m"]
        sign = 1 if wing.side == "left" else -1
        root_y = wing.reference[wing.roots[0], 1]
        for node, point in zip(wing.nodes, wing.reference):
            s = sign*(point[1]-root_y) / span
            node.SetPosDt(c.ChVector3d(0, 0, speed*s*s))
            node.SetSlope1Dt(c.ChVector3d(0, -sign*2*speed*s/span, 0))
        ledger = self.momentum()
        com = ledger["com_m"]
        r, _ = self.quadrature_state()
        rel = r - com
        assembly = self.contract["spacecraft_rigid_assembly"]
        body_r = xyz(self.body.GetPos()) - com
        inertia = np.diag(assembly["inertia_diag_kg_m2"]) + assembly["mass_kg"]*((body_r@body_r)*np.eye(3)-np.outer(body_r,body_r))
        inertia += self.gauss_mass*(np.sum(rel*rel)*np.eye(3)-rel.T@rel)
        hc = ledger["angular_momentum_origin"] - np.cross(com, ledger["linear_momentum"])
        self.add_rigid_velocity(-ledger["linear_momentum"]/ledger["mass_kg"], -np.linalg.solve(inertia, hc), com)

    def snapshot(self):
        rotation = rotation_matrix(self.quaternion())
        position = xyz(self.body.GetPos())
        arrays = [self.wing_arrays(w) for w in self.wings]
        points = np.stack([a[0] for a in arrays])
        local = (points - position) @ rotation
        displacement = local - np.stack([w.reference for w in self.wings])
        roots, normals = [], []
        for wing, p in zip(self.wings, points):
            roots.extend(np.linalg.norm((p-position)@rotation-wing.reference, axis=1)[wing.roots])
            d = self.wing_arrays(wing)[1][wing.roots] @ rotation
            normals.extend(np.linalg.norm(d[:, :2], axis=1)/np.linalg.norm(d, axis=1))
        return {"time_s": float(self.system.GetChTime()), "body_position_m": position,
                "body_quaternion_wxyz": self.quaternion(), "body_omega_local": xyz(self.body.GetAngVelLocal()),
                "body_velocity_m_s": xyz(self.body.GetPosDt()),
                "panel_nodes_m": points, "panel_displacement_local_m": displacement,
                "panel_directors": np.stack([a[1] for a in arrays]),
                "panel_velocities_m_s": np.stack([a[2] for a in arrays]),
                "panel_director_rates_s_inv": np.stack([a[3] for a in arrays]),
                "root_position_error_m": float(max(roots)), "root_direction_error": float(max(normals)),
                **self.momentum()}

    def step(self, dt=None):
        dt = self.contract["time_integration"]["step_s"] if dt is None else dt
        if not np.isfinite(dt) or dt <= 0:
            raise ValueError("dt must be finite and positive")
        before = self.system.GetChTime()
        self.system.DoStepDynamics(dt)
        if not np.isclose(self.system.GetChTime()-before, dt, atol=1e-12, rtol=1e-9):
            raise RuntimeError("CHRONO_STEP_DID_NOT_ADVANCE_REQUESTED_TIME")
        if self.stepper.GetNumTerminated():
            raise RuntimeError("NONCONVERGED_NEWTON_STEP")
        for wing in self.wings:
            if not all(np.isfinite(a).all() for a in self.wing_arrays(wing)):
                raise RuntimeError("NONFINITE_ANCF_STATE")


def build_candidate(contract=None, **kwargs):
    return CoupledModel(contract, **kwargs)
