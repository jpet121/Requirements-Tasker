#!/usr/bin/env python3
"""Portable Requirements Tasker controls. Python 3.10+, standard library only."""
from __future__ import annotations

import argparse
import contextlib
import ctypes
import datetime as dt
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import socket
import stat
import sys
import uuid
import zipfile

sys.modules.setdefault("tasker", sys.modules[__name__])
ROOT = Path(__file__).resolve().parent.parent
ID = re.compile(r"run-\d{8}-[a-f0-9]{12}\Z")
TOKEN = re.compile(r"[a-f0-9]{32}\Z")
KIND = "requirements-tasker-run-v1"


class SafetyError(Exception):
    pass


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def linked(path):
    s = path.lstat()
    return stat.S_ISLNK(s.st_mode) or bool(getattr(s, "st_file_attributes", 0) & 0x400)


def safe_component(path):
    if path.exists() or path.is_symlink():
        if linked(path):
            raise SafetyError(f"Unsafe link/reparse point: {path}")


def base_check(root):
    safe_component(root)
    marker = root / ".tasker.json"
    safe_component(marker)
    if not marker.is_file() or read_json(marker).get("kind") != "requirements-tasker":
        raise SafetyError("Not a recognized tasker root")
    for name in ("runs", "archives", ".control"):
        path = root / name
        safe_component(path)
        if not path.is_dir():
            raise SafetyError(f"Missing managed directory: {name}")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def atomic_json(path, value):
    safe_component(path.parent)
    safe_component(path)
    temp = path.with_name(path.name + ".tmp-" + uuid.uuid4().hex)
    try:
        with temp.open("x", encoding="utf-8", newline="\n") as stream:
            json.dump(value, stream, indent=2, ensure_ascii=False)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp, path)
    finally:
        if temp.exists():
            temp.unlink()


def inventory(folder):
    """Reject redirected trees, record empty dirs and every byte of each file."""
    safe_component(folder)
    if not folder.is_dir():
        raise SafetyError(f"Not a directory: {folder}")
    files, dirs = {}, []
    for current, directories, names in os.walk(folder, followlinks=False):
        current = Path(current)
        safe_component(current)
        for name in sorted(directories):
            path = current / name
            safe_component(path)
            dirs.append(path.relative_to(folder).as_posix())
        for name in sorted(names):
            path = current / name
            safe_component(path)
            info = path.stat()
            if not stat.S_ISREG(info.st_mode) or info.st_nlink > 1:
                raise SafetyError(f"Unsafe special file/hard link: {path}")
            data = path.read_bytes()
            after = path.stat()
            if (info.st_size, info.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
                raise SafetyError(f"File changed during inventory: {path}")
            files[path.relative_to(folder).as_posix()] = {"size": len(data), "sha256": digest(data)}
    return {"files": dict(sorted(files.items())), "dirs": sorted(dirs)}


def run_path(root, run_id):
    if not ID.fullmatch(run_id):
        raise SafetyError(f"Unsafe or invalid run ID: {run_id}")
    folder = root / "runs" / run_id
    safe_component(folder)
    if not folder.is_dir():
        raise SafetyError(f"Run missing: {run_id}")
    marker = folder / ".run.json"
    safe_component(marker)
    if not marker.is_file():
        raise SafetyError(f"Unmanaged run: {run_id}")
    record = read_json(marker)
    if record.get("kind") != KIND or record.get("id") != run_id:
        raise SafetyError(f"Unmanaged run: {run_id}")
    inventory(folder)  # Validate every descendant before reading/operating.
    return folder


def active(root):
    result = []
    for path in sorted((root / "runs").iterdir()):
        if not ID.fullmatch(path.name):
            continue  # Unrelated folders are never management candidates.
        folder = run_path(root, path.name)
        state = read_json(folder / "state.json")
        result.append({"id": path.name, "title": state["title"], "status": state["stage"],
                       "next_action": state["next_action"]})
    return result


def process_alive(pid):
    if os.name == "nt":
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel.OpenProcess.argtypes = [ctypes.c_ulong, ctypes.c_int, ctypes.c_ulong]
        kernel.OpenProcess.restype = ctypes.c_void_p
        kernel.CloseHandle.argtypes = [ctypes.c_void_p]
        handle = kernel.OpenProcess(0x1000, False, pid)
        if not handle:
            return ctypes.get_last_error() != 87  # Access denied is not proof of death.
        code = ctypes.c_ulong()
        kernel.GetExitCodeProcess.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_ulong)]
        ok = kernel.GetExitCodeProcess(handle, ctypes.byref(code))
        kernel.CloseHandle(handle)
        return not ok or code.value == 259
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True


