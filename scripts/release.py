#!/usr/bin/env python3
"""Publish a validated commit to npm and GitHub."""
import argparse
import base64
import hashlib
import http.client
import json
import os
import re
import subprocess
import sys
import tarfile
import tempfile
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REGISTRY = "https://registry.npmjs.org"
SKILL_ENTRY = "compose-ui-testing-robolectric-best-practices/SKILL.md"
MIN_NPM = (11, 5, 1)
STABLE = re.compile(r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)")
TRANSIENT = re.compile(
    r"\b(HTTP 5\d\d|HTTP 429|E5\d\d|ETIMEDOUT|ECONNRESET|ECONNREFUSED|EAI_AGAIN|ENOTFOUND|EPIPE|"
    r"timed? ?out|connection reset|connection refused|unexpected EOF|TLS handshake|dial tcp)\b",
    re.I,
)
BRANCH = "main"
ATTEMPTS = 4
POLL_SECONDS = 5
POLLS = 60


class ReleaseError(Exception):
    pass


def delay(seconds):
    time.sleep(float(os.environ.get("RELEASE_RETRY_DELAY", seconds)))


def parse_stable(text, what):
    match = STABLE.fullmatch(text or "")
    if not match:
        raise ReleaseError(f"{what} must be a stable X.Y.Z version, got {text!r}")
    return tuple(int(part) for part in match.groups())


class TransientError(Exception):
    pass


def retrying(attempt):
    """Run attempt() up to ATTEMPTS times, retrying only failures that look transient."""
    for number in range(1, ATTEMPTS + 1):
        try:
            return attempt()
        except TransientError as error:
            if number == ATTEMPTS:
                raise ReleaseError(f"still failing after {ATTEMPTS} attempts: {error}") from error
            print(f"transient failure ({error}); retrying {number}/{ATTEMPTS - 1}", flush=True)
            delay(2 * number)


def run(args, **kwargs):
    return subprocess.run(args, capture_output=True, text=True, **kwargs)


@dataclass(frozen=True)
class Candidate:
    name: str
    version: str
    sha: str
    tarball: Path
    integrity: str

    @property
    def tag(self):
        return f"v{self.version}"

    def summary(self):
        return {"name": self.name, "version": self.version, "sha": self.sha,
                "integrity": self.integrity, "tarball": self.tarball.name}


def candidate_version(floor, run_number):
    major, minor, patch = parse_stable(floor, "package.json version")
    if not run_number.isdecimal() or int(run_number) < 1:
        raise ReleaseError(f"GITHUB_RUN_NUMBER must be a positive integer, got {run_number!r}")
    return f"{major}.{minor}.{patch + int(run_number) - 1}"


def head_commit(project):
    sha = os.environ.get("GITHUB_SHA", "")
    if not re.fullmatch(r"[0-9a-f]{40}", sha):
        raise ReleaseError(f"GITHUB_SHA must be a full commit SHA, got {sha!r}")
    head = run(["git", "rev-parse", "HEAD"], cwd=project)
    if head.returncode or head.stdout.strip() != sha:
        raise ReleaseError(f"checked out commit {head.stdout.strip() or head.stderr.strip()!r} is not GITHUB_SHA {sha}")
    return sha


def pack(project, out_dir):
    """Pack the project at its candidate version. package.json is restored afterwards."""
    manifest_path = project / "package.json"
    original = manifest_path.read_bytes()
    manifest = json.loads(original)
    version = candidate_version(manifest.get("version"), os.environ.get("GITHUB_RUN_NUMBER", ""))
    manifest["version"] = version
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
    try:
        packed = run(["npm", "pack", "--json", "--ignore-scripts", "--pack-destination", str(out_dir)], cwd=project)
    finally:
        manifest_path.write_bytes(original)
    if packed.returncode:
        raise ReleaseError(f"npm pack failed:\n{packed.stderr}")
    entry = json.loads(packed.stdout)[0]
    tarball = out_dir / entry["filename"]
    check_archive(tarball, entry, manifest["name"], version)
    return Candidate(manifest["name"], version, head_commit(project), tarball, entry["integrity"])


def check_archive(tarball, entry, name, version):
    digest = "sha512-" + base64.b64encode(hashlib.sha512(tarball.read_bytes()).digest()).decode()
    if digest != entry["integrity"]:
        raise ReleaseError(f"tarball on disk ({digest}) does not match npm pack integrity ({entry['integrity']})")
    paths = {file["path"] for file in entry["files"]}
    if SKILL_ENTRY not in paths:
        raise ReleaseError(f"archive is missing {SKILL_ENTRY}")
    stray = sorted(p for p in paths if not (p.startswith(SKILL_ENTRY.split("/")[0] + "/") or p in
                                            {"package.json", "README.md", "LICENSE"}))
    if stray:
        raise ReleaseError(f"archive holds unexpected files: {stray}")
    with tarfile.open(tarball) as archive:
        packed = json.load(archive.extractfile("package/package.json"))
    if (packed["name"], packed["version"]) != (name, version):
        raise ReleaseError(f"archive package.json is {packed['name']}@{packed['version']}, expected {name}@{version}")


