# 00 Overview

## Goal

A build subsystem that turns a declarative list of 3D assets into game-ready model files using Tripo,
without paying twice for the same work, and hands them to the other parts of the game toolchain.

It is the 3D sibling of `audio-build-subsys`: same shape (library, CLI, MCP server; providers;
manifest and lock; cost caps; records).

## Done means

- R-1 `tripo3d-build build models.toml` produces every listed model, textured and/or rigged as declared.
- R-2 Re-running it with nothing changed submits no task and spends no credits.
- R-3 Killing it at any point and re-running never creates a second paid task for the same request.
- R-4 A build cannot exceed its credit cap; an operation of unknown cost is refused under a cap.
- R-5 It runs unattended after one interactive `auth login`.
- R-6 game-pipeline can use it as installed node types; game-factory can ingest its output tree.
- R-7 The whole test suite runs offline with no account.

## Scope (v1)

Text, image and multiview to model (HD and Smart Mesh); multiview image generation; texture and PBR;
segmentation and part completion; remesh and smart low-poly; UV unwrap; rig, preset and text motion,
retarget; import; export to GLB/FBX/OBJ/USDZ/STL/3MF.

Out of scope: a web UI, mesh editing of our own (Blender work stays in game-pipeline / game-factory),
audio, Tripo team accounts, canvas tools, publishing to Tripo galleries.

## Terms

- **Asset**: one `[[asset]]` in a manifest, ending in one or more files.
- **Step**: one Tripo operation (one task) in an asset's chain.
- **Job record**: our durable record of one step, written before it is submitted.
- **Handle**: a small JSON file naming a model held in Tripo, so a later step can continue from it.