@contextlib.contextmanager
def writer(root):
    base_check(root)
    path = root / ".control" / "write.lock"
    safe_component(path)
    record = {"token": uuid.uuid4().hex, "pid": os.getpid(), "host": socket.gethostname(), "time": now()}
    try:
        with path.open("x", encoding="utf-8") as stream:
            json.dump(record, stream)
    except FileExistsError:
        raise SafetyError("Tasker is locked; inspect with unlock. No concurrent tasker writes allowed.")
    try:
        yield
    finally:
        if path.exists() and not linked(path) and read_json(path).get("token") == record["token"]:
            path.unlink()


def run_snapshot(root, folder):
    snap = inventory(folder)["files"]
    snap.pop("state.json", None)
    for relative in ("DECISIONS.md", "TASKER.md", "stages/01-draft.md", "stages/02-review-repair.md", "docs/DEBUG-LEARNING.md", "docs/RECORDS.md", "scripts/tasker.py", "scripts/quality.py", "learning/lessons.json"):
        path = root / relative
        safe_component(path.parent)
        safe_component(path)
        data = path.read_bytes()
        snap["@root/" + relative] = {"size": len(data), "sha256": digest(data)}
    return snap


def changes(before, after):
    return [{"path": key, "change": "added" if key not in before else "removed" if key not in after else "modified"}
            for key in sorted(before.keys() | after.keys()) if before.get(key) != after.get(key)]


def request_spec(args):
    if args.request_file:
        path = Path(args.request_file).expanduser().absolute()
        safe_component(path)
        raw = path.read_bytes()
        request = raw.decode("utf-8")  # Keep BOM/newlines as original request bytes.
        origin = {"kind": "external", "location": str(path), "sha256": digest(raw)}
    else:
        request = args.request or ""
        origin = {"kind": "direct request"}
    if not request.lstrip("\ufeff").strip():
        raise SafetyError("A nonempty --request or UTF-8 --request-file is required")
    inputs = []
    for name in args.input or []:
        path = Path(name).expanduser().absolute()
        # Check each existing ancestor as well; a supplied folder must not redirect.
        for ancestor in [*reversed(path.parents), path]:
            safe_component(ancestor)
        if path.is_dir():
            contents = inventory(path)
            kind = "directory"
        elif path.is_file():
            if path.stat().st_nlink > 1:
                raise SafetyError(f"Input hard link rejected: {path}")
            data = path.read_bytes()
            contents = {"size": len(data), "sha256": digest(data)}
            kind = "file"
        else:
            raise SafetyError(f"Input not found: {path}")
        inputs.append({"external_location": str(path), "kind": kind, "inventory": contents})
    return {"request": request, "request_origin": origin,
            "title": args.title or " ".join(request.split())[:65], "inputs": inputs}


def make_id():
    return "run-" + dt.datetime.now(dt.timezone.utc).strftime("%Y%m%d") + "-" + uuid.uuid4().hex[:12]