@dataclass(frozen=True)
class Registry:
    """What npm says about one candidate: its version's integrity (None when unlisted) and the latest dist-tag."""
    integrity: str | None
    latest: str | None


def get_json(url):
    """Read a registry document. None means the registry answered 404."""
    request = urllib.request.Request(url, headers={"Cache-Control": "no-cache"})

    def attempt():
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                return json.load(response)
        except urllib.error.HTTPError as error:
            if error.code == 404:
                return None
            if error.code >= 500 or error.code == 429:
                raise TransientError(f"registry HTTP {error.code}") from error
            raise ReleaseError(f"registry answered HTTP {error.code} for {url}") from error
        except (urllib.error.URLError, TimeoutError, ConnectionError, http.client.IncompleteRead) as error:
            raise TransientError(f"registry unreachable: {error}") from error

    return retrying(attempt)


def read_version(base, name, version):
    return get_json(f"{base.rstrip('/')}/{name.replace('/', '%2f')}/{version}")


def read_integrity(base, candidate):
    document = read_version(base, candidate.name, candidate.version)
    if document is None:
        return None
    try:
        return document["dist"]["integrity"]
    except (KeyError, TypeError) as error:
        raise ReleaseError(f"npm lists {candidate.version} without an integrity") from error


def read_latest(base, name):
    document = read_version(base, name, "latest")
    return document["version"] if document else None


def read_registry(base, candidate):
    integrity = read_integrity(base, candidate)
    return Registry(integrity, read_latest(base, candidate.name))


def wait_for_registry(base, candidate):
    for poll in range(1, POLLS + 1):
        seen = read_integrity(base, candidate)
        if seen == candidate.integrity:
            return Registry(seen, read_latest(base, candidate.name))
        if seen:
            raise ReleaseError(f"npm holds {candidate.version} with integrity {seen}, expected {candidate.integrity}")
        print(f"waiting for npm to list {candidate.version} ({poll}/{POLLS})", flush=True)
        if poll < POLLS:
            delay(POLL_SECONDS)
    raise ReleaseError(f"npm does not list {candidate.name}@{candidate.version} yet; re-run the job to finish")


def decide(candidate, registry):
    """publish, already-published, or superseded. A conflicting publication raises."""
    seen = registry.integrity
    if seen == candidate.integrity:
        return "already-published"
    if seen:
        raise ReleaseError(f"npm holds {candidate.version} with integrity {seen}, this candidate is {candidate.integrity}")
    if registry.latest and parse_stable(registry.latest, "npm latest") > parse_stable(candidate.version, "candidate"):
        return "superseded"
    return "publish"


def is_latest(candidate, registry):
    return not registry.latest or parse_stable(candidate.version, "candidate") >= parse_stable(registry.latest, "npm latest")


def npm_version():
    out = run(["npm", "--version"])
    if out.returncode:
        raise ReleaseError(f"npm --version failed:\n{out.stderr}")
    return tuple(int(part) for part in out.stdout.strip().split(".")[:3])


def publish(base, candidate):
    if npm_version() < MIN_NPM:
        raise ReleaseError("npm 11.5.1 or later is required for trusted publishing")
    for attempt in range(1, ATTEMPTS + 1):
        done = run(["npm", "publish", str(candidate.tarball), "--access", "public", "--registry", base])
        sys.stdout.write(done.stdout)
        if not done.returncode:
            return
        sys.stderr.write(done.stderr)
        if decide(candidate, read_registry(base, candidate)) == "already-published":
            return
        if attempt == ATTEMPTS or not TRANSIENT.search(done.stderr):
            raise ReleaseError("npm publish failed and the registry does not list the version")
        delay(2 * attempt)


