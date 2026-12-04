"""Stand-ins for `npm` and `gh` used by test_release.py.

Usage: fake_release_tools.py npm|gh ARGS... State lives in the JSON file named by FAKE_STATE, so the
test process (which serves the registry over HTTP) and these subprocesses see the same world.
`npm pack` runs the real npm so the archive under test is a real one.
"""
import base64
import hashlib
import json
import os
import sys
import tarfile
from pathlib import Path

STATE = Path(os.environ["FAKE_STATE"])


def load():
    return json.loads(STATE.read_text())


def save(state):
    STATE.write_text(json.dumps(state))


def record(state, *call):
    state["calls"].append(list(call))


def npm(args):
    state = load()
    if args[0] == "pack":
        os.execv(os.environ["REAL_NPM"], [os.environ["REAL_NPM"], *args])
    if args[0] == "--version":
        print(state["npm_version"])
        return 0
    assert args[0] == "publish", args
    assert "--tag" not in args, args
    assert args[2:4] == ["--access", "public"], args
    tarball = Path(args[1])
    record(state, "npm", *args)
    with tarfile.open(tarball) as archive:
        manifest = json.load(archive.extractfile("package/package.json"))
    version = manifest["version"]
    registry = state["registry"]
    mode = state["publish_mode"]
    if mode == "auth":
        save(state)
        print("npm error code ENEEDAUTH", file=sys.stderr)
        return 1
    if version in registry["versions"]:
        save(state)
        print("npm error code E403\nnpm error You cannot publish over the previously published versions", file=sys.stderr)
        return 1
    integrity = "sha512-" + base64.b64encode(hashlib.sha512(tarball.read_bytes()).digest()).decode()
    registry["exists"] = True
    registry["versions"][version] = integrity
    registry["previous_latest"] = registry["latest"]
    registry["latest"] = version
    registry["hidden"][version] = state["hidden_polls"]
    kept = STATE.parent / tarball.name
    kept.write_bytes(tarball.read_bytes())
    state["published_files"].append(str(kept))
    save(state)
    if mode == "lose-response":
        print("npm error code ETIMEDOUT", file=sys.stderr)
        return 1
    return 0


def respond(body):
    print(json.dumps(body))
    return 0


def gh_api(state, path, args):
    failures = state["gh_api_failures"]
    if failures:
        stderr = failures.pop(0)
        save(state)
        print(stderr, file=sys.stderr)
        return 1
    github = state["github"]
    if path.startswith("commits/") and "/pulls" in path:
        assert "--paginate" in args and "--slurp" in args, args
        return respond([github["pulls"].get(path.split("/")[1], [])])
    for prefix, table in (("git/ref/tags/", "tags"), ("git/tags/", "tag_objects"), ("releases/tags/", "releases")):
        if path.startswith(prefix):
            found = github[table].get(path[len(prefix):])
            if found is None:
                print('{"message":"Not Found"}')
                print("gh: Not Found (HTTP 404)", file=sys.stderr)
                return 1
            return respond(found)
    raise AssertionError(f"unexpected gh api path {path}")


def gh(args):
    state = load()
    if args[0] == "api":
        path = args[-1]
        assert path.startswith("repos/octo/skill/"), path
        return gh_api(state, path[len("repos/octo/skill/"):], args)
    assert args[:2] == ["release", "create"], args
    record(state, "gh", *args)
    if state["create_failures"]:
        stderr = state["create_failures"].pop(0)
        save(state)
        print(stderr, file=sys.stderr)
        return 1
    tag = args[2]
    option = {args[i]: args[i + 1] for i in range(len(args) - 1) if args[i] == "--target"}
    github = state["github"]
    if tag in github["releases"]:
        save(state)
        print("HTTP 422: Validation Failed (already_exists)", file=sys.stderr)
        return 1
    if tag not in github["tags"]:
        if "--verify-tag" in args:
            save(state)
            print("tag does not exist", file=sys.stderr)
            return 1
        github["tags"][tag] = {"object": {"type": "commit", "sha": option["--target"]}}
    github["releases"][tag] = {
        "tag_name": tag,
        "latest": "--latest" in args,
        "generated_notes": "--generate-notes" in args,
        "target": option["--target"],
    }
    save(state)
    return 0


if __name__ == "__main__":
    tool, *rest = sys.argv[1:]
    sys.exit({"npm": npm, "gh": gh}[tool](rest))