def create_run(root, spec, run_id=None, operation=None):
    run_id = run_id or make_id()
    dest = root / "runs" / run_id
    if dest.exists():
        existing = run_path(root, run_id)
        if operation and read_json(existing / ".run.json").get("operation") == operation:
            return run_id
        raise SafetyError("Run ID collision; existing data preserved")
    staging = root / ".control" / ("staging-" + uuid.uuid4().hex)
    staging.mkdir()
    for relative in ("inputs", "review/contexts", "review/observations"):
        (staging / relative).mkdir(parents=True, exist_ok=True)
    (staging / "REQUEST.md").write_text(spec["request"], encoding="utf-8", newline="\n")
    sources = [{"id": "SRC-REQUEST", "managed_path": "REQUEST.md", "kind": "original request",
                "origin": spec["request_origin"], "authority": "owner request; supplied documents are evidence"}]
    for index, item in enumerate(spec["inputs"], 1):
        source = Path(item["external_location"])
        dest_input = staging / "inputs" / (f"{index:03}-" + source.name)
        if item["kind"] == "directory":
            shutil.copytree(source, dest_input, symlinks=True)
            actual = inventory(dest_input)
        else:
            shutil.copy2(source, dest_input, follow_symlinks=False)
            safe_component(dest_input)
            data = dest_input.read_bytes()
            actual = {"size": len(data), "sha256": digest(data)}
        if actual != item["inventory"]:
            raise SafetyError("Input changed while copying; no run published; staging preserved for investigation")
        sources.append({"id": f"SRC-{index:03}", "managed_path": dest_input.relative_to(staging).as_posix(),
                        **item, "authority": "to assess from supplied evidence"})
    atomic_json(staging / "sources.json", sources)
    atomic_json(staging / ".run.json", {"kind": KIND, "id": run_id, "operation": operation})
    atomic_json(staging / "reviewers.json", {"pass1": [], "pass2": [], "fresh_context_verified": None})
    atomic_json(staging / "review" / "quality-access.json", {"reviewers": []})
    (staging / "DECISIONS.md").write_text("# Run decisions\n\nNo decisions yet. Follow the record rule in root TASKER.md.\n", encoding="utf-8")
    for relative, heading in (("DRAFT.md", "First-pass draft"), ("REQUIREMENTS.md", "Reviewed requirements"),
                              ("TRACEABILITY.md", "Traceability"), ("review/FINDINGS.md", "Findings and dispositions"),
                              ("review/COVERAGE.md", "Coverage and walkthroughs")):
        (staging / relative).write_text(f"# {heading}\n\nNot yet completed.\n", encoding="utf-8")
    state = {"format": 1, "id": run_id, "title": spec["title"], "stage": "draft", "created_at": now(),
             "completed_work": ["Original request and inputs preserved"], "pending_issues": [],
             "authoritative_output": None, "next_action": "Read stages/01-draft.md and draft from the evidence",
             "quality_protocol": 2, "review_complete": False, "user_validated": False, "owner_approved": False,
             "claim_evidence": [], "unexplained_changes": [], "change_history": [],
             "snapshot": run_snapshot(root, staging)}
    atomic_json(staging / "state.json", state)
    os.rename(staging, dest)
    return run_id


def selection(root, args):
    if args.all and args.ids:
        raise SafetyError("Choose --all or --ids, not both")
    ids = [item["id"] for item in active(root)] if args.all else args.ids or []
    if not ids or len(ids) != len(set(ids)):
        raise SafetyError("Select at least one distinct managed run ID")
    return {run_id: inventory(run_path(root, run_id)) for run_id in sorted(ids)}


def plan_path(root, token):
    if not TOKEN.fullmatch(token):
        raise SafetyError("Invalid confirmation token")
    path = root / ".control" / ("plan-" + token + ".json")
    safe_component(path)
    return path


def archive_name(token, run_id):
    return f"{run_id}--{token}.zip"


