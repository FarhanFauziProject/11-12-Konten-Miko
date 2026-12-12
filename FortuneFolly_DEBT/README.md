# Fortune Folly — DEBT | Living Production Kit v2.0
Status: pre-production, unapproved. This is an executable starter workflow and creative package, NOT a finished animation or the user's Miko engine. No .blend files or licensed third-party assets are supplied. Preserve the existing engine and its masters. Do not render a full episode yet.

## Start on Windows
1. Extract into a NEW directory beside your existing project. Do not overwrite the engine.
2. Open PowerShell here, run `claude`, paste START_HERE.txt. Set the existing engine path in config/local.json (copy local.example.json); Claude must audit it before writing an adapter.
3. Verify Blender: `python tools/probe.py --blender "C:/Program Files/Blender Foundation/Blender 4.5/blender.exe"` (substitute actual path/version). Python 3.10+; Blender installation and NVIDIA driver required. `nvidia-smi` is optional evidence.
4. Optional independent diagnostic: `& "<actual blender.exe>" -b --factory-startup --python-exit-code 1 --python tools/smoke_scene.py -- work/smoke.blend` creates a simple diagnostic scene, not the film. Run `python tools/render_queue.py --jobs config/smoke_jobs.json --profile preview --blender "<actual blender.exe>"` for dry run; add `--execute` to render smoke PNGs. Smoke jobs bypass creative approvals only because they are marked diagnostic, and cannot be used as production jobs.
5. After G00–G07 approval, save each approved Blender shot and use `python tools/render_queue.py --jobs config/opening_jobs.json --profile preview --blender "<actual blender.exe>"`. Default dry run. Add `--execute` only when approved job hashes and dependency bundles exist. Final profile additionally needs G10 and G12 approval and a separate render job manifest if the shot files changed.
6. Preview PNGs are separate from final PNGs. If approved scene, render script, or dependency files change, queue refuses existing output; choose new output folder/version, never mix frames.
7. Review actual clips, not only stills. Do not infer GPU use from a device label: inspect logs and monitor GPU during benchmark.

Files in story/ are a candidate treatment and beat outline, not a final screenplay. Opening is a detailed draft. The existing animation engine, character master, integration, licenses, and GPU runtime must be inspected locally. Blender is not installed in the authoring environment; tools are syntax/unit-tested, not Blender-runtime-certified. See QA/TEST_REPORT.md.
