"""Behavior of scripts/release.py against a fake npm registry, fake `gh`, a real git checkout, and a real `npm pack`."""
import http.server
import json
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
import threading
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "release.py"
TOOLS = Path(__file__).resolve().parent / "fake_release_tools.py"
REAL_NPM = shutil.which("npm")
NAME = "@justjoshn/compose-ui-testing-robolectric-best-practices-skill"
OLD_INTEGRITY = "sha512-" + "A" * 86 + "=="


def git(project, *args):
    return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args],
                          cwd=project, check=True, capture_output=True, text=True).stdout.strip()


def make_project(directory):
    project = directory / "project"
    project.mkdir()
    manifest = json.loads((ROOT / "package.json").read_text())
    manifest["version"] = "2.0.0"
    (project / "package.json").write_text(json.dumps(manifest, indent=2) + "\n")
    for name in ("README.md", "LICENSE"):
        shutil.copyfile(ROOT / name, project / name)
    shutil.copytree(ROOT / "compose-ui-testing-robolectric-best-practices", project / "compose-ui-testing-robolectric-best-practices")
    git(project, "init", "-q")
    git(project, "add", "-A")
    git(project, "commit", "-q", "-m", "fixture")
    return project


class Registry(http.server.BaseHTTPRequestHandler):
    state_file = None

    def log_message(self, *args):
        pass

    def do_GET(self):
        state = json.loads(self.state_file.read_text())
        registry = state["registry"]
        status = registry["statuses"].pop(0) if registry["statuses"] else 200
        if status == 200 and not registry["exists"]:
            status = 404
        escaped = NAME.replace("/", "%2f")
        if self.path == f"/{escaped}":
            snapshot = registry["packument"]
            body = {"dist-tags": {"latest": snapshot["latest"]},
                    "versions": {v: {"dist": {"integrity": i}} for v, i in snapshot["versions"].items()}}
        else:
            version = self.path.removeprefix(f"/{escaped}/")
            assert self.path == f"/{escaped}/{version}", self.path
            if version == "latest":
                version = registry["latest"]
            integrity = registry["versions"].get(version)
            if registry["hidden"].get(version, 0) > 0:
                registry["hidden"][version] -= 1
                integrity = None
            status = 404 if integrity is None and status == 200 else status
            body = {"name": NAME, "version": version, "dist": {"integrity": integrity}}
        payload = json.dumps(body).encode() if status == 200 else b"{}"
        truncate = status == 200 and registry.get("truncate_next_success", False)
        if truncate:
            registry["truncate_next_success"] = False
        self.state_file.write_text(json.dumps(state))
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload[:7] if truncate else payload)