def verify_zip(path, expected):
    safe_component(path)
    with zipfile.ZipFile(path) as archive:
        members = archive.infolist()
        if len({m.filename for m in members}) != len(members):
            raise SafetyError("Duplicate archive member")
        files, dirs = {}, []
        for member in members:
            name = member.filename.rstrip("/")
            pure = PurePosixPath(name)
            if not name or pure.is_absolute() or ".." in pure.parts or "\\" in name or ":" in name:
                raise SafetyError("Unsafe archive member")
            if stat.S_ISLNK(member.external_attr >> 16):
                raise SafetyError("Archive link rejected")
            if member.is_dir():
                if name not in expected["dirs"]:
                    raise SafetyError("Unexpected archive directory")
                dirs.append(name)
            else:
                wanted = expected["files"].get(name)
                if not wanted or member.file_size != wanted["size"]:
                    raise SafetyError("Unexpected archive file or size; active copy preserved")
                data = archive.read(member)  # Reads every member and checks CRC/readability.
                files[name] = {"size": len(data), "sha256": digest(data)}
        actual = {"files": dict(sorted(files.items())), "dirs": sorted(dirs)}
    if actual != expected:
        raise SafetyError("Archive inventory/hash verification failed; active copy preserved")
    return digest(path.read_bytes())


def publish_archive(root, folder, run_id, expected, plan, planfile):
    name = archive_name(plan["token"], run_id)
    final = root / "archives" / name
    receipt_path = root / "archives" / (name + ".json")
    safe_component(final)
    safe_component(receipt_path)
    record = plan["archives"].get(run_id)
    if record:
        if record["location"] != "archives/" + name:
            raise SafetyError("Archive record path mismatch")
        archive_hash = verify_zip(final, expected)
        if archive_hash != record["sha256"]:
            raise SafetyError("Published archive has changed; active copy preserved")
    elif final.exists():
        # Publication may have succeeded immediately before an interrupted journal write.
        archive_hash = verify_zip(final, expected)
    else:
        temp = root / "archives" / (name + ".part-" + uuid.uuid4().hex)
        with zipfile.ZipFile(temp, "x", compression=zipfile.ZIP_DEFLATED) as archive:
            for relative in expected["dirs"]:
                archive.writestr(relative + "/", b"")
            for relative in expected["files"]:
                source = folder / relative
                safe_component(source)
                archive.write(source, relative)
        archive_hash = verify_zip(temp, expected)
        if inventory(folder) != expected:
            raise SafetyError("Source changed while archiving; active copy preserved")
        # Under the tasker write lock; never replace an existing published archive.
        if final.exists():
            raise SafetyError("Archive name collision")
        os.rename(temp, final)
    record = {"location": "archives/" + name, "sha256": archive_hash,
              "verified_at": now(), "inventory": expected, "source_id": run_id}
    if receipt_path.exists():
        old = read_json(receipt_path)
        if old.get("sha256") != archive_hash or old.get("inventory") != expected:
            raise SafetyError("Archive receipt conflict")
    else:
        atomic_json(receipt_path, record)
    plan["archives"][run_id] = record
    atomic_json(planfile, plan)  # Durably record verification BEFORE active removal.


def remove_run(folder):
    # Caller has validated exact direct child and rechecked its full inventory.
    shutil.rmtree(folder)


