#!/usr/bin/env python3
"""Reconstruct and publish only an exact, pre-reviewed Evolve Git tree.

No upstream application/build code is executed. The payload is produced by the
reviewed workspace, and its expected_tree is the final publication gate.
"""

import argparse
import concurrent.futures
import gzip
import hashlib
import json
import lzma
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
import urllib.parse
import urllib.request
import zipfile


BASE_COMMIT = "b72c3e5c526520c47e3bc885151f59641c21bc36"
TARGET_BRANCH = "feat/evolve-20-product-foundations"
BOOTSTRAP_BRANCH = "refs/heads/bootstrap/evolve-20-import"
SHA1 = re.compile(r"[0-9a-f]{40}\Z")
SHA256 = re.compile(r"[0-9a-f]{64}\Z")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def relative(raw):
    require(isinstance(raw, str) and raw and "\\" not in raw and "\0" not in raw,
            f"Invalid relative path: {raw!r}")
    p = PurePosixPath(raw)
    require(not p.is_absolute() and ".." not in p.parts and ".git" not in p.parts,
            f"Path escapes the import or contains Git metadata: {raw!r}")
    require(bool(p.parts), f"Empty relative path: {raw!r}")
    return p


def inside(root, raw):
    path = root.joinpath(*relative(raw).parts)
    require(path.resolve().is_relative_to(root.resolve()), f"Path escapes root: {raw!r}")
    return path


def load_json(path, expected_type=dict):
    value = json.loads(path.read_text(encoding="utf-8"))
    require(isinstance(value, expected_type), f"Wrong JSON type in {path}")
    return value


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def command(args, cwd=None, *, capture=False, data=None, timeout=600):
    env = os.environ.copy()
    env["GIT_TERMINAL_PROMPT"] = "0"
    return subprocess.run(args, cwd=cwd, env=env, input=data, check=True,
                          stdout=subprocess.PIPE if capture else None,
                          timeout=timeout).stdout


def git(repo, *args, capture=False, data=None, timeout=600):
    return command(["git", "-C", str(repo), *args],
                   capture=capture, data=data, timeout=timeout)


def checked_hash(raw, pattern, label):
    require(isinstance(raw, str) and pattern.fullmatch(raw), f"Invalid {label}")
    return raw


def validate_link_replacements(raw):
    require(isinstance(raw, dict), "link_replacements must be an object")
    for path, declaration in raw.items():
        require(str(relative(path)) == path, "Link replacement paths must be canonical source-relative paths")
        require(isinstance(declaration, dict)
                and set(declaration) == {"original", "replacement"},
                f"Link replacement requires exactly original and replacement: {path!r}")
        original, replacement = declaration["original"], declaration["replacement"]
        require(isinstance(original, str) and original and "\0" not in original,
                f"Invalid original link target: {path!r}")
        require(isinstance(replacement, str) and replacement
                and "\\" not in replacement and "\0" not in replacement,
                f"Invalid replacement link target: {path!r}")
        target = PurePosixPath(replacement)
        require(not target.is_absolute() and ".git" not in target.parts,
                f"Replacement must be relative and exclude Git metadata: {path!r}")
    return raw


def safe_extract(archive, destination, link_replacements=None):
    """Normalize only explicitly reviewed source links, then use the data filter."""
    replacements = validate_link_replacements({} if link_replacements is None else link_replacements)
    destination.mkdir(parents=True, exist_ok=True)
    root = destination.resolve()
    for path, declaration in replacements.items():
        parent = destination.joinpath(*PurePosixPath(path).parent.parts)
        require((parent / declaration["replacement"]).resolve().is_relative_to(root),
                f"Replacement link escapes its source root: {path!r}")
    used_replacements = set()
    with tarfile.open(archive, mode="r:*") as tar:
        for member in tar:
            # A tar's conventional root directory is harmless.
            if member.isdir() and member.name in (".", "./"):
                continue
            member_path = str(relative(member.name))
            require(member.isfile() or member.isdir() or member.issym() or member.islnk(),
                    f"Unsupported tar entry: {member.name!r}")
            if member_path in replacements:
                declaration = replacements[member_path]
                require(member_path not in used_replacements,
                        f"Duplicate declared link in archive: {member_path!r}")
                require(member.issym() and member.linkname == declaration["original"],
                        f"Original symlink does not match reviewed declaration: {member_path!r}")
                member = member.replace(linkname=declaration["replacement"])
                used_replacements.add(member_path)
            if member.issym() or member.islnk():
                require(".git" not in PurePosixPath(member.linkname).parts,
                        f"Link to Git metadata: {member.name!r}")
            filtered = tarfile.data_filter(member, str(destination))
            require(filtered is not None, f"Rejected tar entry: {member.name!r}")
            target = inside(destination, member.name)
            # Git archives may contain an empty submodule directory which the
            # reviewed overlay deliberately replaces with a relative symlink.
            if member.issym() and target.is_dir() and not target.is_symlink():
                target.rmdir()  # Fail, rather than discard files, if not empty.
            tar.extract(filtered, destination, filter="data")
    require(used_replacements == set(replacements),
            f"Unused link replacement declarations: {sorted(set(replacements) - used_replacements)!r}")


