# Workspace Clearance Checklist v0

## 1. Robot Pose Checks

| pose | required check | output evidence | status |
|---|---|---|---|
| robot zero pose | verify zero pose relative to front task bay and camera | CAD screenshot or kinematic render | open |
| folded pose | verify stowed clearance and protrusion limits | folded envelope view | open |
| maximum extension pose | verify reach envelope and solar panel avoidance | workspace envelope view | open |
| pre-grasp pose | verify target approach without body collision | approach pose screenshot | open |
| capture pose | verify end-effector contact at allowed grasp feature | capture pose screenshot | open |

## 2. Clearance and Occlusion Checks

| interaction | required check | status |
|---|---|---|
| collision with solar panel | left/right panels checked in stowed and deployed states | open |
| collision with antenna | antenna stowed/deployed envelope checked against robot sweep | open |
| camera FOV occlusion | robot folded, pre-grasp, and capture poses checked against camera FOV | open |
| collision with servicer body | links, joints, adapter, and end-effector checked against body keepout | open |
| collision with target satellite solar panel/antenna | target deployables and non-grasp zones checked in approach/capture poses | open |

## 3. Output Rule

The workspace envelope must be shown as a design check, not as a validated control or simulation result.