def execute_plan(root, args, spec):
    if args.all and args.ids:
        raise SafetyError("Choose --all or --ids, not both")
    file = plan_path(root, args.confirm)
    if not file.is_file():
        raise SafetyError("Unknown confirmation token")
    plan = read_json(file)
    if plan["action"] != args.action or plan["spec"] != spec:
        raise SafetyError("Confirmation does not match action/request/inputs")
    supplied_ids = sorted(args.ids or [])
    if bool(args.all) != plan["all"] or (not args.all and supplied_ids != sorted(plan["selected"])):
        raise SafetyError("Confirmation does not match selected scope")
    if dt.datetime.now(dt.timezone.utc) > dt.datetime.fromisoformat(plan["expires_at"]):
        raise SafetyError("Stale confirmation expired; request a fresh preview")
    results = {}
    for run_id, expected in plan["selected"].items():
        try:
            folder = root / "runs" / run_id
            safe_component(folder)
            if not folder.exists():
                if plan["progress"].get(run_id) in ("removing", "removed"):
                    if args.action == "archive":
                        record = plan["archives"][run_id]
                        if verify_zip(root / record["location"], expected) != record["sha256"]:
                            raise SafetyError("Archive changed after removal")
                    plan["progress"][run_id] = "removed"
                    results[run_id] = "already removed by this confirmed operation"
                    atomic_json(file, plan)
                    continue
                raise SafetyError("Run disappeared outside this cleanup; fresh preview required")
            if plan["progress"].get(run_id) == "removing" and inventory(folder) != expected:
                remaining = inventory(folder)
                if (not set(remaining["files"]) <= set(expected["files"]) or
                    not set(remaining["dirs"]) <= set(expected["dirs"]) or
                    any(expected["files"][name] != item for name, item in remaining["files"].items())):
                    raise SafetyError("Partially removed run has changed/new content; preserve for investigation")
                if args.action == "archive":
                    record = plan["archives"][run_id]
                    if verify_zip(root / record["location"], expected) != record["sha256"]:
                        raise SafetyError("Verified archive changed; partial active run preserved")
                # Only missing original members are tolerated after durable removal intent.
                # A removed marker is possible; the confirmed journal still binds the exact child.
                remove_run(folder)
                plan["progress"][run_id] = "removed"
                results[run_id] = args.action + " resumed after partial removal"
                atomic_json(file, plan)
                continue
            run_path(root, run_id)
            if inventory(folder) != expected:
                raise SafetyError("Previewed content changed; active copy preserved; fresh preview required")
            if args.action == "archive":
                publish_archive(root, folder, run_id, expected, plan, file)
            # Recheck path and all content immediately before removal.
            run_path(root, run_id)
            if inventory(folder) != expected:
                raise SafetyError("Late edit; active copy preserved; fresh preview required")
            plan["progress"][run_id] = "removing"
            atomic_json(file, plan)
            remove_run(folder)
            plan["progress"][run_id] = "removed"
            atomic_json(file, plan)
            results[run_id] = "archived and removed" if args.action == "archive" else "deleted"
        except (SafetyError, OSError, ValueError, RuntimeError, EOFError, zipfile.BadZipFile) as exc:
            results[run_id] = "PRESERVED/INCOMPLETE: " + str(exc)
    okay = all(plan["progress"].get(run_id) == "removed" and not results[run_id].startswith("PRESERVED")
               for run_id in plan["selected"])
    if okay:
        # Deterministic per-plan ID allows retry without creating a second new run.
        run_id = create_run(root, spec, plan["new_run_id"], plan["token"])
        plan["new_run_started"] = run_id
        atomic_json(file, plan)
    else:
        run_id = None
    return {"results": results, "new_run_started": run_id,
            "archives": {key: value["location"] for key, value in plan["archives"].items()}}, 0 if okay else 2


def start(root, args):
    if args.action == "cancel":
        if args.confirm:
            raise SafetyError("Cancel does not accept confirmation")
        return {"cancelled": True, "new_run_started": None}, 0
    spec = request_spec(args)
    if args.confirm and args.action not in ("archive", "delete"):
        raise SafetyError("Confirmation applies only to archive/delete")
    with writer(root):
        if args.confirm:
            return execute_plan(root, args, spec)
        rows = active(root)
        if args.action in ("archive", "delete"):
            selected = selection(root, args)
            token = uuid.uuid4().hex
            plan = {"token": token, "action": args.action, "spec": spec,
                    "all": bool(args.all), "selected": selected, "created_at": now(),
                    "expires_at": (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=24)).isoformat(),
                    "archives": {}, "progress": {}, "new_run_id": make_id(), "new_run_started": None}
            atomic_json(plan_path(root, token), plan)
            return {"preview": {"action": args.action, "runs": [r for r in rows if r["id"] in selected],
                                "contents": selected, "new_request_title": spec["title"]},
                    "confirmation_token": token, "expires_at": plan["expires_at"],
                    "instruction": "Ask owner to confirm exact action, IDs and contents; repeat command with --confirm token",
                    "new_run_started": None}, 0
        if args.ids or args.all:
            raise SafetyError("--ids/--all require archive or delete")
        if rows and not args.action:
            return {"active_runs": rows, "choices": ["archive", "delete", "keep", "cancel"],
                    "new_run_started": None}, 0
        return {"new_run_started": create_run(root, spec)}, 0