def validate_sources(raw_sources):
    require(isinstance(raw_sources, list), "sources must be a list")
    ids, dirs = set(), set()
    for source in raw_sources:
        require(isinstance(source, dict), "Each source must be an object")
        sid = source.get("id")
        require(isinstance(sid, str) and re.fullmatch(r"[a-z0-9][a-z0-9_-]*", sid),
                "Invalid source ID")
        directory = str(relative(source.get("directory")))
        require(sid not in ids and directory not in dirs, "Duplicate source ID/directory")
        ids.add(sid)
        dirs.add(directory)
        checked_hash(source.get("commit"), SHA1, f"source SHA for {sid}")
        require(isinstance(source.get("ref"), str) and source["ref"], f"Missing ref: {sid}")
        url = urllib.parse.urlsplit(source.get("repository", ""))
        require(url.scheme == "https" and url.netloc == "github.com"
                and not url.query and not url.fragment
                and re.fullmatch(r"/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", url.path),
                f"Only canonical public GitHub HTTPS source URLs are accepted: {sid}")
        require(isinstance(source.get("pre_existing", False), bool), "pre_existing must be boolean")
        link_replacements = validate_link_replacements(source.get("link_replacements", {}))
        require(not source.get("pre_existing", False) or not link_replacements,
                "Pre-existing sources cannot have unused archive link replacements")
        expanded = source.get("expanded_submodules", {})
        require(isinstance(expanded, dict), "expanded_submodules must be an object")
        for path, child in expanded.items():
            relative(path)
            require(isinstance(child, str), "Submodule IDs must be strings")
    by_id = {source["id"]: source for source in raw_sources}
    for source in raw_sources:
        for path, child in source.get("expanded_submodules", {}).items():
            require(child in by_id and by_id[child]["directory"] == source["directory"] + "/" + path,
                    f"Incorrect expanded submodule mapping: {source['id']}/{path}")
    return raw_sources


def archive_source(source, temporary):
    """Fetch one exact commit into isolated metadata, then export tracked files."""
    sid = source["id"]
    bare = temporary / (sid + ".git")
    archive = temporary / (sid + ".tar")
    git(temporary, "init", "--bare", "--quiet", str(bare))
    for attempt in range(3):
        try:
            git(bare, "-c", "credential.helper=", "fetch", "--quiet", "--no-tags",
                "--depth=1", source["repository"], source["commit"], timeout=600)
            break
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
            if attempt == 2:
                raise
            time.sleep(3 * (attempt + 1))
    actual = git(bare, "rev-parse", "FETCH_HEAD^{commit}", capture=True).decode().strip()
    require(actual == source["commit"], f"Wrong fetched commit for {sid}")
    # git archive normally respects export-ignore/export-subst; these imports
    # require every original tracked byte, including files ignored in releases.
    (bare / "info" / "attributes").write_text(
        "* -export-ignore -export-subst\n** -export-ignore -export-subst\n", encoding="utf-8")
    git(bare, "archive", "--format=tar", "--output=" + str(archive), actual)
    print(f"Archived {sid} at {actual}", flush=True)
    # Preserve space on the hosted runner; no metadata is copied into repo.
    shutil.rmtree(bare)
    return sid, archive


def reconstruct_sources(sources, repo, temporary):
    pending = [s for s in sources if not s.get("pre_existing", False)]
    for source in sources:
        path = inside(repo, source["directory"])
        if source.get("pre_existing", False):
            require(path.is_dir(), f"Missing pre-existing source: {source['id']}")
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
        futures = [executor.submit(archive_source, s, temporary) for s in pending]
        archives = dict(f.result() for f in futures)
    # Parent apps first; the exact pinned child snapshots replace empty gitlinks.
    for source in sorted(pending, key=lambda s: len(relative(s["directory"]).parts)):
        destination = inside(repo, source["directory"])
        require(not destination.exists() or (destination.is_dir() and not any(destination.iterdir())),
                f"Refusing to overwrite existing source tree: {source['directory']}")
        safe_extract(archives[source["id"]], destination, source.get("link_replacements", {}))
        archives[source["id"]].unlink()
        print(f"Imported {source['id']} into {source['directory']}", flush=True)


