# I13 offline existing-state reopen â€” preparation/review only

10 November 2026. Owner assignment relayed by MASTER; only this preparation file
written. No application/state API, Tk, client, approval or reuse was executed.
No network/socket/runtime/service/Git action. Preparation statically inspected
existing code and raw file hashes only. All future commands/actions below remain
UNRELEASED pending Verification, owner effort reconciliation and explicit approval.

The frozen inline command checks exact current application-source/I8 identities,
existing nonredirected fresh-profile root/database/artifact, exact source/artifact
hashes, read-only immutable SQLite quick_check and SummaryApp metadata/profile
binding before constructing the existing desktop with release=None. No initializer
or transport authorization creation. Requests button disabled; existing review/
approval/repeat controls remain deliberate owner actions. A missing/corrupt/mismatched
store stops, never initializes/replaces state. No live launcher/client injected.
The read-only startup metadata check does not approve or perform approved reuse.

Future command from ordinary nonadmin PowerShell OUTSIDE Codex, repository root
C:\Users\User\Project-Local, existing Python3.11+/Tk only; stop on missing prerequisite,
identity/hash/state error, never install/repair or run a live launcher:

```powershell
$offlineReopen = @'
from pathlib import Path
import hashlib,sqlite3
R=Path(r"C:\Users\User\Project-Local")
if Path.cwd().resolve()!=R: raise SystemExit("STOP: wrong repository directory")
EXPECTED = {'src/project_local/app.py': 'e9c443449e1929fd4b909ef77868e5056a9e247ddd6bb8cc2599facd554c0601', 'src/project_local/cancel_csv.py': '0cf56178731b741e4164517dba064daeb3577aa389a4b2966b3553c0c73dfd9c', 'src/project_local/checkpoint.py': '107ad72a55eebe158c90dae9fa2bbeea827a924bd8c2965b4086271176a05c1a', 'src/project_local/client.py': 'd4129a876345de76c37be632f24a02e783f768084ae9fb44b636b0bc3dee1bb6', 'src/project_local/csv_totals.py': '15e3b1ce59ea6b4643001250cf491d0002cede5b9f2a99805af8e04b7bd7e226', 'src/project_local/desktop.py': '59cb5e360af62490601032dac025984ee35fe2f3485dfa7c56458cf4c3880478', 'src/project_local/desktop_model.py': '7eb8c775c6224946fa8a01e26d7ab0175f5c59822dd1bed7df9147bc6a5420f5', 'src/project_local/handoff.py': 'a8658c4a34c7f85127fc520302e69912478720da3c5ee1df990de5d75c67538d', 'src/project_local/inspection_restore.py': 'b7b59fe1b328d290644362cdcebffb09852ef6b38ff9014a6c731e3074b56c1e', 'src/project_local/integrated_desktop.py': '6749ead42e542b3d0fc384f1377ef2e44ab1b9a9464ddf989e58b580c797df5c', 'src/project_local/integrated_model.py': '6fa2051ad1ff404fba387929036604f6520b3308014138c033b30e4bf5749dd8', 'src/project_local/lifecycle.py': 'c86f02e3c4489c3b64692ed932a4427e7885d920609289dddf8b901dd620dfdf', 'src/project_local/ollama.py': 'efb57edd1b3669ac9288a0fe97f02b7b193bd45e72d27f267ed214694dd685b1', 'src/project_local/owner_summary_02.py': '374eedf588881faf90ebb35c3ea4db2c8bea3c0e27e8e335297e4e6fcebd7caa', 'src/project_local/owner_version_diagnostic.py': '03d5c8464598058a5fd453ac40620e933cf523dc424236993946bfc88df6e1ce', 'src/project_local/owner_version_diagnostic_02.py': '3c3da0da4df2a63b4af512f422e2405d5d8bc31789465f3935494864106252af', 'src/project_local/procedure.py': '7c0e54f5895a754dc145a9dfbdb4ff876b91f298b9453af7c935321ed57b3a24', 'src/project_local/procedure_desktop.py': '1a57efeae58002f7ae1361a525eecd1fbf25e1af306c47f5de29455515bc3b35', 'src/project_local/receipts.py': '27c172a846d35e4b2173beeb15a9d1b513a1795a3adffa7cdbf4ec14f8c4cc44', 'src/project_local/receipt_desktop.py': '3ce9d52a34de68fe07183023e5b225fd2fc16cc66f61702701d303d6ca2ae9ad', 'src/project_local/restore_source.py': '21715c3788a16a109e4ba7e84571029aae09a23e8dbdec73fb2c52569e8a9c38', 'src/project_local/run_live_release.py': '94554e7ecd3ac0b4aa4b9347d5d70f06a6792bfcfd6287c0343ee6e188e92258', 'src/project_local/selection.py': 'f96c823bd67174b8b7258ec00f707588dc2375f6047b540a30021313d4d5c68c', 'src/project_local/summary_release.py': '45121fef4a89ab3515e75023d69b5d2157d0ba25dd23903881ef1b9806c685ed', 'src/project_local/summary_task.py': '800f0dceeca3640d2eee82fc5dd6540cdffe38ac9a9bb8f6a2018378ce65e04b', 'src/project_local/version_diagnostic.py': '7904834ef1d7b3143c2a074c0e11d20d81182976981270962b7dc21d14d4dfec', 'src/project_local/__init__.py': 'a5b2ea11815c8718ff4eff3478a2e371c9295461e23df9b3eb359abc2c7ad2bd', 'src/project_local/__main__.py': '6d00cb962b8123095d7ad66129f13d89ddfc5fbc63ab7cddcbb62d0808b5dec7', 'docs/architecture/decisions.md': '024f697c3edc825e3cced2d032286e4ea4d51791e20373c8b5c407f4193f833a', 'evidence/increment-7/reviewed-evidence.json': 'b26f13cb05a6e37a3dccc35afd2b53a2aa569a4f55bb4094acd204a49068ceed'}
for relative,expected in EXPECTED.items():
    path=R/relative
    if path.resolve()!=path or hashlib.sha256(path.read_bytes()).hexdigest()!=expected:
        raise SystemExit("STOP: source/pin mismatch")
from src.project_local.summary_release import Paths,FRESH_PROFILE
from src.project_local.summary_task import SummaryApp
from src.project_local.integrated_model import IntegratedBackend,IntegratedModel
from src.project_local.integrated_desktop import IntegratedWindow
paths=Paths(profile=FRESH_PROFILE)
if paths.root.resolve()!=paths.root or not paths.root.is_dir(): raise SystemExit("STOP: missing/redirected state")
db=paths.check(paths.summary/"state.sqlite3")
artifact=paths.check(paths.summary/(FRESH_PROFILE.task_id+".v1.md"))
source=R/"fixtures/synthetic/alice-meeting-v1.txt"
if not db.is_file() or not artifact.is_file(): raise SystemExit("STOP: existing state/artifact required")
for path,expected in [(artifact,"4947fe819c02166c01f0f0377056b3f92b90435732511ef23384bfef34c4ec93"),(source,"ab2f43a9f0b7aca3e63429fd8a30b5f153c9c8dab9bad22e0ebbda4ad39bb708")]:
    if path.resolve()!=path or hashlib.sha256(path.read_bytes()).hexdigest()!=expected: raise SystemExit("STOP: reviewed bytes differ")
with sqlite3.connect(db.as_uri()+"?mode=ro&immutable=1",uri=True) as check:
    if check.execute("PRAGMA quick_check").fetchall()!=[("ok",)]: raise SystemExit("STOP: corrupt state")
with __import__('contextlib').closing(SummaryApp(paths,readonly=True)) as app:
    row=app.latest("alice")
    if row["status"] not in ("draft","approved"): raise SystemExit("STOP: unexpected task status")
backend=IntegratedBackend(paths,release=None)
model=IntegratedModel(backend)
import tkinter as tk
window_root=tk.Tk()
window=IntegratedWindow(window_root,model)
window.buttons["Request totals"].configure(state="disabled")
window_root.mainloop()

'@
$offlineReopen | python -B -
```

