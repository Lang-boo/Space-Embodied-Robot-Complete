# MATLAB/Simulink skill and MCP setup status — 2026-07-29

## Outcome

The MATLAB MCP integration is configured in Codex and passes the protocol
handshake. MATLAB runtime execution remains blocked before the first MATLAB
command returns, so Simulink license availability is still `UNKNOWN`.

## Installed MCP server

- Product: MathWorks MATLAB MCP Server
- Version: `v0.11.2`
- Binary:
  `G:\academic\工具链\matlab-mcp\matlab-mcp-server-windows-x64-v0.11.2.exe`
- SHA-256:
  `f51a440c00f2031b317d90027fa554c5813b20e553f69484278e3abdf4c5a206`
- Previous `v0.11.0` binary was preserved.

Codex configuration:

`C:\Users\stude\.codex\config.toml`

Configured behavior:

- MATLAB root: `C:\Program Files\MATLAB\R2022b`
- Initial folder: `F:\space_robotics_references`
- Display mode: `desktop`
- Session mode: `new`
- Lazy startup: enabled
- Telemetry: disabled
- Debug logs:
  `C:\Users\stude\AppData\Local\Temp\matlab-mcp-codex`
- Windows variable forwarding: `WINDIR`
- Tool timeout: 600 seconds

`new` session mode is intentional: connecting to an existing MATLAB session
through this MCP server is supported only by MATLAB R2023a or later.

## Installed official skills

Source:

`F:\codex_skill\AgentSkills\repositories\matlab-agentic-toolkit-2026.07.16`

Pinned source:

- Release: `2026.07.16`
- Commit: `9556aeefb224ab4232cd997824f42a8f72e54605`

The following R2022b-compatible skills are linked into
`C:\Users\stude\.agents\skills`:

- `matlab-debugging`
- `matlab-read-doc`
- `matlab-review-code`
- `matlab-testing`
- `matlab-validate-function-arguments`

## Compatibility gates

Not installed because the current MATLAB release is too old:

- complete Simulink Agentic Toolkit: requires MATLAB R2023a+ with Simulink;
- `matlab-model-robot-kinematics` and `matlab-plan-robot-motion`: require
  MATLAB R2024b+ and Robotics System Toolbox;
- plain-text Live Script skill: requires MATLAB R2025a+.

The Simulink files are present in the R2022b installation, but installation on
disk does not prove entitlement or successful license checkout.

## Validation evidence

Passed:

- Codex parses and enables the `matlab` MCP entry.
- MCP server reports version `v0.11.2`.
- MCP initialize handshake succeeds.
- The server exposes exactly these five base tools:
  - `check_matlab_code`
  - `detect_matlab_toolboxes`
  - `evaluate_matlab_code`
  - `run_matlab_file`
  - `run_matlab_test_file`

Blocked:

- `detect_matlab_toolboxes` starts a new R2022b process but the process does
  not return worker connection details.
- MATLAB command output and Simulink license status therefore remain
  unverified.

An existing user MATLAB desktop session was detected and deliberately left
running. It was not closed because it may contain unsaved work.

## Resume procedure

1. Save work in the existing MATLAB window.
2. In that MATLAB Command Window, run:

   ```matlab
   fprintf("PROBE=%d\n", 2 + 3)
   disp(version)
   ver("Simulink")
   license("test", "Simulink")
   ```

3. Close MATLAB normally after saving.
4. Restart Codex or open a new Codex task so the new MCP and skill catalog are
   loaded.
5. Ask Codex:

   ```text
   使用 matlab-list-products 对应能力列出 MATLAB 版本和已安装工具箱，
   然后计算 2+3，并检查 Simulink license('test','Simulink')。
   ```

Do not run `shareMATLABSession()` as the recovery path on R2022b; the official
existing-session MCP workflow requires R2023a or later.

