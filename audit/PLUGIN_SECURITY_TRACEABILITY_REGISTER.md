# GridForge V2 — Plugin Security Traceability Register

**Issue:** #836 — Isolated Hot-Swappable Custom Plugin Containers  
**Implementation source:** `core/plugin_sdk/isolated_container.py`  
**Working contribution:** Panda repository, branch `panda/isolated-plugin-container-836-20261219`  
**Intended integration:** `SubhenduMishra29/GridForge`, PR #1696 integration branch  
**Disposition:** PARTIAL — source implementation only; not security accepted.

| Requirement | Source disposition | Remaining evidence/work |
|---|---|---|
| Separate worker process | Implemented in source using multiprocessing spawn | Cross-platform lifecycle acceptance |
| No live Application/Core/Qt/service objects across IPC | Implemented by JSON-only config/request boundary | Review plugin import side effects and deployment composition |
| Versioned, bounded IPC | Implemented with UTF-8 JSON bytes, protocol version, request IDs and size ceilings; no pickle payloads | Fuzz/negative protocol tests after tests are authorized |
| Startup and execution deadlines | Implemented; worker is terminated on timeout | Stress and shutdown race acceptance |
| Crash/error isolation | Worker errors return structured error envelope; parent detects IPC exit | Telemetry projection into canonical Application diagnostics |
| CPU/memory/open-file limits | Best-effort POSIX rlimits before plugin import | Windows Job Objects and OS-specific enforcement |
| Network isolation | Not implemented by this process supervisor | External network namespace/egress-deny policy required |
| Filesystem isolation / OS identity | Not implemented by this process supervisor | Dedicated low-privilege identity and filesystem allowlist required |
| Hot swap / lifecycle ownership | One container owns one worker and explicit shutdown; no parallel plugin manager | Integrate deployment/restart policy with canonical Application owner |
| Engineering mutation safety | Worker returns data only; caller must route mutations through Application | Define/approve per-plugin result schema and Application adapter |
| Trusted plugin compatibility | Existing EngineeringPluginHost and UI PluginManager unchanged | Regression review after tests authorized |

## Security decision

A separate Python process provides crash and timeout containment, but does not
constitute a complete sandbox for hostile Python code. It does not by itself
remove the process user's network/filesystem permissions or prevent native-code
escape. Therefore this tranche must not enable arbitrary third-party plugins
or be represented as production-safe untrusted-code execution. Production
enablement requires OS/container enforcement and security review.

## Verification boundary

Source and Git fetch-back only. No tests, imports, compilation, CI/workflows,
application startup, runtime, GUI or numerical checks were run. Issue #836
remains open and partial.
