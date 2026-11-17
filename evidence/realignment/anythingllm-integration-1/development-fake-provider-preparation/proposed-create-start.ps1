# PREPARATION ONLY. Unresolved gates require a new review; do not remove this stop.
throw 'BLOCKED: source/runtime/network/bypass qualification incomplete; no owner activation release'
# preflight_create
& 'docker' 'create' '--pull=never' '--read-only' '--cap-drop=ALL' '--security-opt=no-new-privileges' '--no-healthcheck' '--user=1000:1000' '--cpus=1' '--memory=2g' '--pids-limit=128' '--tmpfs=/tmp:rw,noexec,nosuid,size=64m,uid=1000,gid=1000' '--name' 'skarva-i1-fake-20261112-01-preflight' '--network=none' '--mount' 'type=bind,source=C:/Users/User/Project-Local/.local/project-local/skarva-development/anythingllm-integration-1/development-fake-provider-preparation/code,target=/opt/qualification,readonly' '--entrypoint=/bin/sh' 'sha256:5461782e7db41318a516925949a8f8366e258dd576411fca7961fe77dff054cc' '/opt/qualification/preflight.sh'
if ($LASTEXITCODE -ne 0) { throw 'STOP: no retry or alternate resource' }
# preflight_start
& 'docker' 'start' '--attach' 'skarva-i1-fake-20261112-01-preflight'
if ($LASTEXITCODE -ne 0) { throw 'STOP: no retry or alternate resource' }
# network_create
& 'docker' 'network' 'create' '--driver=bridge' '--internal' '--label' 'skarva.activation=skarva-anythingllm-dev-fake-2026-11-12-01' 'skarva-i1-fake-20261112-01-internal'
if ($LASTEXITCODE -ne 0) { throw 'STOP: no retry or alternate resource' }
# frontend_create
& 'docker' 'create' '--pull=never' '--read-only' '--cap-drop=ALL' '--security-opt=no-new-privileges' '--no-healthcheck' '--user=1000:1000' '--cpus=1' '--memory=2g' '--pids-limit=128' '--tmpfs=/tmp:rw,noexec,nosuid,size=64m,uid=1000,gid=1000' '--name' 'skarva-i1-fake-20261112-01-ui' '--network' 'skarva-i1-fake-20261112-01-internal' '--publish=127.0.0.1:3002:3001' '--mount' 'type=bind,source=C:/Users/User/Project-Local/.local/project-local/skarva-development/anythingllm-integration-1/development-fake-provider-preparation/code,target=/opt/qualification,readonly' '--mount' 'type=volume,source=skarva-i1-fake-20261112-01-ui-state,target=/app/server/storage' '--mount' 'type=volume,source=skarva-i1-fake-20261112-01-coordinator-state,target=/opt/qualification/skarva/.local/project-local/skarva-development/anythingllm-integration-1/state' '--mount' 'type=bind,source=C:/Users/User/Project-Local/.local/project-local/skarva-development/anythingllm-integration-1/activations/skarva-anythingllm-dev-fake-2026-11-12-01/config/anythingllm.env,target=/app/server/.env' '--entrypoint=/bin/sh' 'sha256:5461782e7db41318a516925949a8f8366e258dd576411fca7961fe77dff054cc' '/opt/qualification/activation-gate.sh'
if ($LASTEXITCODE -ne 0) { throw 'STOP: no retry or alternate resource' }
# frontend_start
& 'docker' 'start' 'skarva-i1-fake-20261112-01-ui'
if ($LASTEXITCODE -ne 0) { throw 'STOP: no retry or alternate resource' }