Frozen Python payload SHA-256: b7601369454c62410ac959c9c88fb75a145a8b4875e9eb7559873126777d14b6
Python compile() passed for this exact payload WITHOUT execution. PowerShell
here-string syntax is checked separately without running the block.

Future owner steps, ONLY after separate release:
1. Record actual owner start/end, active minutes, passive waiting and assistance
   (unknown stays unknown). No owner effort is inferred/assigned by this report.
   Ensure no other window/action is writing this store, then use the command above.
2. Select alice, Task meeting-summary, input ALICE-MEETING-V1; Load saved status;
   choose task405a519e-df2a-4b85-8477-672b526068f4. Request remains disabled.
3. Review selected. Independently inspect all five fictional facts and provenance;
   verify displayed artifact4947fe819c02166c01f0f0377056b3f92b90435732511ef23384bfef34c4ec93
   and sourceab2f43a9f0b7aca3e63429fd8a30b5f153c9c8dab9bad22e0ebbda4ad39bb708.
   Maya400 units; Leo invitations20Oct2026; venue undecided; booking unassigned;
   next meeting22Oct2026. Stop on discrepancy. Nothing is approved automatically.
4. Only if personally satisfied AND separately authorized for approval: check
   personally reviewed exact bytes, type exactly "I reviewed and approve these exact bytes",
   deliberately press Set expiry +24h, inspect the UTC future expiry, then press
   Approve reviewed bytes ONCE. Selection changes invalidate pending review.
   Record actual expiry and result; no script auto-approval or fabricated observation.