def resume(root, args):
    folder = run_path(root, args.id)
    state = read_json(folder / "state.json")
    changed = changes(state.get("snapshot", {}), run_snapshot(root, folder))
    from quality import review_status, claim_status
    return {"run": "runs/" + args.id, "state": state, "changed_since_checkpoint": changed,
            "current_review": review_status(root, folder),
            "current_claims": claim_status(root, folder, state),
            "change_instruction": "Preserve changes; consult decisions for known reasons; flag unknown reasons; reopen affected work only",
            "root_decisions": (root / "DECISIONS.md").read_text(encoding="utf-8"),
            "run_decisions": (folder / "DECISIONS.md").read_text(encoding="utf-8"),
            "read_next": ["runs/" + args.id + "/REQUEST.md", "runs/" + args.id + "/sources.json",
                          "stages/01-draft.md" if state["stage"] == "draft" else "stages/02-review-repair.md"
                          if state["stage"] == "review" else "runs/" + args.id + "/" + (state["authoritative_output"] or "REQUIREMENTS.md")]}, 0


def managed_relative(folder, value, text_required=True):
    pure = PurePosixPath(value.replace("\\", "/"))
    if pure.is_absolute() or not pure.parts or ".." in pure.parts or ":" in value:
        raise SafetyError("Output must be run-relative")
    path = folder.joinpath(*pure.parts)
    for parent in reversed(path.parents):
        if parent == folder or folder in parent.parents:
            safe_component(parent)
    safe_component(path)
    if not path.is_file():
        raise SafetyError("Evidence file is missing")
    if text_required and (not path.read_text(encoding="utf-8").strip() or "Not yet completed." in path.read_text(encoding="utf-8")):
        raise SafetyError("Output is missing or still a scaffold")
    return pure.as_posix()