@unittest.skipUnless(REAL_NPM, "npm is required to build a real archive")
class ReleaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = tempfile.TemporaryDirectory()
        cls.fixture = make_project(Path(cls.base.name))

    @classmethod
    def tearDownClass(cls):
        cls.base.cleanup()

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        directory = Path(self.directory.name)
        self.project = directory / "project"
        shutil.copytree(self.fixture, self.project)
        self.sha = git(self.project, "rev-parse", "HEAD")
        self.state_file = directory / "state.json"
        self.state_file.write_text(json.dumps({
            "calls": [], "npm_version": "11.6.0", "publish_mode": "ok", "hidden_polls": 0,
            "published_files": [], "gh_api_failures": [], "create_failures": [],
            "registry": {"exists": True, "versions": {"1.0.1": OLD_INTEGRITY}, "latest": "1.0.1",
                         "previous_latest": None, "hidden": {}, "statuses": [],
                         "packument": {"latest": "1.0.1", "versions": {"1.0.1": OLD_INTEGRITY}}},
            "github": {"tags": {}, "tag_objects": {}, "releases": {}, "pulls": {}},
        }))
        bin_dir = directory / "bin"
        bin_dir.mkdir()
        for tool in ("npm", "gh"):
            wrapper = bin_dir / tool
            wrapper.write_text(f'#!/bin/sh\nexec "{sys.executable}" "{TOOLS}" {tool} "$@"\n')
            wrapper.chmod(0o755)
        handler = type("Handler", (Registry,), {"state_file": self.state_file})
        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        threading.Thread(target=self.server.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True).start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        self.env = {
            **os.environ, "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}", "FAKE_STATE": str(self.state_file),
            "REAL_NPM": REAL_NPM, "RELEASE_RETRY_DELAY": "0", "GITHUB_SHA": self.sha, "GITHUB_RUN_NUMBER": "1",
            "GITHUB_REPOSITORY": "octo/skill", "npm_config_cache": str(directory / "npm-cache"),
            "npm_config_update_notifier": "false", "npm_config_userconfig": os.devnull,
        }
        self.env.pop("GITHUB_STEP_SUMMARY", None)

    def state(self):
        return json.loads(self.state_file.read_text())

    def edit(self, change):
        state = self.state()
        change(state)
        self.state_file.write_text(json.dumps(state))

    def release(self, *flags, **env):
        done = subprocess.run(
            [sys.executable, "-I", str(SCRIPT), "--project", str(self.project),
             "--registry", f"http://127.0.0.1:{self.server.server_port}", *flags],
            env={**self.env, **env}, capture_output=True, text=True)
        self.last = done
        return done

    def succeeds(self, *flags, **env):
        done = self.release(*flags, **env)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        return json.loads(done.stdout[done.stdout.index("\n{") + 1:])

    def fails(self, message, *flags, **env):
        done = self.release(*flags, **env)
        self.assertNotEqual(done.returncode, 0, done.stdout)
        self.assertIn(message, done.stdout + done.stderr)

    def writes(self):
        return [call for call in self.state()["calls"]]

    def publishes(self):
        return [call for call in self.writes() if call[0] == "npm"]

    def creates(self):
        return [call for call in self.writes() if call[0] == "gh"]

    def tag_commit(self, tag):
        return self.state()["github"]["tags"][tag]["object"]["sha"]

    def test_first_release_publishes_the_exact_tarball_then_tags_and_releases_the_commit(self):
        report = self.succeeds()
        self.assertEqual(report["decision"], "publish")
        state = self.state()
        self.assertEqual(state["registry"]["versions"]["2.0.0"], report["candidate"]["integrity"])
        self.assertEqual(state["registry"]["latest"], "2.0.0")
        self.assertEqual(self.tag_commit("v2.0.0"), self.sha)
        release = state["github"]["releases"]["v2.0.0"]
        self.assertEqual((release["target"], release["latest"], release["generated_notes"]), (self.sha, True, True))
        self.assertEqual(len(self.publishes()), 1)

    def test_archive_is_the_skill_at_the_candidate_version_and_the_checkout_is_untouched(self):
        before = (self.project / "package.json").read_bytes()
        self.succeed_with_run("5")
        self.assertEqual((self.project / "package.json").read_bytes(), before)
        (tarball,) = self.state()["published_files"]
        with tarfile.open(tarball) as archive:
            names = archive.getnames()
            manifest = json.load(archive.extractfile("package/package.json"))
        self.assertEqual(manifest["version"], "2.0.4")
        self.assertIn("package/compose-ui-testing-robolectric-best-practices/SKILL.md", names)
        self.assertTrue(all(n.startswith("package/compose-ui-testing-robolectric-best-practices/") or
                            n in {"package/package.json", "package/README.md", "package/LICENSE"} for n in names), names)

    def test_truncated_registry_response_is_retried(self):
        self.edit(lambda state: state["registry"].update(truncate_next_success=True))
        report = self.succeeds("--dry-run")
        self.assertEqual(report["decision"], "publish")
        self.assertIn("transient failure", self.last.stdout)
        self.assertEqual(self.writes(), [])

    def succeed_with_run(self, number):
        return self.succeeds(GITHUB_RUN_NUMBER=number)

    def test_version_is_the_floor_plus_the_run_number(self):
        for floor, run, expected in (("2.0.0", "1", "2.0.0"), ("2.0.0", "8", "2.0.7"), ("2.1.3", "5", "2.1.7")):
            with self.subTest(floor=floor, run=run):
                manifest = json.loads((self.project / "package.json").read_text())
                manifest["version"] = floor
                (self.project / "package.json").write_text(json.dumps(manifest))
                report = self.succeeds("--dry-run", GITHUB_RUN_NUMBER=run)
                self.assertEqual(report["candidate"]["version"], expected)

    def test_unusable_floor_or_run_number_is_rejected_before_any_write(self):
        manifest = json.loads((self.project / "package.json").read_text())
        manifest["version"] = "2.0.0-beta.1"
        (self.project / "package.json").write_text(json.dumps(manifest))
        self.fails("stable X.Y.Z", "--dry-run")
        manifest["version"] = "2.0.0"
        (self.project / "package.json").write_text(json.dumps(manifest))
        self.fails("positive integer", "--dry-run", GITHUB_RUN_NUMBER="0")
        self.assertEqual(self.writes(), [])

    def test_checkout_must_be_the_commit_being_released(self):
        self.fails("is not GITHUB_SHA", GITHUB_SHA="0" * 40)
        self.assertEqual(self.writes(), [])

    def test_rerun_after_publish_finishes_the_missing_release_without_publishing_again(self):
        self.succeeds()
        self.edit(lambda s: (s["github"]["releases"].clear(), s["github"]["tags"].clear(), s["calls"].clear()))
        self.succeeds()
        self.assertEqual(self.publishes(), [])
        self.assertEqual(self.tag_commit("v2.0.0"), self.sha)

    def test_rerun_after_everything_finished_changes_nothing(self):
        self.succeeds()
        self.edit(lambda s: s["calls"].clear())
        self.assertEqual(self.succeeds()["decision"], "already-published")
        self.assertEqual(self.writes(), [])

    def test_existing_release_is_never_rewritten(self):
        self.succeeds()
        before = self.state()["github"]
        self.edit(lambda s: s["calls"].clear())
        self.succeeds()
        self.assertEqual(self.state()["github"], before)
        self.assertEqual(self.writes(), [])

    def test_lost_publish_response_is_resolved_from_the_registry(self):
        self.edit(lambda s: s.update(publish_mode="lose-response"))
        self.succeeds()
        self.assertEqual(len(self.publishes()), 1)
        self.assertIn("v2.0.0", self.state()["github"]["releases"])

    def test_failed_publish_leaves_no_tag_or_release(self):
        self.edit(lambda s: s.update(publish_mode="auth"))
        self.fails("npm publish failed")
        self.assertEqual(self.state()["github"]["tags"], {})
        self.assertEqual(self.state()["github"]["releases"], {})
        self.assertEqual(len(self.publishes()), 1, "authentication failures are not retried")

    def test_nothing_is_tagged_until_npm_lists_the_version(self):
        self.edit(lambda s: s.update(hidden_polls=3))
        self.succeeds()
        self.assertIn("v2.0.0", self.state()["github"]["releases"])
        self.edit(lambda s: (s["registry"]["versions"].pop("2.0.0"), s["github"]["releases"].clear(),
                             s["github"]["tags"].clear(), s.update(hidden_polls=1000)))
        self.fails("does not list", GITHUB_RUN_NUMBER="1")
        self.assertEqual(self.state()["github"]["tags"], {})

    def test_publication_is_confirmed_while_the_full_package_metadata_is_stale(self):
        self.succeeds()
        self.assertIn("v2.0.0", self.state()["github"]["releases"])
        self.assertEqual(len(self.publishes()), 1)

    def test_version_listing_lag_beyond_a_minute_of_polls_is_waited_out(self):
        self.edit(lambda s: s.update(hidden_polls=30))
        self.succeeds()
        self.assertIn("v2.0.0", self.state()["github"]["releases"])
        self.assertEqual(len(self.publishes()), 1)

    def test_confirmation_gives_up_after_its_budget_without_sleeping_after_the_last_poll(self):
        self.edit(lambda s: s.update(hidden_polls=1000))
        self.fails("(60/60)")
        self.assertNotIn("(61/60)", self.last.stdout)
        self.assertEqual(self.state()["registry"]["hidden"]["2.0.0"], 1000 - 60)
        self.assertEqual(self.state()["github"]["releases"], {})

    def test_transient_registry_and_github_errors_are_retried(self):
        self.edit(lambda s: (s["registry"].update(statuses=[503, 503]),
                             s.update(gh_api_failures=["gh: Service Unavailable (HTTP 503)"],
                                      create_failures=["error connecting: dial tcp: i/o timeout"])))
        self.succeeds()
        self.assertEqual(len(self.creates()), 2)
        self.assertIn("v2.0.0", self.state()["github"]["releases"])

    def test_registry_and_github_auth_errors_are_not_mistaken_for_missing(self):
        self.edit(lambda s: s["registry"].update(statuses=[401]))
        self.fails("HTTP 401")
        self.edit(lambda s: s.update(gh_api_failures=["gh: Bad credentials (HTTP 401)"]))
        self.fails("Bad credentials")
        self.assertEqual(self.writes(), [])

    def test_registry_that_never_recovers_fails_without_writes(self):
        self.edit(lambda s: s["registry"].update(statuses=[503] * 20))
        self.fails("still failing")
        self.assertEqual(self.writes(), [])

    def test_package_missing_from_the_registry_is_a_first_publish(self):
        self.edit(lambda s: s["registry"].update(exists=False, versions={}, latest=None))
        self.assertEqual(self.succeeds()["decision"], "publish")

    def test_unpublished_older_candidate_cannot_move_latest_backward(self):
        self.edit(lambda s: s["registry"].update(versions={"2.0.5": OLD_INTEGRITY}, latest="2.0.5"))
        self.assertEqual(self.succeeds()["decision"], "superseded")
        self.assertEqual(self.writes(), [])
        self.assertEqual(self.state()["registry"]["latest"], "2.0.5")

    def test_published_older_candidate_gets_its_release_without_becoming_latest(self):
        self.succeeds()
        self.edit(lambda s: (s["registry"]["versions"].update({"2.0.5": OLD_INTEGRITY}),
                             s["registry"].update(latest="2.0.5"),
                             s["github"]["releases"].clear(), s["github"]["tags"].clear(), s["calls"].clear()))
        self.succeeds()
        self.assertEqual(self.publishes(), [])
        self.assertEqual(self.state()["github"]["releases"]["v2.0.0"]["latest"], False)
        self.assertEqual(self.state()["registry"]["latest"], "2.0.5")

    def test_version_published_with_other_content_is_a_conflict(self):
        self.edit(lambda s: s["registry"]["versions"].update({"2.0.0": OLD_INTEGRITY}))
        self.fails("holds 2.0.0 with integrity")
        self.assertEqual(self.writes(), [])

    def test_tag_on_another_commit_stops_the_release_before_publishing(self):
        other = "1" * 40
        self.edit(lambda s: s["github"]["tags"].update({"v2.0.0": {"object": {"type": "commit", "sha": other}}}))
        self.fails(f"already points at {other}")
        self.assertEqual(self.writes(), [])

    def test_annotated_tag_on_the_commit_is_accepted_and_reused(self):
        self.edit(lambda s: (s["github"]["tags"].update({"v2.0.0": {"object": {"type": "tag", "sha": "a" * 40}}}),
                             s["github"]["tag_objects"].update({"a" * 40: {"object": {"type": "commit", "sha": self.sha}}})))
        self.succeeds()
        (create,) = self.creates()
        self.assertIn("--verify-tag", create)
        self.assertIn(self.sha, create)

    def test_annotated_tag_on_another_commit_is_a_conflict(self):
        other = "2" * 40
        self.edit(lambda s: (s["github"]["tags"].update({"v2.0.0": {"object": {"type": "tag", "sha": "a" * 40}}}),
                             s["github"]["tag_objects"].update({"a" * 40: {"object": {"type": "commit", "sha": other}}})))
        self.fails(f"already points at {other}")
        self.assertEqual(self.publishes(), [])

    def test_npm_too_old_for_trusted_publishing_stops_before_publishing(self):
        self.edit(lambda s: s.update(npm_version="11.5.0"))
        self.fails("npm 11.5.1 or later")
        self.assertEqual(self.writes(), [])

    def merged_gate(self, pulls, **env):
        output = Path(self.directory.name) / "output"
        output.write_text("")
        self.edit(lambda s: s["github"]["pulls"].update({self.sha: pulls}))
        done = self.release("--check-merged-pr", GITHUB_OUTPUT=str(output), **env)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        return output.read_text().strip()

    def pull(self, **overrides):
        return {"base": {"ref": "main"}, "merged_at": "2026-12-01T00:00:00Z", "merge_commit_sha": self.sha, **overrides}

    def test_merge_commit_of_a_merged_pull_request_into_main_publishes(self):
        self.assertEqual(self.merged_gate([self.pull()]), "merged=true")

    def test_direct_push_unmerged_other_base_or_other_merge_commit_does_not_publish(self):
        for name, pulls in (
            ("direct push", []),
            ("unmerged", [self.pull(merged_at=None)]),
            ("other base", [self.pull(base={"ref": "release"})]),
            ("pull request that only contains the commit", [self.pull(merge_commit_sha="3" * 40)]),
        ):
            with self.subTest(name):
                self.assertEqual(self.merged_gate(pulls), "merged=false")
        self.assertEqual(self.writes(), [])

    def test_gate_error_is_not_read_as_unmerged(self):
        for status in (403, 404):
            with self.subTest(status=status):
                self.edit(lambda s: s.update(gh_api_failures=[f"gh: Request failed (HTTP {status})"]))
                self.fails(f"HTTP {status}", "--check-merged-pr")

    def test_dry_run_reports_the_plan_and_writes_nothing(self):
        report = self.succeeds("--dry-run")
        self.assertEqual(report["decision"], "publish")
        self.assertIn("npm publish", report["actions"])
        self.assertEqual(self.writes(), [])
        self.assertEqual(self.state()["registry"]["versions"], {"1.0.1": OLD_INTEGRITY})


if __name__ == "__main__":
    unittest.main()
