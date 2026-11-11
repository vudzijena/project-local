"""Default-off fresh I13 owner desktop launcher; no startup generation."""
import argparse
from datetime import datetime,timedelta,timezone
import hashlib
from pathlib import Path
import sys
from .app import Blocked,ROOT,SOURCE_SHA256
from . import summary_release as s

EXPECTED_SOURCES = {'docs/architecture/decisions.md': '024f697c3edc825e3cced2d032286e4ea4d51791e20373c8b5c407f4193f833a', 'evidence/increment-7/reviewed-evidence.json': 'b26f13cb05a6e37a3dccc35afd2b53a2aa569a4f55bb4094acd204a49068ceed', 'fixtures/synthetic/alice-meeting-v1.txt': 'ab2f43a9f0b7aca3e63429fd8a30b5f153c9c8dab9bad22e0ebbda4ad39bb708', 'fixtures/synthetic/increment-2/supplies-v1.csv': '0ae2ed0ea7407b93f46f9af69d7487abe89fa06033633d7f9ba49a08e2da579c', 'fixtures/synthetic/increment-7/office-v1.csv': '01e3b2c068144517ff8349b19e4ec8540f971545d3b0ea579d099373bb7ff52d', 'src/project_local/__init__.py': 'a5b2ea11815c8718ff4eff3478a2e371c9295461e23df9b3eb359abc2c7ad2bd', 'src/project_local/__main__.py': '6d00cb962b8123095d7ad66129f13d89ddfc5fbc63ab7cddcbb62d0808b5dec7', 'src/project_local/app.py': 'e9c443449e1929fd4b909ef77868e5056a9e247ddd6bb8cc2599facd554c0601', 'src/project_local/cancel_csv.py': '0cf56178731b741e4164517dba064daeb3577aa389a4b2966b3553c0c73dfd9c', 'src/project_local/checkpoint.py': '107ad72a55eebe158c90dae9fa2bbeea827a924bd8c2965b4086271176a05c1a', 'src/project_local/client.py': 'd4129a876345de76c37be632f24a02e783f768084ae9fb44b636b0bc3dee1bb6', 'src/project_local/csv_totals.py': '15e3b1ce59ea6b4643001250cf491d0002cede5b9f2a99805af8e04b7bd7e226', 'src/project_local/desktop.py': '59cb5e360af62490601032dac025984ee35fe2f3485dfa7c56458cf4c3880478', 'src/project_local/desktop_model.py': '7eb8c775c6224946fa8a01e26d7ab0175f5c59822dd1bed7df9147bc6a5420f5', 'src/project_local/handoff.py': 'a8658c4a34c7f85127fc520302e69912478720da3c5ee1df990de5d75c67538d', 'src/project_local/inspection_restore.py': 'b7b59fe1b328d290644362cdcebffb09852ef6b38ff9014a6c731e3074b56c1e', 'src/project_local/integrated_desktop.py': '6749ead42e542b3d0fc384f1377ef2e44ab1b9a9464ddf989e58b580c797df5c', 'src/project_local/integrated_model.py': '6fa2051ad1ff404fba387929036604f6520b3308014138c033b30e4bf5749dd8', 'src/project_local/lifecycle.py': 'c86f02e3c4489c3b64692ed932a4427e7885d920609289dddf8b901dd620dfdf', 'src/project_local/ollama.py': 'efb57edd1b3669ac9288a0fe97f02b7b193bd45e72d27f267ed214694dd685b1', 'src/project_local/owner_version_diagnostic.py': '03d5c8464598058a5fd453ac40620e933cf523dc424236993946bfc88df6e1ce', 'src/project_local/owner_version_diagnostic_02.py': '3c3da0da4df2a63b4af512f422e2405d5d8bc31789465f3935494864106252af', 'src/project_local/procedure.py': '7c0e54f5895a754dc145a9dfbdb4ff876b91f298b9453af7c935321ed57b3a24', 'src/project_local/procedure_desktop.py': '1a57efeae58002f7ae1361a525eecd1fbf25e1af306c47f5de29455515bc3b35', 'src/project_local/receipt_desktop.py': '3ce9d52a34de68fe07183023e5b225fd2fc16cc66f61702701d303d6ca2ae9ad', 'src/project_local/receipts.py': '27c172a846d35e4b2173beeb15a9d1b513a1795a3adffa7cdbf4ec14f8c4cc44', 'src/project_local/restore_source.py': '21715c3788a16a109e4ba7e84571029aae09a23e8dbdec73fb2c52569e8a9c38', 'src/project_local/run_live_release.py': '94554e7ecd3ac0b4aa4b9347d5d70f06a6792bfcfd6287c0343ee6e188e92258', 'src/project_local/selection.py': 'f96c823bd67174b8b7258ec00f707588dc2375f6047b540a30021313d4d5c68c', 'src/project_local/summary_release.py': '45121fef4a89ab3515e75023d69b5d2157d0ba25dd23903881ef1b9806c685ed', 'src/project_local/summary_task.py': '800f0dceeca3640d2eee82fc5dd6540cdffe38ac9a9bb8f6a2018378ce65e04b', 'src/project_local/version_diagnostic.py': '7904834ef1d7b3143c2a074c0e11d20d81182976981270962b7dc21d14d4dfec'}