def checkpoint(root, args):
    with writer(root):
        folder = run_path(root, args.id)
        state = read_json(folder / "state.json")
        from quality import protocol_enabled
        strict = protocol_enabled(folder)
        if not strict and any((args.review_complete,args.user_validated,args.owner_approved)):
            raise SafetyError("Historical review is unverified by new controls. Explicitly prepare a quality review before asserting new assurance; old records are preserved")
        if any((args.review_complete, args.user_validated, args.owner_approved)) and not args.evidence:
            raise SafetyError("An assertion of review, user validation or owner approval requires actual evidence")
        evidence_ref = None
        if args.evidence and strict:
            evidence_name = managed_relative(folder, args.evidence)
            evidence_ref = {"path": evidence_name, "sha256": digest((folder / evidence_name).read_bytes())}
        if args.decision_ref:
            decisions = (folder / "DECISIONS.md").read_text(encoding="utf-8") + (root / "DECISIONS.md").read_text(encoding="utf-8")
            if args.decision_ref not in decisions:
                raise SafetyError("Decision reference not found in applicable decision logs")
        output = managed_relative(folder, args.output) if args.output else state["authoritative_output"]
        reopening = state["stage"] == "complete" and args.stage != "complete"
        from quality import claim_status, frozen, FINAL
        claims = claim_status(root, folder, state) if strict else {k:state.get(k,False) for k in ("review_complete","user_validated","owner_approved")}
        claim_binding = frozen(root, folder, FINAL) if any((args.review_complete,args.user_validated,args.owner_approved)) else None
        reviewed = args.review_complete if reopening else claims["review_complete"] or args.review_complete
        if args.stage == "complete" and (not output or not reviewed):
            raise SafetyError("Complete stage requires a reviewed authoritative output")
        if args.stage == "complete":
            if output != "REQUIREMENTS.md":
                raise SafetyError("Complete authoritative output must be canonical REQUIREMENTS.md; keep supporting artifacts separate")
            managed_relative(folder, output)
            from quality import validate_completion
            if strict:
                validate_completion(root, folder)
        snapshot = run_snapshot(root, folder)
        changed = changes(state["snapshot"], snapshot)
        if changed:
            record = {"at": now(), "changes": changed, "decision_ref": args.decision_ref,
                      "reason": "See decision entry" if args.decision_ref else "reason not supplied"}
            state["change_history"].append(record)
            if not args.decision_ref:
                state["unexplained_changes"].append(record)
        state.update(stage=args.stage, authoritative_output=output, next_action=args.next,
                     completed_work=args.completed if args.completed is not None else state["completed_work"],
                     pending_issues=args.pending if args.pending is not None else state["pending_issues"],
                     checkpoint_at=now(), snapshot=snapshot, review_complete=reviewed,
                     user_validated=args.user_validated if reopening else claims["user_validated"] or args.user_validated,
                     owner_approved=args.owner_approved if reopening else claims["owner_approved"] or args.owner_approved)
        if reopening:
            if strict:
                state['review_cycle']=state.get('review_cycle',0)+1
            state["change_history"].append({"at": now(), "event": "Completed work reopened; prior claim evidence retained; current review/validation/approval claims reset unless newly asserted"})
        if args.evidence:
            state["claim_evidence"].append({"at": now(), "evidence": args.evidence,
                                           "review_cycle":state.get('review_cycle',0),
                                           "artifact": evidence_ref,
                                           "binding": claim_binding,
                                           "review_complete": args.review_complete, "user_validated": args.user_validated,
                                           "owner_approved": args.owner_approved})
        atomic_json(folder / "state.json", state)
    return {"id": args.id, "stage": state["stage"], "authoritative_output": output,
            "unexplained_change_records": len(state["unexplained_changes"])}, 0


def recover(root, args):
    name = args.archive
    if Path(name).name != name or "/" in name or "\\" in name or not name.endswith(".zip"):
        raise SafetyError("Select an archive filename directly inside archives/")
    with writer(root):
        archive = root / "archives" / name
        receipt_path = root / "archives" / (name + ".json")
        safe_component(receipt_path)
        receipt = read_json(receipt_path)
        if receipt["location"] != "archives/" + name:
            raise SafetyError("Archive receipt location mismatch")
        if verify_zip(archive, receipt["inventory"]) != receipt["sha256"]:
            raise SafetyError("Archive hash mismatch")
        run_id = make_id()
        staging = root / ".control" / ("recovery-" + uuid.uuid4().hex)
        staging.mkdir()
        with zipfile.ZipFile(archive) as bundle:
            for member in bundle.infolist():
                path = staging.joinpath(*PurePosixPath(member.filename).parts)
                if member.is_dir():
                    path.mkdir(parents=True, exist_ok=True)
                else:
                    path.parent.mkdir(parents=True, exist_ok=True)
                    with path.open("xb") as stream:
                        stream.write(bundle.read(member))
        recovered_inventory = inventory(staging)
        if recovered_inventory != receipt["inventory"]:
            raise SafetyError("Recovery comparison failed; recovered staging retained")
        atomic_json(staging / ".run.json", {"kind": KIND, "id": run_id, "recovered_from": receipt["source_id"]})
        state = read_json(staging / "state.json")
        state["id"] = run_id
        state["recovered_at"] = now()
        state["recovery"] = {"archive": "archives/" + name, "exact_content_comparison_before_reidentification": True,
                             "source_id": receipt["source_id"]}
        state["snapshot"] = run_snapshot(root, staging)
        atomic_json(staging / "state.json", state)
        atomic_json(root / ".control" / ("recovered-" + run_id + ".json"),
                    {"archive": name, "before_reidentification": recovered_inventory,
                     "source_inventory": receipt["inventory"], "verified": True, "new_id": run_id})
        os.rename(staging, root / "runs" / run_id)
    return {"recovered_run": run_id, "comparison": "exact before management ID/checkpoint reassignment"}, 0


