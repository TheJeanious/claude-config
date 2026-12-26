## Observation: issue-queue needs bash 4.2+
- **Context**: /sync-claude on 2026-12-08, hooks/quality-gate.sh hook-tests
- **Finding**: skills/issue-queue/scripts uses `[[ -v ]]` (lib/session.sh) and
  `declare -ag` (lib/env.sh); macOS /bin/bash is 3.2 and no newer bash is
  installed, so its test suites fail and the driver cannot run here.
- **Impact**: the hook-tests gate stays red until bash 4.2+ is on PATH.
- **Confidence**: High for the syntax errors; not every failing check traced.
