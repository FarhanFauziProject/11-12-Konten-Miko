# Authoring verification
PASS Python syntax compilation of tools.
PASS opening timeline 8 contiguous shots, 900 frames at 30fps.
PASS candidate film beat timeline 12 contiguous beats, 540 seconds.
PASS dry-run queue for opening lists eight correct frame ranges.
PASS valid PNG check and rejection of wrong dimensions, truncation and CRC errors using a synthetic fixture.
PASS path containment rejects project escape.
PASS approval command without human-confirmation flag rejected.
PASS diagnostic final render rejected.
PASS unapproved production job rejected before Blender invocation (temporary fake blend fixture, not shipped).
NOT RUN: Blender worker, actual GPU detection on user's hardware, OptiX/EEVEE device selection, smoke scene execution, existing Miko engine integration, actual visual/animation quality, full screenplay, actual audio and assets. Blender and nvidia-smi unavailable in authoring environment. No real renders have been produced. The render queue is intended for one process at a time, not concurrent workers. PNG validation is structural, not semantic image validation. External dependencies must be explicitly listed or packed; automated dependency discovery is not included. Do not render untrusted .blend files. Review script compatibility against installed Blender version before production.
