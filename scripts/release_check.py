"""Local submission checks. Never prints matching credentials or secret values."""

import argparse
import hashlib
import io
import json
import os
import re
import subprocess
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, is_zipfile

ROOT = Path(__file__).resolve().parent.parent
DIRECTORIES = ("app", "evaluation", "policy", "tests", "docs", "scripts")
ROOT_FILES = ("README.md", "requirements.txt", ".env.example", ".gitignore", "CODEX_HANDOFF.md", "results.csv")
PATTERNS = {
    "google_api_key": re.compile(rb"AIza[0-9A-Za-z_-]{35}"),
    "aws_access_key": re.compile(rb"(?:AKIA|ASIA)[0-9A-Z]{16}"),
    "github_token": re.compile(rb"gh[pousr]_[A-Za-z0-9]{30,255}"),
    "openai_key": re.compile(rb"sk-(?:proj-|svcacct-)?[A-Za-z0-9_-]{24,}"),
    "private_key": re.compile(rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    "credentials_in_url": re.compile(rb"[a-z][a-z0-9+.-]*://[^/\s:@]+:[^/\s@]+@", re.I),
    "credential_assignment": re.compile(rb'''(?i)\b(?:[a-z0-9_]*(?:api_key|access_token|refresh_token|client_secret|password|passwd|secret_key))['"]?\s*[:=]\s*['"]([^'"\s]{16,})['"]'''),
}
PLACEHOLDERS = {b"test-placeholder", b"your_replacement_key", b"your-api-key", b"inspection-only"}


def files(root: Path = ROOT) -> list[Path]:
    paths = [root / name for name in ROOT_FILES if (root / name).is_file()]
    for name in DIRECTORIES:
        paths += [p for p in (root / name).rglob("*") if p.is_file()
                  and not any(part in {"__pycache__", ".venv", ".git", "venv", "dist"} for part in p.parts)
                  and p.suffix not in {".pyc", ".tmp"}
                  and p.name != ".env" and not (p.name.startswith(".env.") and p.name != ".env.example")]
    if any(p.is_symlink() for p in paths):
        raise ValueError("Submission files must not be symbolic links")
    return sorted(paths)


def findings(data: bytes, configured_key: bytes = b"") -> list[str]:
    matched = []
    if configured_key and configured_key in data:
        matched.append("configured_gemini_key")
    for label, pattern in PATTERNS.items():
        for match in pattern.finditer(data):
            value = match.group(1) if label == "credential_assignment" else match.group(0)
            if value not in PLACEHOLDERS:
                matched.append(label)
                break
    if is_zipfile(io.BytesIO(data)):
        with ZipFile(io.BytesIO(data)) as archive:
            # Inspect embedded XML/text in supporting DOCX files as well.
            for item in archive.infolist():
                if item.filename.endswith((".xml", ".txt", ".rels")):
                    matched.extend(findings(archive.read(item), configured_key))
    return sorted(set(matched))


def git(*arguments: str) -> bytes:
    return subprocess.check_output(["git", *arguments], cwd=ROOT, stderr=subprocess.DEVNULL)


def audit() -> dict:
    key = os.getenv("GEMINI_API_KEY", "").encode()
    matches = []
    candidates = files()
    for path in candidates:
        for rule in findings(path.read_bytes(), key):
            matches.append({"location": path.relative_to(ROOT).as_posix(), "rule": rule})
    tracked = git("ls-files", "-z").decode().split("\0")
    forbidden = [p for p in tracked if p and (Path(p).name == ".env" or
                 (Path(p).name.startswith(".env.") and Path(p).name != ".env.example") or ".venv" in Path(p).parts)]
    for path in forbidden:
        matches.append({"location": path, "rule": "tracked_secret_or_environment_file"})
    # Include every stored Git blob, including unreachable objects, without
    # displaying blob content or credential matches in tool output.
    metadata = git("cat-file", "--batch-all-objects", "--batch-check=%(objectname) %(objecttype)").decode().splitlines()
    blob_count = 0
    commit_object_count = 0
    tag_count = 0
    for line in metadata:
        oid, kind = line.split()
        if kind in {"blob", "commit", "tag"}:
            blob_count += kind == "blob"
            commit_object_count += kind == "commit"
            tag_count += kind == "tag"
            for rule in findings(git("cat-file", kind, oid), key):
                matches.append({"location": f"git_{kind}:{oid}", "rule": rule})
    config = ROOT / ".git/config"
    if config.is_file():
        for rule in findings(config.read_bytes(), key):
            matches.append({"location": ".git/config", "rule": rule})
    ignored = subprocess.run(["git", "check-ignore", "--quiet", ".env"], cwd=ROOT).returncode == 0
    return {"candidate_files_checked": len(candidates), "git_blobs_checked": blob_count,
            "git_commit_objects_checked": commit_object_count, "git_tags_checked": tag_count,
            "git_commits_checked": int(git("rev-list", "--all", "--count")),
            "configured_key_present_for_exact_match": bool(key),
            "env_is_ignored": ignored, "findings": matches,
            "passed": not matches and ignored,
            "scope": "Credential-pattern and current-key scan of candidate files, embedded DOCX text, every stored Git blob/commit/tag and Git config; tracked-env check. Not a guarantee against every possible secret format."}


def package(output: Path) -> dict:
    report = audit()
    if not report["passed"]:
        raise ValueError("Security checks failed; package creation stopped")
    paths = files()
    required = [ROOT / name for name in ROOT_FILES]
    if any(not path.is_file() for path in required):
        raise ValueError("A mandatory submission file is missing")
    manifest = json.loads((ROOT / "docs/SOURCE_MANIFEST.json").read_text())
    if any(hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != checksum
           for name, checksum in manifest["original_pack_sha256"].items()):
        raise ValueError("Original supplied material has changed")
    output.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(output, "w", compression=ZIP_DEFLATED) as archive:
        for path in paths:
            archive.write(path, path.relative_to(ROOT).as_posix())
    return {"path": str(output), "files": len(paths), "bytes": output.stat().st_size,
            "sha256": hashlib.sha256(output.read_bytes()).hexdigest(),
            "excluded": [".env", ".venv", ".git", "model cache", "dist"]}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["audit", "package"])
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.command == "audit":
        report = audit()
        if args.output:
            args.output.write_text(json.dumps(report, indent=2) + "\n")
        print(json.dumps(report, indent=2))
        if not report["passed"]:
            raise SystemExit(1)
    else:
        print(json.dumps(package(args.output or ROOT / "dist/KestrelIQ-submission.zip"), indent=2))


if __name__ == "__main__":
    main()
