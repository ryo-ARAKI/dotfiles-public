import json
import socket
import subprocess
import tempfile
import tomllib
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
LAUNCHER = ROOT / "config/fish/conf.d/95-codex-dgx.fish"
MUSE = "muse-glimmer-1.5:30b"
BF16 = MUSE + "-gguf-bf16"
FLINT = "flint-1.1:40b-a2b-q4_K_M"

# All external connections and the Codex process are replaced, including on failures.
STUB = r'''#!/usr/bin/python3
import json, os, sys, time
from pathlib import Path

name = Path(sys.argv[0]).name
args = sys.argv[1:]
env = os.environ
state = Path(env["HOME"]) / "master"
nv = any("18432" in a or "codex-dgx-nvfp4.sock" in a for a in args)
if nv:
    state = state.parent / "nv-master"
with (state.parent / "calls").open("a") as log:
    print(json.dumps([name, *args]), file=log)

if name == "ssh":
    if args[0] == "dgx":
        sys.exit(17)
    alias = "dgx" if nv else "spark-ollama-codex"
    assert args[args.index("-S")+1] == str(state.parent / ("codex-dgx-nvfp4.sock" if nv else "codex-dgx-local.sock"))
    if "dgx-muse check-int4" in args[-1]:
        assert not nv and args[-2] == alias and state.exists()
        assert "test ! -x ~/.local/bin/dgx-muse ||" in args[-1]
        sys.exit(1 if env.get("LOW_MEMORY") else 0)
    if "dgx-muse session" in args[-1]:
        assert args[-1].endswith("nvfp4" if nv else "bf16") and args[-2] == alias
        assert state.exists() and "ProxyCommand=false" in args
        if env.get("LEASE_FAIL"):
            sys.exit(127)
        if env.get("DROP_READY"):
            state.unlink()
        print("READY", flush=True)
        if env.get("BREAK_LEASE"):
            for _ in range(150):
                if (state.parent / "launched").exists():
                    sys.exit(255)
                time.sleep(.02)
        sys.stdin.read()
        (state.parent / "released").touch()
        sys.exit(0)
    assert args[-1] == alias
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
        if nv:
            assert args[args.index("-L")+1] == "127.0.0.1:18432:127.0.0.1:18432"
        if env.get("SSH_FAIL"):
            sys.exit(255)
        state.touch()
elif name == "ss":
    port = "18432" if nv else "11434"
    assert port in " ".join(args)
    if env.get("SS_FAIL"):
        sys.exit(1)
    if state.exists() or "OWNER" in env:
        pid = env.get("OWNER", "4123")
        print(f'LISTEN 0 128 127.0.0.1:{port} 0.0.0.0:* users:(("ssh",pid={pid},fd=4))')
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
    (state.parent / "launched").touch()
    if env.get("BREAK_LEASE"):
        time.sleep(20)
    if "glimmer" in args:
        leaked = env.keys() & {"CODEX_OSS_BASE_URL", "CODEX_OSS_PORT", "OLLAMA_HOST", "OPENAI_API_KEY", "CODEX_API_KEY"}
        assert not leaked, leaked
    print(json.dumps([os.getcwd(), env.get("CODEX_OSS_BASE_URL"), env.get("NO_PROXY"), args]))
    sys.exit(int(env.get("CODEX_RC", "23")))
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
            TAGS=json.dumps({"models": [{"name": tag} for tag in (MUSE, BF16, FLINT, "embeddinggemma-2:740m")]}),
        )

    def fish(self, script, **env):
        return subprocess.run(
            ["fish", "--no-config", "-c", f'source "{LAUNCHER}"; or exit 99; {script}'],
            cwd=self.cwd, env=self.env | env, capture_output=True, text=True, timeout=10,
        )

    def calls(self, name):
        lines = (self.home / "calls").read_text().splitlines()
        return [args for tool, *args in map(json.loads, lines) if tool == name]

    def tunnel_starts(self):
        return sum("-fNM" in args for args in self.calls("ssh"))

    def reset_tunnel_and_calls(self, *, master=None):
        for name in ("master", "nv-master", "launched", "released", "calls"):
            (self.home / name).unlink(missing_ok=True)
        if master:
            (self.home / master).touch()

    def assert_launch(self, result, tag, effort):
        self.assertEqual(result.returncode, 23, result.stderr)
        cwd, url, no_proxy, args = json.loads(result.stdout)
        self.assertEqual(cwd, str(self.cwd))
        self.assertIn("127.0.0.1", no_proxy.split(","))
        pairs = list(zip(args, args[1:]))
        self.assertIn(("--sandbox", "workspace-write"), pairs)
        self.assertIn(("--ask-for-approval", "on-request"), pairs)
        self.assertNotIn("--profile", args)
        config = tomllib.loads("\n".join(value for flag, value in pairs if flag == "-c"))
        self.assertEqual(config["approvals_reviewer"], "user")
        self.assertEqual(config.get("model_reasoning_effort"), effort)
        if tag == "glimmer":
            self.assertEqual([v for k, v in pairs if k == "-m"], [tag])
            self.assertIsNone(url)
            self.assertNotIn("--oss", args)
            self.assertFalse(self.calls("curl"))
            self.assertEqual(config["model_provider"], "dgx_muse")
            provider = config["model_providers"]["dgx_muse"]
            self.assertEqual(provider["base_url"], "http://127.0.0.1:18432/v1")
            self.assertEqual(provider["wire_api"], "responses")
            self.assertIs(provider["requires_openai_auth"], False)
        else:
            self.assertEqual(url, "http://127.0.0.1:11434/v1")
            self.assertEqual(args[:5], ["--oss", "--local-provider", "ollama", "-m", tag])
        return args

    def test_launch_and_reuse(self):
        for command, tag, effort in (("codex-muse", MUSE, "high"), ("codex-flint", FLINT, None)):
            result = self.fish(f"{command} --no-alt-screen 'a b *' ''")
            args = self.assert_launch(result, tag, effort)
            self.assertEqual(args[-3:], ["--no-alt-screen", "a b *", ""])
        self.assertEqual(self.tunnel_starts(), 1)

    def test_muse_help_is_local(self):
        for flags in ("--help", "--nvfp4 --xhigh -h"):
            with self.subTest(flags=flags):
                self.reset_tunnel_and_calls()
                result = self.fish("codex-muse " + flags)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertFalse((self.home / "calls").exists())
                for option in ("codex-muse", "INT4", "--bf16", "--nvfp4", "--xhigh"):
                    self.assertIn(option, result.stdout)

    def test_muse_xhigh_forwards_codex_arguments(self):
        for tail in (["--", "--profile=deep"], ["--", "--help"], ["exec", "--help"]):
            with self.subTest(tail=tail):
                self.reset_tunnel_and_calls()
                result = self.fish("codex-muse --xhigh " + " ".join(tail))
                args = self.assert_launch(result, MUSE, "xhigh")
                self.assertNotIn("--xhigh", args)
                self.assertEqual(args[-2:], tail)

    def test_conflicting_overrides_stop_before_connection(self):
        for command, cases in (
            ("codex-flint", (
                "--profile deep", "exec -mother", "--cloud", "--remote=ws://other",
                "-a never", "--yolo", "--approve-for-me", "--sandbox=danger-full-access",
                "-c 'model_providers.ollama.base_url = \"http://other\"'",
                "--config=approvals_reviewer=auto_review",
            )),
            ("codex-muse", (
                "--bf16 --nvfp4", "--nvfp4 --bf16", "--bf16 --bf16",
                "--xhigh --xhigh", "--nvfp4 --xhigh --nvfp4",
                "--nvfp4 --oss", "--bf16 --local-provider ollama",
                "--nvfp4 -c 'model_provider=other'", "--nvfp4 exec --effort low",
                "--nvfp4 -c 'permissions.x={}'", "--nvfp4 -c 'sandbox_workspace_write.network_access=true'",
                "--nvfp4 --config=approval_policy=never", "--bf16 --add-dir /",
                "--bf16 --dangerously-bypass-hook-trust",
            )),
        ):
            for args in cases:
                with self.subTest(command=command, args=args):
                    self.reset_tunnel_and_calls()
                    result = self.fish(f"{command} {args}")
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

    def test_stale_socket_is_preserved_until_port_free_then_recovered_once(self):
        for port, filename, command, status, clients in (
            ("11434", "codex-dgx-local.sock", "dgx-connect", 0, 3),
            ("18432", "codex-dgx-nvfp4.sock", "codex-muse --nvfp4", 23, 2),
        ):
            with self.subTest(port=port):
                self.reset_tunnel_and_calls()
                sock = self.home / filename
                with socket.socket(socket.AF_UNIX) as stale:
                    stale.bind(str(sock))
                result = self.fish(command, OWNER="84123")
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(port, result.stderr)
                self.assertTrue(sock.is_socket())
                self.assertTrue(all("check" in a for a in self.calls("ssh")))

                with ThreadPoolExecutor(max_workers=clients) as pool:
                    results = list(pool.map(self.fish, [command] * clients))
                for result in results:
                    self.assertEqual(result.returncode, status, result.stderr)
                self.assertFalse(sock.exists())  # The stub tracks its master separately.
                self.assertEqual(self.tunnel_starts(), 1)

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
        self.reset_tunnel_and_calls(master="master")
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

    def test_models_disconnect_and_reconnect(self):
        result = self.fish("dgx-models")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), [MUSE, BF16, FLINT, "embeddinggemma-2:740m"])
        self.assertEqual(self.fish("dgx-disconnect").returncode, 0)
        self.assertFalse((self.home / "master").exists())
        self.assertEqual(self.fish("dgx-connect").returncode, 0)
        self.assertEqual(self.tunnel_starts(), 2)
        self.assertEqual(sum("exit" in a for a in self.calls("ssh")), 1)

    def test_unmanaged_forward_is_never_used_or_closed(self):
        result = self.fish("codex-muse", OWNER="84123")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("11434", result.stderr)
        self.fish("dgx-disconnect", OWNER="84123")
        self.assertTrue(all("check" in a for a in self.calls("ssh")))
        self.assertFalse(self.calls("curl") or self.calls("codex"))

    def test_master_without_its_listener_is_not_trusted(self):
        for port, master, command in (
            ("11434", "master", "codex-muse"),
            ("18432", "nv-master", "codex-muse --nvfp4"),
        ):
            with self.subTest(port=port):
                self.reset_tunnel_and_calls(master=master)
                result = self.fish(command, OWNER="41230")
                self.assertNotEqual(result.returncode, 0)
                self.assertFalse(self.calls("curl") or self.calls("codex"))
                self.assertIn(port, result.stderr)
                self.assertTrue(all("check" in a for a in self.calls("ssh")))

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
                self.reset_tunnel_and_calls(master="master" if endpoints else None)
                result = self.fish("codex-muse", **failure)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(diagnostic, result.stderr)
                self.assertTrue(self.calls("ss"))
                self.assertEqual([args[-1].rsplit("/", 1)[-1] for args in self.calls("curl")], endpoints)
                self.assertFalse(self.calls("codex"))

    def test_status_uses_normal_alias_without_a_tunnel(self):
        result = self.fish("dgx-status")
        self.assertEqual(result.returncode, 17, result.stderr)
        args, = self.calls("ssh")
        self.assertEqual(args[0], "dgx")
        self.assertIn("ollama ps && free -h && nvidia-smi", args[1])
        self.assertIn("dgx-muse status", args[1])
        self.assertFalse(self.calls("codex") or self.calls("curl"))

    def test_plain_codex_keeps_its_environment_and_arguments(self):
        wrapper = ROOT / "config/fish/functions/codex.fish"
        result = self.fish(f'source "{wrapper}"; codex-muse >/dev/null; codex --profile deep "a b"')
        self.assertEqual(result.returncode, 23, result.stderr)
        _, url, no_proxy, args = json.loads(result.stdout)
        self.assertEqual(url, self.env["CODEX_OSS_BASE_URL"])
        self.assertEqual(no_proxy, "example.org")
        self.assertEqual(args, ["--profile", "deep", "a b"])

    def test_selection_and_scoped_provider(self):
        for flags, tag, effort in (
            ("--bf16", BF16, "high"), ("--xhigh --bf16", BF16, "xhigh"),
            ("--nvfp4", "glimmer", "high"), ("--nvfp4 --xhigh", "glimmer", "xhigh"),
        ):
            with self.subTest(flags=flags):
                self.reset_tunnel_and_calls()
                result = self.fish(f"codex-muse {flags} --no-alt-screen -- '--bf16' 'a b *' ''",
                                   OLLAMA_HOST="wrong", OPENAI_API_KEY="dummy", CODEX_API_KEY="dummy")
                args = self.assert_launch(result, tag, effort)
                self.assertTrue((self.home / "released").exists())
                self.assertEqual(args[-5:], ["--no-alt-screen", "--", "--bf16", "a b *", ""])
                if tag == BF16:
                    self.assertEqual(len(self.calls("curl")), 2)

    def test_failed_reservation_does_not_launch_or_fall_back(self):
        for mode in ("--bf16", "--nvfp4"):
            with self.subTest(mode=mode):
                self.reset_tunnel_and_calls()
                result = self.fish("codex-muse " + mode, LEASE_FAIL="1")
                self.assertEqual(result.returncode, 127, result.stderr)
                self.assertFalse(self.calls("codex") or self.calls("curl"))
        self.reset_tunnel_and_calls()
        result = self.fish("codex-muse --bf16", TAGS=json.dumps({"models": [{"name": MUSE}]}))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(BF16, result.stderr)
        self.assertFalse(self.calls("codex"))
        self.assertTrue((self.home / "released").exists())

    def test_nvfp4_disconnect_leaves_ollama_connected(self):
        self.assertEqual(self.fish("codex-muse --nvfp4").returncode, 23)
        self.assertEqual(self.fish("dgx-connect").returncode, 0)
        self.assertTrue((self.home / "nv-master").exists())
        self.assertTrue((self.home / "master").exists())
        self.assertEqual(self.fish("dgx-disconnect --nvfp4").returncode, 0)
        self.assertFalse((self.home / "nv-master").exists())
        self.assertTrue((self.home / "master").exists())
        self.assertFalse(any("dgx-muse stop" in a[-1] for a in self.calls("ssh")))

    def test_lost_forward_after_reservation_never_reconnects(self):
        for mode, port, master in (("--bf16", "11434", None), ("--nvfp4", "18432", "nv-master")):
            with self.subTest(mode=mode, port=port):
                self.reset_tunnel_and_calls(master=master)
                result = self.fish("codex-muse " + mode, DROP_READY="1")
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(port, result.stderr)
                self.assertTrue((self.home / "released").exists())
                self.assertEqual(self.tunnel_starts(), 0 if master else 1)
                self.assertFalse(self.calls("codex") or self.calls("curl"))

    def test_lease_loss_aborts_codex_and_recovery_rechecks_state(self):
        result = self.fish("codex-muse --nvfp4", BREAK_LEASE="1")
        self.assertEqual(result.returncode, 255, result.stderr)
        self.assertIn("dgx-status", result.stderr)
        self.assertEqual(len(self.calls("codex")), 1)
        self.assertEqual(self.fish("codex-muse --nvfp4", CODEX_RC="0").returncode, 0)
        self.assertEqual(sum("dgx-muse session" in a[-1] for a in self.calls("ssh")), 2)

    def test_low_memory_blocks_int4_without_changing_flint(self):
        self.assertNotEqual(self.fish("codex-muse", LOW_MEMORY="1").returncode, 0)
        self.assertFalse(self.calls("codex"))
        self.assertEqual(self.fish("codex-flint", LOW_MEMORY="1").returncode, 23)

    def test_stop_exact_target_only(self):
        for command in ("dgx-muse-stop", "dgx-muse-stop --bf16 --nvfp4",
                        "dgx-muse-stop --int4", "dgx-disconnect --bf16"):
            self.assertEqual(self.fish(command).returncode, 2)
        for mode in ("bf16", "nvfp4"):
            self.assertEqual(self.fish("dgx-muse-stop --" + mode).returncode, 17)
        self.assertEqual(self.calls("ssh"), [["dgx", f"~/.local/bin/dgx-muse stop {m}"] for m in ("bf16", "nvfp4")])

    def test_flint_keeps_effort_options(self):
        result = self.fish('codex-flint exec --effort low')
        self.assertEqual(result.returncode, 23, result.stderr)
        self.assertEqual(self.calls("codex")[0][-3:], ["exec", "--effort", "low"])