def concatenate_overlay(manifest, payload, temporary):
    parts = manifest.get("overlay_parts")
    require(isinstance(parts, list) and parts and len(parts) == len(set(parts)),
            "overlay_parts must be a nonempty unique filename list")
    expected = checked_hash(manifest.get("overlay_sha256"), SHA256, "overlay SHA256")
    output = temporary / "overlay.tar.gz"
    with output.open("wb") as destination:
        for filename in parts:
            source = inside(payload, filename)
            require(source.is_file() and not source.is_symlink(), "Overlay part must be a regular file")
            with source.open("rb") as handle:
                shutil.copyfileobj(handle, destination, 1024 * 1024)
    require(digest(output) == expected, "Overlay SHA256 mismatch")
    return output


def correction_overlay(manifest, payload):
    if "correction_overlay" not in manifest:
        return None
    correction = manifest["correction_overlay"]
    require(isinstance(correction, dict) and set(correction) == {"file", "sha256"},
            "correction_overlay requires exactly file and sha256")
    path = inside(payload, correction["file"])
    require(path.is_file() and not path.is_symlink(), "Correction overlay must be a regular file")
    expected = checked_hash(correction["sha256"], SHA256, "correction overlay SHA256")
    require(digest(path) == expected, "Correction overlay SHA256 mismatch")
    return path


def download(url, destination):
    parsed = urllib.parse.urlsplit(url)
    require(parsed.scheme == "https" and parsed.hostname == "downloads.sourceforge.net"
            and parsed.path.startswith("/project/openmaint/") and not parsed.username,
            "Unexpected openMAINT resource download URL")
    for attempt in range(4):
        try:
            request = urllib.request.Request(url, headers={"User-Agent": "Evolve-reviewed-source-import/1.0"})
            with urllib.request.urlopen(request, timeout=120) as response, destination.open("wb") as out:
                require(urllib.parse.urlsplit(response.url).scheme == "https", "Insecure download redirect")
                shutil.copyfileobj(response, out, 1024 * 1024)
            return
        except (OSError, ValueError):
            if attempt == 3:
                raise
            time.sleep(4 * (attempt + 1))


def restore_openmaint(repo, temporary):
    metadata = load_json(repo / "products/facilities/resources/UPSTREAM.json")
    expected_zip = checked_hash(metadata.get("sha256"), SHA256, "openMAINT ZIP SHA256")
    records = metadata.get("files")
    require(isinstance(records, list) and len(records) == 2, "Expected two database dump records")
    permitted = {"database/empty.dump", "database/demo.dump"}
    require({record.get("upstream_archive_entry") for record in records} == permitted,
            "Unexpected openMAINT archive entries")
    archive = temporary / "openmaint-resources.zip"
    download(metadata["url"], archive)
    require(digest(archive) == expected_zip, "openMAINT official ZIP SHA256 mismatch")
    with zipfile.ZipFile(archive) as source:
        for record in records:
            entry = record["upstream_archive_entry"]
            require(record.get("path") == "resources/" + entry + ".xz", "Unexpected dump output path")
            expected_raw = checked_hash(record.get("uncompressed_sha256"), SHA256, "raw dump SHA256")
            expected_xz = checked_hash(record.get("sha256"), SHA256, "compressed dump SHA256")
            target = inside(repo, "products/facilities/" + record["path"])
            target.parent.mkdir(parents=True, exist_ok=True)
            info = source.getinfo(entry)
            require(info.file_size == record["uncompressed_size"], "Dump archive size mismatch")
            h, count = hashlib.sha256(), 0
            with source.open(info) as raw, lzma.open(target, "wb", format=lzma.FORMAT_XZ,
                                                   check=lzma.CHECK_CRC64, preset=6) as output:
                for block in iter(lambda: raw.read(1024 * 1024), b""):
                    h.update(block)
                    count += len(block)
                    output.write(block)
            require(count == record["uncompressed_size"] and h.hexdigest() == expected_raw,
                    f"Raw dump verification failed: {entry}")
            require(target.stat().st_size == record["size"] and digest(target) == expected_xz,
                    f"XZ reconstruction differs from reviewed bytes: {entry}")
            print(f"Verified and restored {record['path']}", flush=True)
    archive.unlink()


def stage_tracked_sources(repo):
    lock = load_json(repo / "catalog/sources.lock.json")
    paths = set()
    require(isinstance(lock.get("sources"), list), "Invalid source catalogue")
    for source in lock["sources"]:
        if "tracked_file_list" not in source:
            continue
        compressed = inside(repo, source["tracked_file_list"])
        require(digest(compressed) == source["tracked_file_list_sha256"], "Tracked file-list hash mismatch")
        entries = json.loads(gzip.decompress(compressed.read_bytes()))
        require(isinstance(entries, list), "Tracked file-list must be a list")
        expanded = source.get("expanded_submodules", {})
        for entry in entries:
            relative(entry)
            if entry in expanded:
                continue
            path = str(relative(source["directory"] + "/" + entry))
            local = inside(repo, path)
            require(local.is_file() or local.is_symlink(), f"Missing tracked file: {path}")
            paths.add(path)
    git(repo, "add", ".")
    # Do not let inherited .gitignore rules discard intentionally tracked files.
    git(repo, "update-index", "--add", "-z", "--stdin",
        data=b"".join(path.encode("utf-8") + b"\0" for path in sorted(paths)))


