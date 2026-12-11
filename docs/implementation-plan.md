# The Cell implementation plan

**Superseded scope:** The user changed the task to a larger Blender model only. The final deliverable is the 72 m model, renders and portable GLB; browser gameplay is prior prototype work and excluded from the handoff package.

**Goal:** A Blender-authored circular training map, portable engine assets and a working local preview.

**Architecture:** Blender generates static meshes and exports GLB, collision and a shared JSON manifest. A lightweight Three.js preview consumes those exact outputs; pure simulation code is independently testable in Node.

- [ ] Author dimensioned scene, material groups, alcoves, decorations, lights and map metadata in `source/build_map.py`.
- [ ] Run Blender, verify exports and inspect interior/top-down renders.
- [ ] Test-first implement collision and training simulation in `preview/simulation.mjs`.
- [ ] Implement GLB preview, keyboard/mouse controls, UI, and local server/launcher.
- [ ] Run all simulation and asset checks; inspect browser playback and fix observed issues.
- [ ] Write engine integration notes, package assets, and report concrete deliverables.

Review focus: blocked or outside spawns; inconsistent Blender/glTF axes; roof obstructing the gameplay camera; frame-rate-dependent movement; pausing or resetting during a dash/wave; missing bundled dependencies on an offline machine.
