"""Immutable-run scaffolding and output provenance for research experiments."""
from contextlib import redirect_stdout, redirect_stderr
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import importlib.metadata
import json
import platform
import os
import resource
import shutil
import sys
import traceback
import subprocess


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def dump(path, data):
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False)+"\n")


class Tee:
    def __init__(self, *streams):
        self.streams = streams

    def write(self, text):
        for s in self.streams:
            s.write(text)
            s.flush()

    def flush(self):
        for s in self.streams:
            s.flush()


def execute_run(root, folder, run_id, config, preregistration, work):
    root = Path(root).resolve()
    run = root/"research/experiments"/folder/"runs"/run_id
    if run.exists():
        raise FileExistsError(f"Run already exists; use a new run_id: {run}")
    for sub in ("theory_snapshot", "logs", "metrics", "artifacts", "figures"):
        (run/sub).mkdir(parents=True)
    theory_names = [p.name for p in sorted((root/"research").glob("[0-9][0-9]_*.md"))]
    for name in theory_names:
        shutil.copy2(root/"research"/name, run/"theory_snapshot"/name)
    shutil.copy2(root/"research/references/source_manifest.json",
                 run/"theory_snapshot/source_manifest.json")
    for pdf in (root/"research/references").glob("*.pdf"):
        shutil.copy2(pdf, run/"theory_snapshot"/pdf.name)
    shutil.copytree(root/"src", run/"artifacts/code_snapshot/src",
                    ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copytree(root/"scripts", run/"artifacts/code_snapshot/scripts",
                    ignore=shutil.ignore_patterns("__pycache__"))
    (run/"preregistration.md").write_text(preregistration)
    (run/"report.md").write_text(preregistration+"\n\n## 运行结果\n\n尚未执行。\n")
    dump(run/"config.json", config)
    started = datetime.now(timezone.utc).isoformat()
    provenance = {
        "run_id":run_id, "started_at_utc":started,
        "command":sys.argv, "python":sys.version,
        "platform":platform.platform(), "cpu_count":os.cpu_count(),
        "thread_environment":{k:os.environ.get(k) for k in
                              ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS")},
        "dependencies":{n:importlib.metadata.version(n) for n in ("numpy","scipy","matplotlib")},
        "code_commit":None,
        "code_provenance":"Uncommitted code archived verbatim before execution",
        "upstream_commit":"2d379f1c3981e17f0f01eebacc472bf0c9878a31",
        "upstream_zip_sha256":sha256(root/"reference/upstream_3D.zip"),
        "input_mesh_hashes":{n:sha256(root/"reference/matlab_3d"/n)
                             for n in ("T.mat","Vp.mat","Fb.mat","Edge.mat")},
    }
    try:
        provenance["code_commit"]=subprocess.check_output(
            ["git","rev-parse","HEAD"],cwd=root,text=True,stderr=subprocess.DEVNULL).strip()
        provenance["git_worktree_status"]=subprocess.check_output(
            ["git","status","--porcelain"],cwd=root,text=True)
        provenance["code_provenance"]="Git base plus verbatim source snapshot before execution"
        patch=subprocess.check_output(["git","diff","HEAD","--","src","scripts"],cwd=root)
        (run/"artifacts/working_code.diff").write_bytes(patch)
    except (subprocess.CalledProcessError,FileNotFoundError):
        pass
    try:
        provenance["dependencies"]["torch"]=importlib.metadata.version("torch")
    except importlib.metadata.PackageNotFoundError:
        pass
    provenance["input_artifacts"]={
        name:sha256(root/name) for name in config.get("input_artifacts",[])}
    dump(run/"provenance.json", provenance)
    snapshot = {str(p.relative_to(run)):sha256(p)
                for parent in ("theory_snapshot","artifacts/code_snapshot")
                for p in (run/parent).rglob("*") if p.is_file()}
    dump(run/"snapshot_manifest.json", snapshot)
    dump(run/"status.json", {"state":"running", "started_at_utc":started})
    success = False
    with (run/"logs/stdout.log").open("w") as out, (run/"logs/stderr.log").open("w") as err:
        with redirect_stdout(Tee(sys.stdout,out)), redirect_stderr(Tee(sys.stderr,err)):
            try:
                result, narrative = work(run, config)
                dump(run/"metrics/summary.json",result)
                (run/"report.md").write_text(preregistration+"\n\n"+narrative)
                success = True
            except BaseException:
                traceback.print_exc()
                with (run/"report.md").open("a") as f:
                    f.write("\n\n运行失败。完整异常见 logs/stderr.log；配置与理论快照已保留。\n")
                raise
            finally:
                provenance["peak_rss_kib"]=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
                dump(run/"provenance.json",provenance)
                dump(run/"status.json", {
                    "state":"completed" if success else "failed",
                    "started_at_utc":started,
                    "ended_at_utc":datetime.now(timezone.utc).isoformat()})
                files = {str(p.relative_to(run)):sha256(p) for p in run.rglob("*")
                         if p.is_file() and p.name!="output_manifest.json"}
                dump(run/"output_manifest.json",files)
    return run