def unlock(root, args):
    path = root / ".control" / "write.lock"
    safe_component(path)
    if not path.exists():
        return {"locked": False}, 0
    record = read_json(path)
    local = record["host"] == socket.gethostname()
    alive = process_alive(record["pid"]) if local else None
    if args.confirm:
        if args.confirm != record["token"] or not local or alive:
            raise SafetyError("Lock is active, foreign, or confirmation mismatched; preserved")
        if read_json(path) != record:
            raise SafetyError("Lock changed; preserved")
        path.unlink()
        return {"unlocked": True}, 0
    return {"locked": True, "record": record, "local_process_alive": alive}, 0


def parser():
    result = argparse.ArgumentParser(description=__doc__)
    commands = result.add_subparsers(dest="command", required=True)
    commands.add_parser("list", help="Read-only active ID, title, status and next action")
    p = commands.add_parser("start", help="Initialize a run, preview cleanup, or confirm a preview")
    group = p.add_mutually_exclusive_group()
    group.add_argument("--request")
    group.add_argument("--request-file")
    p.add_argument("--title")
    p.add_argument("--input", action="append")
    p.add_argument("--action", choices=["archive", "delete", "keep", "cancel"])
    p.add_argument("--ids", nargs="+")
    p.add_argument("--all", action="store_true")
    p.add_argument("--confirm")
    p = commands.add_parser("resume", help="Read checkpoint, applicable decisions, changes and reading route")
    p.add_argument("--id", required=True)
    p = commands.add_parser("checkpoint", help="Save stage and change audit after performing the stage work")
    p.add_argument("--id", required=True)
    p.add_argument("--stage", required=True, choices=["draft", "review", "complete"])
    p.add_argument("--completed", nargs="*")
    p.add_argument("--pending", nargs="*")
    p.add_argument("--next", required=True)
    p.add_argument("--output")
    p.add_argument("--decision-ref")
    p.add_argument("--review-complete", action="store_true")
    p.add_argument("--user-validated", action="store_true")
    p.add_argument("--owner-approved", action="store_true")
    p.add_argument("--evidence")
    p = commands.add_parser("recover", help="Recover a verified archive to a new run ID")
    p.add_argument("--archive", required=True)
    p = commands.add_parser("unlock", help="Inspect and explicitly release a dead local-process lock")
    p.add_argument("--confirm")
    from quality import add_parsers
    add_parsers(commands)
    return result


def main(argv=None, root=None):
    # Windows pipes can otherwise use a legacy code page. Keep the JSON interface
    # consistently UTF-8 for Unicode titles, sources and owner decisions.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    root = Path(root) if root is not None else ROOT
    args = parser().parse_args(argv)
    try:
        base_check(root)
        if args.command == "list":
            output, code = {"active_runs": active(root)}, 0
        elif args.command in ("review", "debug", "lessons"):
            from quality import dispatch
            output, code = dispatch(root, args), 0
        else:
            output, code = globals()[args.command](root, args)
    except (SafetyError, OSError, ValueError, KeyError, TypeError, RuntimeError, EOFError, zipfile.BadZipFile) as exc:
        output, code = {"error": str(exc), "new_run_started": None}, 2
    print(json.dumps(output, indent=2, ensure_ascii=False))
    return code


if __name__ == "__main__":
    sys.exit(main())
