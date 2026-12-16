# PixelPick resource pack development

This repository is public. Keep private infrastructure, server data, credentials, restricted binaries and internal checkpoints out of commits, logs and public artifacts.

## Scope and efficiency

- Questions and planning authorize discussion only. For requested changes, carry out authorized work independently through verification and safe delivery. No routine approvals or delegation. Preserve concurrent work, check current branches and diffs, handle commits, PRs and merges within scope. Avoid unrelated rewrites.
- Start from the relevant checkpoint and changed files. Read applicable instructions and docs once per revision. Expand searches when evidence warrants it. Prefer targeted file reads, filtered logs, APIs, scripts and batched independent checks over repeated browsing or large dumps.
- Automate repeatable builds, tests and summaries in existing workflows. Check existing runs before dispatch. Verify conclusions, assertions and actual artifacts. Reuse evidence only for identical relevant inputs when the gate permits. Refresh volatile state before writes.
- Do not create, replace, resume or enable scheduled AI tasks or background AI monitoring without explicit user authorization. Leave paused tasks paused. Prefer deterministic CI. If AI continuation is explicitly approved, prefer events, check for changes first, stay in scope, resume substantive work, suppress routine notifications and pause on completion, stalled retries or required intervention. Verify access and scheduling.
- Use bounded waits and backoff while CI runs. Finish independent work. Avoid rapid polling and duplicate runs. At execution limits, record a compact checkpoint with paths, commits, run/artifact IDs, hashes, evidence, blockers and next action. Keep sensitive details private. Resume from verified state. Ordinary chats do not keep working after a turn.
- Report concise changes, linked test results, failures, untested behavior and restart needs. Distinguish planned, built, tested, archived, staged, deployed and live-verified states. Never invent usage measurements or change models without verified capability.

## Resource pack compatibility

- Preserve assets, IDs and mappings. Check plugin references before renames or removals. Coordinate Java and Bedrock packs, Geyser mappings, MythicMobs, BetterHUD, textures, models, sounds, fonts, shaders and HUDs.
- Reconcile the latest pack with active, manual and pending changes before pack development. Verify actual supported versions. Validate archive structure, metadata, references, assets and client compatibility before publication. Keep build inputs reproducible and retain rollback versions.
- Automate real client delivery and feature-specific gameplay tests in isolation for affected behavior. Check acceptance, decline and download failures where relevant. Clearly identify manual visual, shader and alignment checks. Never claim headless verification of rendered appearance.
- Coordinate dependent plugin and pack activation. For authorized releases, verify published downloads, hashes and configured URLs including SHA-1. Back up originals and verify staged bytes by readback. Keep documentation and development files out of distributable packs.

## Release safeguards

- Coordinate with the authorized maintainer's plugin-side testing and deployment procedures. Consult those instructions before any server work. If unavailable, finish independent pack work and report the missing verification.
- For gameplay changes including configuration, require matching isolated Paper integration tests with real Java OP and non-OP clients, exact candidates, pinned dependencies and sanitized fixtures. Verify Bedrock connectivity before optional Geyser tests. Reproduce bugs, add missing cases, check permissions and regressions. A successful build alone cannot establish gameplay.
- Never use test bots on production, weaken authentication, bypass gates, stage failed changes or replay uncertain writes. Require explicit approval for destructive, irreversible, privileged or security changes. Never restart, stop or reinstall production. Verify after the owner's restart.