def remote_branch_absent(repo):
    result = subprocess.run(["git", "-C", str(repo), "ls-remote", "--exit-code", "--heads",
                             "origin", "refs/heads/" + TARGET_BRANCH], capture_output=True)
    require(result.returncode == 2, "Destination branch already exists or remote cannot be checked; no force push allowed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--payload", type=Path, required=True)
    args = parser.parse_args()
    repo, payload = args.repo.resolve(), args.payload.resolve()
    require(repo.is_dir() and payload.is_dir(), "Repository and payload directories must exist")
    require(sys.version_info >= (3, 12), "Python 3.12 or newer is required for safe tar extraction")
    if os.environ.get("GITHUB_ACTIONS") == "true":
        require(os.environ.get("GITHUB_REF") == BOOTSTRAP_BRANCH, "Wrong workflow trigger branch")
        require(os.environ.get("GITHUB_EVENT_NAME") == "push", "Only the bootstrap push event is allowed")
    manifest = load_json(payload / "manifest.json")
    require(manifest.get("base_commit") == BASE_COMMIT, "Manifest base commit differs from approved base")
    expected_tree = checked_hash(manifest.get("expected_tree"), SHA1, "expected Git tree")
    sources = validate_sources(manifest.get("sources"))
    require(git(repo, "rev-parse", "HEAD", capture=True).decode().strip() == BASE_COMMIT,
            "Checkout is not at the approved base commit")
    require(not git(repo, "status", "--porcelain", capture=True).strip(), "Base checkout must be clean")
    remote_branch_absent(repo)
    git(repo, "switch", "--create", TARGET_BRANCH)
    temporary_root = os.environ.get("RUNNER_TEMP")
    with tempfile.TemporaryDirectory(prefix="evolve-import-", dir=temporary_root) as scratch:
        temporary = Path(scratch)
        overlay = concatenate_overlay(manifest, payload, temporary)
        correction = correction_overlay(manifest, payload)
        reconstruct_sources(sources, repo, temporary)
        safe_extract(overlay, repo)
        if correction is not None:
            safe_extract(correction, repo)
        restore_openmaint(repo, temporary)
        stage_tracked_sources(repo)
        command([sys.executable, "scripts/check_catalog.py", "--require-git-index"], cwd=repo)
        actual_tree = git(repo, "write-tree", capture=True).decode().strip()
        if actual_tree != expected_tree:
            entries = git(repo, "ls-files", "--stage", "-z", capture=True).decode().rstrip("\0").split("\0")
            diagnostic = Path(os.environ.get("RUNNER_TEMP", str(payload))) / "evolve-import-diagnostics.json.gz"
            diagnostic.write_bytes(gzip.compress(json.dumps({"expected_tree": expected_tree, "actual_tree": actual_tree, "entries": entries}).encode(), mtime=0))
            print(f"Tree mismatch; wrote {len(entries)} index entries to {diagnostic}", flush=True)
            raise ValueError(f"REFUSING PUBLICATION: expected tree {expected_tree}, got {actual_tree}")
        # The checkout retains its ordinary Git controls; imported app code is not executed.
        git(repo, "config", "gc.auto", "0")
        git(repo, "-c", "user.name=github-actions[bot]",
            "-c", "user.email=41898282+github-actions[bot]@users.noreply.github.com",
            "-c", "commit.gpgsign=false", "commit", "-m",
            "Import and brand the reviewed Evolve 20-product open-source foundations", capture=True)
        committed_tree = git(repo, "rev-parse", "HEAD^{tree}", capture=True).decode().strip()
        require(committed_tree == expected_tree, "Committed tree unexpectedly changed")
        remote_branch_absent(repo)
        git(repo, "-c", "pack.threads=2", "-c", "pack.windowMemory=128m", "push", "origin", "HEAD:refs/heads/" + TARGET_BRANCH, timeout=600)
        commit = git(repo, "rev-parse", "HEAD", capture=True).decode().strip()
        report = f"Published {TARGET_BRANCH}\nCommit: {commit}\nVerified tree: {expected_tree}\n"
        print(report, flush=True)
        if os.environ.get("GITHUB_STEP_SUMMARY"):
            with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as summary:
                summary.write("## Reviewed Evolve import published\n\n" + report.replace("\n", "  \n"))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"IMPORT FAILED: {error}", file=sys.stderr, flush=True)
        raise SystemExit(1)