class GitHub:
    def __init__(self, repo):
        self.repo = repo

    def merged_pull_request(self, sha):
        """True when sha is the merge commit of a merged pull request into the release branch."""
        pages = self.get(f"commits/{sha}/pulls?per_page=100", "--paginate", "--slurp")
        return any(pull["base"]["ref"] == BRANCH and pull["merged_at"] is not None and pull["merge_commit_sha"] == sha
                   for page in pages for pull in page)

    def get(self, path, *flags, allow_missing=False):
        def attempt():
            done = run(["gh", "api", *flags, f"repos/{self.repo}/{path}"])
            if not done.returncode:
                return json.loads(done.stdout)
            if allow_missing and "HTTP 404" in done.stderr:
                return None
            if TRANSIENT.search(done.stderr):
                raise TransientError(done.stderr.strip())
            raise ReleaseError(f"gh api {path} failed:\n{done.stderr}")
        return retrying(attempt)

    def tag_commit(self, tag):
        """The commit a tag resolves to, or None when the tag does not exist."""
        ref = self.get(f"git/ref/tags/{tag}", allow_missing=True)
        if ref is None:
            return None
        target = ref["object"]
        for _ in range(5):
            if target["type"] == "commit":
                return target["sha"]
            if target["type"] != "tag":
                raise ReleaseError(f"tag {tag} points at a {target['type']}, not a commit")
            target = self.get(f"git/tags/{target['sha']}")["object"]
        raise ReleaseError(f"tag {tag} is nested too deeply")

    def guard_tag(self, candidate):
        commit = self.tag_commit(candidate.tag)
        if commit not in (None, candidate.sha):
            raise ReleaseError(f"tag {candidate.tag} already points at {commit}, not {candidate.sha}")
        return commit

    def release(self, tag):
        return self.get(f"releases/tags/{tag}", allow_missing=True)

    def ensure_release(self, candidate, latest):
        """Create the tag and release unless they exist. An existing release is never rewritten."""
        for attempt in range(1, ATTEMPTS + 1):
            tag_exists = self.guard_tag(candidate) is not None
            if self.release(candidate.tag):
                if not tag_exists:
                    raise ReleaseError(f"release {candidate.tag} has no matching tag")
                return "present"
            command = ["gh", "release", "create", candidate.tag, "--repo", self.repo, "--target", candidate.sha,
                       "--generate-notes", "--latest" if latest else "--latest=false"]
            if tag_exists:
                command.append("--verify-tag")  # gh ignores --target for an existing tag
            done = run(command)
            if not done.returncode:
                if self.guard_tag(candidate) is None:
                    raise ReleaseError(f"release {candidate.tag} was created without a tag")
                return "created"
            if attempt == ATTEMPTS or not TRANSIENT.search(done.stderr):
                raise ReleaseError(f"gh release create failed:\n{done.stderr}")
            delay(2 * attempt)


def release(project, base, repo, dry_run):
    with tempfile.TemporaryDirectory() as out:
        candidate = pack(project, Path(out))
        print("candidate", json.dumps(candidate.summary()), flush=True)
        github = GitHub(repo)
        registry = read_registry(base, candidate)
        decision = decide(candidate, registry)
        report = {"decision": decision, "candidate": candidate.summary(), "dry_run": dry_run, "actions": []}
        if decision == "superseded":
            print(f"::warning::npm latest is {registry.latest}, newer than candidate {candidate.version}; nothing to publish")
            return report
        github.guard_tag(candidate)
        latest = is_latest(candidate, registry)
        if dry_run:
            report["actions"] = (["npm publish"] if decision == "publish" else []) + \
                [f"gh release create {candidate.tag} --target {candidate.sha} (latest={latest})"
                 if not github.release(candidate.tag) else "release present"]
            return report
        if decision == "publish":
            publish(base, candidate)
            report["actions"].append("npm publish")
            registry = wait_for_registry(base, candidate)
            latest = is_latest(candidate, registry)
        report["actions"].append("release " + github.ensure_release(candidate, latest))
        return report


def report_merged(repo):
    sha = os.environ.get("GITHUB_SHA", "")
    if not re.fullmatch(r"[0-9a-f]{40}", sha):
        raise ReleaseError(f"GITHUB_SHA must be a full commit SHA, got {sha!r}")
    merged = GitHub(repo).merged_pull_request(sha)
    print(f"merged={str(merged).lower()}")
    if not merged:
        print(f"::notice::{sha} is not the merge commit of a merged pull request into {BRANCH}; it is validated but not published")
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as handle:
            handle.write(f"merged={str(merged).lower()}\n")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--project", type=Path, default=ROOT, help="package directory (a git checkout of GITHUB_SHA)")
    parser.add_argument("--registry", default=os.environ.get("RELEASE_REGISTRY", REGISTRY))
    parser.add_argument("--dry-run", action="store_true", help="pack and print the plan without publishing")
    parser.add_argument("--check-merged-pr", action="store_true",
                        help="only report whether GITHUB_SHA is a merged pull request's merge commit (merged=true|false)")
    args = parser.parse_args(argv)
    try:
        repo = os.environ.get("GITHUB_REPOSITORY", "")
        if not re.fullmatch(r"[\w.-]+/[\w.-]+", repo):
            raise ReleaseError(f"GITHUB_REPOSITORY must be owner/repo, got {repo!r}")
        if args.check_merged_pr:
            return report_merged(repo)
        report = release(args.project.resolve(), args.registry, repo, args.dry_run)
    except ReleaseError as error:
        print(f"::error::{error}")
        return 1
    print(json.dumps(report, indent=2))
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a") as handle:
            handle.write(f"**{report['candidate']['name']}@{report['candidate']['version']}**: {report['decision']}"
                         f" ({', '.join(report['actions']) or 'no changes'})\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
