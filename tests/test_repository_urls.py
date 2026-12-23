"""Local-only Git URL import tests; no network connectivity needed."""
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
import subprocess
import tempfile
import unittest

from risk_evidence.contracts import EvidenceError, read_json
from risk_evidence.index_stage import build_index
from risk_evidence.repository_urls import validate_url
from risk_evidence.systems import init_system, repos


class RepositoryURLTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()

    def origin(self, name):
        path = self.root / name
        path.mkdir()
        (path / "README.md").write_text("# Local test origin\n")
        def git(*args):
            subprocess.run(["git", "-C", str(path), *args], check=True, capture_output=True)
        git("init", "-q")
        git("add", "README.md")
        git("-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm", "Test")
        return path

    def test_file_url_init_clone_and_local_repeat_index(self):
        origin = self.origin("source")
        output = self.root / "state"
        result = init_system("url-demo", "URL demo", [origin.as_uri()], output)
        config = result["config"]
        record = repos(config, "list")[0]
        local = Path(record["path"])
        self.assertEqual(record["url"], origin.as_uri())
        self.assertNotEqual(local, origin)
        self.assertFalse(local.is_relative_to(output))
        self.assertEqual((local / "README.md").read_bytes(), (origin / "README.md").read_bytes())
        first = build_index(config)
        second = build_index(config)
        self.assertEqual(first["indexed_files"], 1)
        self.assertEqual(second["structural_stats"]["reused"], 1)
        self.assertEqual(read_json(first["source_index"])["repositories"][0]["url"], origin.as_uri())

    def test_add_file_url_and_existing_checkout_metadata(self):
        original = self.origin("first")
        second = self.origin("second")
        config = init_system("demo", "Demo", [original], self.root / "state")["config"]
        rows = repos(config, "add", second.as_uri())
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[-1]["url"], second.as_uri())
        with self.assertRaisesRegex(EvidenceError, "already registered"):
            repos(config, "add", second.as_uri())
        third = self.origin("third")
        rows = repos(config, "add", str(third), url="https://other.example/group/repo.git")
        self.assertEqual(rows[-1]["path"], str(third))
        self.assertEqual(rows[-1]["url"], "https://other.example/group/repo.git")

    def test_failed_multi_url_import_does_not_leave_registered_checkout(self):
        first = self.origin("valid")
        invalid = self.root / "not-a-git-repo"
        invalid.mkdir()
        state = self.root / "state"
        with self.assertRaisesRegex(EvidenceError, "Git clone failed"):
            init_system("demo", "Demo", [first.as_uri(), invalid.as_uri()], state)
        self.assertFalse((state / "system.yaml").exists())
        self.assertEqual(list((self.root / "state-checkouts").iterdir()), [])

    def test_http_registration_clones_then_indexes(self):
        origin = self.origin("origin")
        bare = self.root / "public.git"
        subprocess.run(["git", "clone", "--bare", str(origin), str(bare)], check=True, capture_output=True)
        subprocess.run(["git", "-C", str(bare), "update-server-info"], check=True, capture_output=True)
        class QuietHandler(SimpleHTTPRequestHandler):
            def log_message(self, *_):
                pass
        try:
            server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=str(self.root)))
        except OSError:
            self.skipTest("Loopback server unavailable in this sandbox")
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            url = f"http://127.0.0.1:{server.server_address[1]}/public.git"
            config = init_system("http-demo", "HTTP demo", [url], self.root / "state")["config"]
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=5)
        # Server is offline: index and repeated index must still work.
        result = build_index(config)
        self.assertEqual(result["indexed_files"], 1)
        self.assertEqual(build_index(config)["structural_stats"]["reused"], 1)

    def test_protocol_and_secret_constraints(self):
        for url in ("http://git.example.net/group/repo.git", "https://git.example.net/group/repo.git", "ssh://git@git.example.net:2222/group/repo.git",
                    "git@git.example.net:group/repo.git"):
            self.assertEqual(validate_url(url)[0], url)
        for url in ("ext::fake", "https://user:secret@example.com/repo",
                    "https://token@example.com/repo", "https://example.com/repo?token=secret",
                    "https://example.com/repo#branch", "file://host/path", "https://-bad.example/repo"):
            with self.subTest(url=url), self.assertRaises(EvidenceError):
                validate_url(url)


if __name__ == "__main__":
    unittest.main()