def offline_checks():
    if sys.version_info < (3,11) or Path.cwd().resolve()!=ROOT:
        raise Blocked("Existing Python3.11+ and exact repository root required.")
    for relative,expected in EXPECTED_SOURCES.items():
        path=ROOT/relative
        if path.resolve()!=path or hashlib.sha256(path.read_bytes()).hexdigest()!=expected:
            raise Blocked("Reviewed source/pin mismatch; stop.")
    paths=s.Paths(profile=s.FRESH_PROFILE)
    if paths.root.exists() or paths.root.is_symlink() or paths.root.resolve()!=paths.root:
        raise Blocked("Fresh release path colliding/redirected; no retry.")
    if not paths.root.parent.is_dir() or paths.root.parent.resolve()!=paths.root.parent:
        raise Blocked("Missing/redirected parent; no setup.")
    return paths


def authorization(paths,now):
    return {"release_id":paths.profile.release_id,"task_id":paths.profile.task_id,
            "source_sha256":SOURCE_SHA256,"prompt_sha256":s.PROMPT_SHA,
            "payload_sha256":s.PAYLOAD_SHA,"context":s.context(paths),
            "ceilings":{"version_get":1,"tags_get":1,"generation_post":1},
            "authority":"Owner explicit launcher command after separate live release; transport only, no result approval; owner-reported nonadmin PowerShell outside Codex",
            "expires":(now+timedelta(minutes=30)).isoformat()}


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--owner-execute',action='store_true')
    parser.add_argument('--confirm',default='')
    args=parser.parse_args(argv)
    if not args.owner_execute or args.confirm!='ONE MEETING REQUEST ONLY':
        print('OFF: separate owner live release and exact confirmation required.')
        return 1
    root=None
    try:
        paths=offline_checks()
        import tkinter as tk
        from .integrated_model import IntegratedBackend,IntegratedModel
        from .integrated_desktop import IntegratedWindow
        root=tk.Tk() # GUI prerequisite first; no request/transport/state creation.
        paths.root.mkdir(exist_ok=False)
        paths.releases.mkdir(exist_ok=False)
        release=s.Release(paths,live_enabled=True)
        release.write(paths.claim('authorization'),authorization(paths,datetime.now(timezone.utc)),8192)
        model=IntegratedModel(IntegratedBackend(paths,release=release))
        IntegratedWindow(root,model)
        print('Fresh transport release recorded. Select alice / meeting-summary, then Request selected task ONCE. Draft is unapproved. No startup request.')
        root.mainloop()
    except Exception:
        if root is not None:
            root.destroy()
        print('STOP: prerequisite/state/GUI error; retain files, no retry or workaround.',file=sys.stderr)
        return 1
    return 0


if __name__=='__main__':
    sys.exit(main())