5. Close normally after completion. Run the SAME offline command again only under
   the later walkthrough release; select same profile/task/input and Load saved
   status. Verify approved status/expiry persisted. Press Repeat approved once.
   Expected reused same ID/byte hash. Keep source/artifact/expiry unchanged.
   release=None supplies no GET/POST client; unavailable receipt counters remain
   unknown. Verification must compare existing captures/fences/counters rather
   than deriving zero from a label. No Request, live launcher, regenerated result,
   service change, new release or old-fence reset. Stop on failure/expiry/revocation.

Current artifact/source raw hashes match the two owner-supplied identities; both
I8 pins match current frozen source map below. No current SQLite open or lifecycle
API call was made. Existing-state raw file identities (for preservation review):

```json
{
  ".local/project-local/increment-13/meeting-live-20261110-02/meeting-summary-01/.writer.lock": "6e340b9cffb37a989ca544e6bb780a2c78901d3fb33738768511a30617afa01d",
  ".local/project-local/increment-13/meeting-live-20261110-02/meeting-summary-01/405a519e-df2a-4b85-8477-672b526068f4.v1.md": "4947fe819c02166c01f0f0377056b3f92b90435732511ef23384bfef34c4ec93",
  ".local/project-local/increment-13/meeting-live-20261110-02/meeting-summary-01/state.sqlite3": "bb91f33817d2254f99405834cd92f09fb82839418668d90f74ecf648b3c9006a",
  ".local/project-local/increment-13/meeting-live-20261110-02/releases/meeting-20261110-02.authorization.json": "c7fe095119ad3749dcd7a9ff18de1e5a60d93f33ddee02e5ef230eff54386732",
  ".local/project-local/increment-13/meeting-live-20261110-02/releases/meeting-20261110-02.closed.json": "409ae29f535cfd651bedbda1cb553c5d806efcf90549ce90eb95e1cd6430c3a6",
  ".local/project-local/increment-13/meeting-live-20261110-02/releases/meeting-20261110-02.generation-claimed.json": "e4cebe6d5bc442da46520a09ee6d24bfbe2612b7e2266836aabfbddc4433bf66",
  ".local/project-local/increment-13/meeting-live-20261110-02/releases/meeting-20261110-02.preflight-started.json": "e4cebe6d5bc442da46520a09ee6d24bfbe2612b7e2266836aabfbddc4433bf66",
  ".local/project-local/increment-13/meeting-live-20261110-02/releases/meeting-20261110-02.tags-claimed.json": "861af83a66e21bbe6c3a18a9189ffb1471d51678337d232e04c0d814f4bac522",
  ".local/project-local/increment-13/meeting-live-20261110-02/releases/meeting-20261110-02.version-claimed.json": "861af83a66e21bbe6c3a18a9189ffb1471d51678337d232e04c0d814f4bac522",
  ".local/project-local/increment-13/meeting-live-20261110-02/releases/meeting-20261110-02.http-evidence/generation.outcome.json": "267114df4bf41f1121df36838f5c25f5599fc1cd79a7e8b4be68851fc35f2723",
  ".local/project-local/increment-13/meeting-live-20261110-02/releases/meeting-20261110-02.http-evidence/tags.bin": "b003241dc53ce275105363a32fba2603eddad768b178695776630baf37c7fa99",
  ".local/project-local/increment-13/meeting-live-20261110-02/releases/meeting-20261110-02.http-evidence/tags.outcome.json": "7ecc8afd6664a1001f396f981cae1e73eb9e393aa199b8e03f3b4cbabece0a80",
  ".local/project-local/increment-13/meeting-live-20261110-02/releases/meeting-20261110-02.http-evidence/tags.transport.json": "1b4bb777b6dffba5b9e03c3736edf3521a66a72686c1fdfa4eb51810974f72ff",
  ".local/project-local/increment-13/meeting-live-20261110-02/releases/meeting-20261110-02.http-evidence/version.bin": "d8bb76d3ef4fb71e40d101eb0574909b0431672355fe2d99ac161a83c3354fc2",
  ".local/project-local/increment-13/meeting-live-20261110-02/releases/meeting-20261110-02.http-evidence/version.outcome.json": "122fb6fecfe1cbcdfbb4abb1dbda796d8b27b3074e6fbf1a9ee225cd064166b1",
  ".local/project-local/increment-13/meeting-live-20261110-02/releases/meeting-20261110-02.http-evidence/version.transport.json": "11009505937a5c285ccd5192baaf47cc81e7d7fe32c7edc270340e22560acd51",
  ".local/project-local/increment-13/meeting-live-20261110-02/meeting-summary-01/response-evidence/completion.json": "4d0d8262a4ff72a1c95b257660036758c51d25e0d83255d0139ee24a2d30292f",
  ".local/project-local/increment-13/meeting-live-20261110-02/meeting-summary-01/response-evidence/fields.json": "c776424418ab75f9677333825a62a3f09dd651e5847fb44b26dd9a62a48d00b7",
  ".local/project-local/increment-13/meeting-live-20261110-02/meeting-summary-01/response-evidence/preflight.json": "008274e4fe8edbd1201c86fdd980a38b11927095accb31e1a3b7e5b54e29ca3b",
  ".local/project-local/increment-13/meeting-live-20261110-02/meeting-summary-01/response-evidence/response.bin": "bd5b285d70f24b0ec30da137036e58427ab4e8a407ea0c34e5d2289d1bd5f67c",
  ".local/project-local/increment-13/meeting-live-20261110-02/meeting-summary-01/response-evidence/transport.json": "854dfb8d884b8e5e1bfc36960d9cb7d6eba48db194ffc4013f42a347274b3b51",
  ".local/project-local/increment-13/meeting-live-20261110-02/meeting-summary-01/response-evidence/validation-DRAFT_VALIDATED.json": "8a28569806397e90f6b47ba6aa56146a3a9016e036f34096282573ce5bdbd81b"
}
```

These files were rehashed unchanged after this document preparation. Historical
records and consumed fences are not edited. Source map is frozen inside the
command; no application code changes. No independent/owner reproduction, approval,
reuse or general savings claim. I4 limitations and unmet reproduction/full restore
remain. Static source inspection is not an executed walkthrough.

Time: start20:35:14 Toronto; charge2 active preparation minutes including static
checks/report/closing, within2-minute implementation target. Carry188 ->190/960;
including MASTER dispatch,3/5 phase minutes used,2 remain for Verification/MASTER,
less unrecorded effort. At most50 minutes before cumulative240 checkpoint LESS
unresolved owner effort. No estimate of owner effort supplied; accounting question
remains pending. STOP now for Verification; no future action released by this file.

Both frozen Python payload compilation and PowerShell block parsing passed without application/command execution. No Tk, store API, approval or reuse was run.
