import json
import socket
import subprocess
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
LAUNCHER = ROOT / "config/fish/conf.d/95-codex-dgx.fish"
MUSE = "muse-glimmer-1.5:30b"
FLINT = "flint-1.1:40b-a2b-q4_K_M"

# All external connections and the Codex process are replaced, including on failures.
STUB = r'''#!/usr/bin/python3
import json, os, sys
from pathlib import Path

name = Path(sys.argv[0]).name
args = sys.argv[1:]
env = os.environ
state = Path(env["HOME"]) / "master"
with (state.parent / "calls").open("a") as log:
    print(json.dumps([name, *args]), file=log)

if name == "ssh":
    if args[0] == "dgx":
        sys.exit(17)
    assert args[-1] == "spark-ollama-codex"
    assert args[args.index("-S")+1] == str(state.parent / "codex-dgx-local.sock")
    if "-O" in args:
        if not state.exists():
            sys.exit(255)
        if args[args.index("-O")+1] == "check":
            print("Master running (pid=4123)\r", file=sys.stderr)
        else:
            assert "exit" in args
            state.unlink()
    else:
        assert "ExitOnForwardFailure=yes" in args
        assert "-4" in args and "-fNM" in args
        if env.get("SSH_FAIL"):
            sys.exit(255)
        state.touch()
elif name == "ss":
    assert "11434" in " ".join(args)
    if env.get("SS_FAIL"):
        sys.exit(1)
    if state.exists() or "OWNER" in env:
        pid = env.get("OWNER", "4123")
        print(f'LISTEN 0 128 127.0.0.1:11434 0.0.0.0:* users:(("ssh",pid={pid},fd=4))')
elif name == "curl":
    assert args[0] == "-q" and args[args.index("--noproxy")+1] == "*"
    assert "--max-time" in args
    assert args[-1].startswith("http://127.0.0.1:11434/api/")
    endpoint = args[-1].split("/")[-1]
    print(env[endpoint.upper()])
    if endpoint == "tags" and env.get("DROP"):
        state.unlink()
    if env.get("CURL_FAIL") == endpoint:
        sys.exit(28)  # valid-looking data followed by a transport failure
elif name == "codex":
    print(json.dumps([os.getcwd(), env.get("CODEX_OSS_BASE_URL"), env.get("NO_PROXY"), args]))
    sys.exit(23)
'''


class DgxLocalTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.cwd = self.home / "Julia project"
        self.cwd.mkdir()
        (self.home / ".ssh").mkdir()
        for tool in ("ssh", "ss", "curl", "codex"):
            stub = self.home / tool
            stub.write_text(STUB)
            stub.chmod(0o755)
        self.env = dict(
            HOME=str(self.home), XDG_RUNTIME_DIR=str(self.home), PATH=f"{self.home}:/usr/bin:/bin",
            CODEX_OSS_BASE_URL="http://wrong.invalid/v1", CODEX_OSS_PORT="11436",
            NO_PROXY="example.org", VERSION='{"version":"0.40.26"}',
            TAGS=json.dumps({"models": [{"name": tag} for tag in (MUSE, FLINT, "embeddinggemma-2:740m")]}),
        )

    def fish(self, script, **env):
        return subprocess.run(
            ["fish", "--no-config", "-c", f'source "{LAUNCHER}"; or exit 99; {script}'],
            cwd=self.cwd, env=self.env | env, capture_output=True, text=True, timeout=10,
        )

    def calls(self, name):
        lines = (self.home / "calls").read_text().splitlines()
        return [args for tool, *args in map(json.loads, lines) if tool == name]

    def reset_tunnel_and_calls(self, *, connected=False):
        master = self.home / "master"
        if connected:
            master.touch()
        else:
            master.unlink(missing_ok=True)
        (self.home / "calls").unlink(missing_ok=True)

    def test_launch_and_reuse(self):
        for command, tag in (("codex-muse", MUSE), ("codex-flint", FLINT)):
            result = self.fish(f"{command} --no-alt-screen 'a b *' ''")
            self.assertEqual(result.returncode, 23, result.stderr)
            cwd, url, no_proxy, args = json.loads(result.stdout)
            self.assertEqual(cwd, str(self.cwd))
            self.assertEqual(url, "http://127.0.0.1:11434/v1")
            self.assertIn("127.0.0.1", no_proxy.split(","))
            self.assertEqual(args[:5], ["--oss", "--local-provider", "ollama", "-m", tag])
            self.assertEqual(args[-3:], ["--no-alt-screen", "a b *", ""])
            self.assertIn("workspace-write", args)
            self.assertIn("on-request", args)
            self.assertIn('approvals_reviewer="user"', args)
            self.assertNotIn("--profile", args)
            effort = [a for a in args if a.startswith("model_reasoning_effort=")]
            self.assertEqual(effort, ['model_reasoning_effort="high"'] if tag == MUSE else [])
        self.assertEqual(sum("-fNM" in a for a in self.calls("ssh")), 1)

    def test_muse_xhigh_and_literal_options(self):
        result = self.fish("codex-muse --xhigh -- '--profile=deep'")
        self.assertEqual(result.returncode, 23, result.stderr)
        args = self.calls("codex")[0]
        self.assertIn('model_reasoning_effort="xhigh"', args)
        self.assertNotIn("--xhigh", args)
        self.assertEqual(args[-2:], ["--", "--profile=deep"])

    def test_conflicting_overrides_stop_before_connection(self):
        for args in ("--profile deep", "exec -mother", "--cloud", "--remote=ws://other",
                     "-a never", "--yolo", "--approve-for-me", "--sandbox=danger-full-access",
                     "-c 'model_providers.ollama.base_url = \"http://other\"'",
                     "--config=approvals_reviewer=auto_review"):
            with self.subTest(args=args):
                result = self.fish(f"codex-flint {args}")
                self.assertEqual(result.returncode, 2, result.stderr)
        self.assertFalse((self.home / "calls").exists())

    def test_failed_ssh_preserves_status(self):
        result = self.fish("codex-flint", SSH_FAIL="1")
        self.assertEqual(result.returncode, 255, result.stderr)
        self.assertFalse(self.calls("curl") or self.calls("codex"))

    def test_incomplete_response_never_prints_a_success(self):
        for command, endpoint in (("dgx-connect", "version"), ("dgx-models", "tags")):
            with self.subTest(endpoint=endpoint):
                self.reset_tunnel_and_calls()
                result = self.fish(command, CURL_FAIL=endpoint)
                self.assertEqual(result.returncode, 28, result.stderr)
                self.assertEqual(result.stdout, "")
                self.assertIn(endpoint, result.stderr)

    def test_local_manifest_selection(self):
        for context in ("local", "remote"):
            result = subprocess.run(
                [str(ROOT / "install"), "--dry-run", "--context", context, "--only", LAUNCHER.name],
                env=self.env, cwd=ROOT, capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(f"~/.config/fish/conf.d/{LAUNCHER.name}" in result.stdout, context == "local")

    def test_stale_socket_is_recovered_once_under_contention(self):
        sock = self.home / "codex-dgx-local.sock"
        with socket.socket(socket.AF_UNIX) as stale:
            stale.bind(str(sock))
        with ThreadPoolExecutor(max_workers=3) as pool:
            results = list(pool.map(self.fish, ["dgx-connect"] * 3))
        for result in results:
            self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(sock.exists())  # The stub records its master in a separate file.
        self.assertEqual(sum("-fNM" in args for args in self.calls("ssh")), 1)

    def test_live_unrecognized_socket_is_preserved(self):
        sock = self.home / "codex-dgx-local.sock"
        with socket.socket(socket.AF_UNIX) as live:
            live.bind(str(sock))
            live.listen()
            result = self.fish("dgx-connect")
            self.assertNotEqual(result.returncode, 0)
            self.assertTrue(sock.is_socket())
            self.assertTrue(all("check" in a for a in self.calls("ssh")))

    def test_unsafe_runtime_and_symlink_are_rejected(self):
        self.cwd.chmod(0o755)
        self.assertNotEqual(self.fish("dgx-connect", XDG_RUNTIME_DIR=str(self.cwd)).returncode, 0)
        sock = self.home / "codex-dgx-local.sock"
        sock.symlink_to(self.home / "missing")
        self.assertNotEqual(self.fish("dgx-connect").returncode, 0)
        self.assertTrue(sock.is_symlink())
        self.assertFalse((self.home / "calls").exists())

    def test_api_failure_leaves_existing_master_running(self):
        self.reset_tunnel_and_calls(connected=True)
        result = self.fish("dgx-connect", CURL_FAIL="version")
        self.assertEqual(result.returncode, 28)
        self.assertTrue((self.home / "master").exists())
        self.assertTrue(all("check" in a for a in self.calls("ssh")))

    def test_regular_file_is_preserved(self):
        sock = self.home / "codex-dgx-local.sock"
        sock.touch()
        result = self.fish("codex-muse")
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue(sock.exists())
        self.assertFalse((self.home / "calls").exists())

    def test_occupied_port_blocks_stale_cleanup(self):
        sock = self.home / "codex-dgx-local.sock"
        with socket.socket(socket.AF_UNIX) as stale:
            stale.bind(str(sock))
        result = self.fish("dgx-connect", OWNER="84123")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("11434", result.stderr)
        self.assertTrue(sock.is_socket())
        self.assertTrue(all("check" in a for a in self.calls("ssh")))

    def test_models_disconnect_and_reconnect(self):
        result = self.fish("dgx-models")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), [MUSE, FLINT, "embeddinggemma-2:740m"])
        self.assertEqual(self.fish("dgx-disconnect").returncode, 0)
        self.assertFalse((self.home / "master").exists())
        self.assertEqual(self.fish("dgx-connect").returncode, 0)
        self.assertEqual(sum("-fNM" in a for a in self.calls("ssh")), 2)
        self.assertEqual(sum("exit" in a for a in self.calls("ssh")), 1)

    def test_unmanaged_forward_is_never_used_or_closed(self):
        result = self.fish("codex-muse", OWNER="84123")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("11434", result.stderr)
        self.fish("dgx-disconnect", OWNER="84123")
        self.assertTrue(all("check" in a for a in self.calls("ssh")))
        self.assertFalse(self.calls("curl") or self.calls("codex"))

    def test_master_without_its_listener_is_not_trusted(self):
        (self.home / "master").touch()
        result = self.fish("codex-muse", OWNER="41230")
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(self.calls("curl") or self.calls("codex"))

    def test_failures_stop_before_codex(self):
        both_endpoints = ["version", "tags"]
        for failure, endpoints, diagnostic in (
            (dict(SS_FAIL="1"), [], "11434"),
            (dict(CURL_FAIL="version"), ["version"], "version"),
            (dict(VERSION="{}"), ["version"], "version"),
            (dict(CURL_FAIL="tags"), both_endpoints, "tags"),
            (dict(TAGS="not JSON"), both_endpoints, "tags"),
            (dict(TAGS=json.dumps({"models": [{"name": MUSE + "\nother"}]})), both_endpoints, "tags"),
            (dict(TAGS=json.dumps({"models": [{"name": MUSE + "-extra"}]})), both_endpoints, MUSE),
            (dict(TAGS='{"models":[]}'), both_endpoints, MUSE),
            (dict(DROP="1"), both_endpoints, "11434"),
        ):
            with self.subTest(failure=failure):
                # API errors start with a known tunnel. Only the listener failure needs a cold start.
                self.reset_tunnel_and_calls(connected=bool(endpoints))
                result = self.fish("codex-muse", **failure)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(diagnostic, result.stderr)
                self.assertTrue(self.calls("ss"))
                self.assertEqual([args[-1].rsplit("/", 1)[-1] for args in self.calls("curl")], endpoints)
                self.assertFalse(self.calls("codex"))

    def test_status_uses_normal_alias_without_a_tunnel(self):
        result = self.fish("dgx-status")
        self.assertEqual(result.returncode, 17, result.stderr)
        self.assertEqual(self.calls("ssh"), [["dgx", "ollama ps && free -h && nvidia-smi"]])

    def test_plain_codex_keeps_its_environment_and_arguments(self):
        wrapper = ROOT / "config/fish/functions/codex.fish"
        result = self.fish(f'source "{wrapper}"; codex-muse >/dev/null; codex --profile deep "a b"')
        self.assertEqual(result.returncode, 23, result.stderr)
        _, url, no_proxy, args = json.loads(result.stdout)
        self.assertEqual(url, self.env["CODEX_OSS_BASE_URL"])
        self.assertEqual(no_proxy, "example.org")
        self.assertEqual(args, ["--profile", "deep", "a b"])
