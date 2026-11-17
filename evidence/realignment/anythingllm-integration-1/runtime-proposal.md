# Runtime proposal R1 â€” read-only installed metadata, NOT authorized execution

12 November 2026. Necessary next runtime gate for this package. Do NOT run during
offline preparation. Owner approval must explicitly cover the two Docker CLI
inspection invocations below, including bounded termination of only an owned
inspection CLI if it exceeds10s/output bound. No container/service is started,
stopped, recreated or modified. No Docker exec, environment/config/state/database
read, application HTTP request, listener, model request, download or installation.

Purpose: determine whether the historically named container and installed image
still exist, their status, image identity, published port bindings and mount
DESTINATIONS/types/writable flags only. Host mount sources, .Config.Env, whole
inspect JSON, logs, labels and credentials are explicitly excluded. Missing named
container/image, unexpected identities/mounts, CLI error, >16KiB output or timeout:
STOP with sanitized error class/code; no enumeration, retry, service start or probe.

Limits: at most2 Docker daemon read operations via CLI;10 seconds each including
process spawn accounting;16KiB stdout each; stderr discarded, exit code retained.
No HTTP GET/POST to AnythingLLM or Ollama:0. Generation:0. No admin rights or
execution-policy changes. A process-creation stall cannot be interrupted inside
Popen by this Python helper; elapsed over10s is a failed bound, never a pass.
Up to1s additional owned-CLI exit confirmation is allowed on failure; no result
over10s is accepted. The deadline kills only the spawned local inspect CLI, not Docker/containers or
model workers. This is a reviewable proposal, not an assertion that Docker exists.

After separate approval only, ordinary PowerShell at repository root could supply
this exact Python block to existing python -B -. Never substitute docker inspect
without --format or add Env/Source fields. Retain only this bounded whitelist.

```python
import json, re, subprocess, threading, time

def inspect_metadata(arguments):
    started = time.monotonic()
    process = subprocess.Popen(["docker", *arguments], stdout=subprocess.PIPE,
                               stderr=subprocess.DEVNULL)
    def stop_owned_cli():
        try:
            process.kill()
        except OSError:
            pass
    timer = threading.Timer(max(0.001, 10-(time.monotonic()-started)), stop_owned_cli)
    timer.daemon = True
    timer.start()
    try:
        raw = process.stdout.read(16385)
        if len(raw) > 16384:
            process.kill()
            raise RuntimeError("METADATA_OUTPUT_LIMIT")
        process.wait(timeout=max(0.001,10-(time.monotonic()-started)))
        elapsed = time.monotonic()-started
        if process.returncode != 0 or elapsed >= 10:
            error = RuntimeError("METADATA_EXIT_OR_DEADLINE")
            error.inspect_returncode = process.returncode
            raise error
        return json.loads(raw.decode("utf8")), elapsed
    finally:
        timer.cancel()
        timer.join()
        if process.poll() is None:
            stop_owned_cli()
            process.wait(timeout=1) # exit confirmation only, not another inspect
        process.stdout.close()

def run_inspection():
    container_format = '{"name":{{json .Name}},"image_id":{{json .Image}},"state":{{json .State.Status}},"port_bindings":{{json .HostConfig.PortBindings}},"mounts":[{{range $i,$m := .Mounts}}{{if $i}},{{end}}{"type":{{json $m.Type}},"destination":{{json $m.Destination}},"writable":{{json $m.RW}}}{{end}}]}'
    container, first_seconds = inspect_metadata(["container","inspect","--format",container_format,"project-local-candidate-a"])
    if container.get("name") != "/project-local-candidate-a" or not re.fullmatch(r"sha256:[0-9a-f]{64}",container.get("image_id","")):
        raise RuntimeError("UNEXPECTED_CONTAINER_IDENTITY")
    image_format = '{"id":{{json .Id}},"repo_digests":{{json .RepoDigests}},"architecture":{{json .Architecture}},"os":{{json .Os}}}'
    image, second_seconds = inspect_metadata(["image","inspect","--format",image_format,container["image_id"]])
    print(json.dumps({"container":container,"image":image,"elapsed_seconds":[first_seconds,second_seconds],"app_gets":0,"app_posts":0,"generation":0},sort_keys=True))

try:
    run_inspection()
except Exception as error:
    code = getattr(error, "inspect_returncode", None)
    print(json.dumps({"status":"blocked", "exception_class":type(error).__name__[:64],
                      "inspect_exit_code":code if type(code) is int else None,
                      "retry":False, "generation":0}))
    raise SystemExit(1)

```


The historical image digest5461782e7db41318a516925949a8f8366e258dd576411fca7961fe77dff054cc
is a comparison anchor, not current qualification or permission to pull it. Current
application/provider source/version cannot be proven from daemon image identity
alone. If R1 succeeds, return its values for a version-specific isolated-Development
activation/source-identity plan; do NOT automatically proceed to exec/HTTP/config.
New workspace in the old DB is prohibited; no historical .env/DB read/copy.

Later activation prerequisites, NOT released by R1:
- Reuse an existing qualified image only; otherwise stop, no pull/download.
- Fresh Development frontend storage/config under the assigned Development root,
  separate container/name/loopback port from historical state, no old DB/workspace.
- Verify per-workspace provider selection, disabled agents/tools/RAG/attachments,
  routing/fallback/helpers/retries, no auto downloads and no second generation.
- Bind a reviewed trusted single synthetic operator channel; prompt actor fields
  are never authentication. Broader user isolation remains unqualified.
- Implement/review a real bounded listener/connector activation only after exact
  port/address/egress plan. Current bridge is pure and starts no listener.
- Qualify an installed LOCAL token counter for the exact model/rendered prompt.
  SIMULATED test counters/approvals must not promote to LIVE authority. No model
  request while token accounting, request admission or approvals are unqualified.
- Compare coordinator output bytes with actual AnythingLLM display/storage and
  measure frontend/provider/helper requests, SDK retries and all model calls.
  An SSE fixture is not this runtime qualification.

R1 itself grants no summary/model generation, frontend state modification or full
system acceptance. Preserve both I8 pins and all historical evidence/fences.

## Dated correction — 12 November 2026

Verification identified an obsolete duplicated Python block/fence in the prior
presentation. The final documented command was invalid despite the earlier
helper-string syntax check. No command was executed. This correction retains the
newer sanitized-wrapper implementation byte for byte, removes only the obsolete
duplicate and closes its fence. Verification's original finding and the prior
manifest are unchanged; they preserve the defect history.

Prior defective document SHA-256: 814a113fa33a6a6fd8ca032ec13ed789ea1755244048966794dad7ac4c78b8ea

The ACTUAL final fenced block was extracted from this document and ast.parse
passed without imports/execution. Exactly one Python block/two formatted inspect
call sites remain. Whitelist and 10-second/16-KiB limits, owned-CLI cleanup/exit
confirmation, zero app/model requests and all execution gates are unchanged.
Authoritative extracted command SHA-256: 281682e6b647f99bedcf226cda3b77590471c273e2b18da3948ecdcf2d2e3273

Correction charge:2 active minutes including reading/fix/static checks/reporting,
within the4-minute cap. Carry73 ->75/480 known plus unresolved earlier preparation,
BEFORE any separate MASTER closeout. Nominal45 minutes to120-minute checkpoint
LESS unresolved effort; no checkpoint-capacity guarantee. Stop for Verification;
no Docker/model/network/Git action or application/shared-record edit performed.
