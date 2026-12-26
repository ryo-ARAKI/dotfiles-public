import os
import tempfile
import subprocess
import tomllib
import unittest
from pathlib import Path


def read_toml(path: Path) -> dict:
    return tomllib.loads(path.read_text(encoding="utf-8"))


class InstallCliTests(unittest.TestCase):
    def test_install_generates_codex_config_from_public_and_private_fragments(self) -> None:
        repo_root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as tmp:
            temp_root = Path(tmp)
            private_repo = temp_root / "private"
            home = temp_root / "home"
            private_repo.mkdir()
            (private_repo / "manifest").mkdir()
            (private_repo / "config" / "codex").mkdir(parents=True)
            home.mkdir()

            (private_repo / "manifest" / "private.tsv").write_text("", encoding="utf-8")
            (private_repo / "config" / "codex" / "config.private.toml").write_text(
                '\n[projects."/tmp/private-project"]\ntrust_level = "trusted"\n',
                encoding="utf-8",
            )
            (private_repo / "config" / "codex" / "config.private.local.toml").write_text(
                '\n[plugins."ryo-workflows@ryo-private"]\nenabled = true\n',
                encoding="utf-8",
            )

            env = dict(os.environ)
            env["HOME"] = str(home)
            result = subprocess.run(
                ["./install", "--yes", "--context", "local", "--private", str(private_repo)],
                cwd=repo_root,
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )

            self.assertEqual(result.returncode, 0, msg=result.stderr)
            config_path = home / ".codex" / "config.toml"
            quick_profile_path = home / ".codex" / "quick.config.toml"
            deep_profile_path = home / ".codex" / "deep.config.toml"
            reviewer_profile_path = home / ".codex" / "reviewer.config.toml"
            rules_path = home / ".codex" / "rules" / "default.rules"
            self.assertTrue(config_path.exists())
            self.assertTrue(quick_profile_path.exists())
            self.assertTrue(deep_profile_path.exists())
            self.assertTrue(reviewer_profile_path.exists())
            self.assertTrue(rules_path.exists())
            public_fragment = (repo_root / "config" / "codex" / "config.public.toml").read_text(encoding="utf-8")
            private_fragment = (private_repo / "config" / "codex" / "config.private.toml").read_text(encoding="utf-8")
            private_local_fragment = (private_repo / "config" / "codex" / "config.private.local.toml").read_text(
                encoding="utf-8"
            )
            quick_profile = (repo_root / "config" / "codex" / "quick.config.toml").read_text(encoding="utf-8")
            deep_profile = (repo_root / "config" / "codex" / "deep.config.toml").read_text(encoding="utf-8")
            reviewer_profile = (repo_root / "config" / "codex" / "reviewer.config.toml").read_text(encoding="utf-8")
            expected_rules = (repo_root / "config" / "codex" / "rules" / "default.rules").read_text(encoding="utf-8")
            config_text = config_path.read_text(encoding="utf-8")
            self.assertEqual(
                config_text,
                f"{public_fragment}\n\n{private_fragment}\n\n{private_local_fragment}",
            )
            self.assertNotIn("[profiles.", config_text)
            self.assertNotIn("profile = \"", config_text)
            self.assertEqual(quick_profile_path.read_text(encoding="utf-8"), quick_profile)
            self.assertEqual(deep_profile_path.read_text(encoding="utf-8"), deep_profile)
            self.assertEqual(reviewer_profile_path.read_text(encoding="utf-8"), reviewer_profile)
            generated_config = tomllib.loads(config_text)
            self.assertEqual(generated_config["agents"]["reviewer"]["config_file"], "reviewer.config.toml")
            self.assertEqual(rules_path.read_text(encoding="utf-8"), expected_rules)

    def test_remote_install_excludes_private_local_codex_fragment(self) -> None:
        repo_root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as tmp:
            temp_root = Path(tmp)
            private_repo = temp_root / "private"
            home = temp_root / "home"
            private_repo.mkdir()
            (private_repo / "manifest").mkdir()
            (private_repo / "config" / "codex").mkdir(parents=True)
            home.mkdir()

            (private_repo / "manifest" / "private.tsv").write_text("", encoding="utf-8")
            (private_repo / "config" / "codex" / "config.private.toml").write_text(
                '\n[projects."/tmp/private-project"]\ntrust_level = "trusted"\n',
                encoding="utf-8",
            )
            (private_repo / "config" / "codex" / "config.private.local.toml").write_text(
                '\n[plugins."ryo-workflows@ryo-private"]\nenabled = true\n',
                encoding="utf-8",
            )

            env = dict(os.environ)
            env["HOME"] = str(home)
            result = subprocess.run(
                ["./install", "--yes", "--context", "remote", "--private", str(private_repo)],
                cwd=repo_root,
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )

            self.assertEqual(result.returncode, 0, msg=result.stderr)
            config_text = (home / ".codex" / "config.toml").read_text(encoding="utf-8")
            self.assertIn('[projects."/tmp/private-project"]', config_text)
            self.assertNotIn("ryo-workflows@ryo-private", config_text)

    def test_only_quick_updates_only_that_profile_and_retains_its_runtime_state(self) -> None:
        repo_root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "home"
            codex_home = home / ".codex"
            codex_home.mkdir(parents=True)
            profile = codex_home / "quick.config.toml"
            profile.write_text(
                'model = "old-model"\n[notice.model_migrations]\n"old-model" = "new-model"\n',
                encoding="utf-8",
            )
            profile.chmod(0o600)
            previous = profile.read_bytes()
            base = codex_home / "config.toml"
            untouched = b'model = "keep-this-model"\n'
            base.write_bytes(untouched)
            managed = read_toml(repo_root / "config/codex/quick.config.toml")

            for status in ("applied", "nochange"):
                with self.subTest(status=status):
                    result = subprocess.run(
                        ["./install", "--yes", "--context", "local", "--only", "quick.config.toml"],
                        cwd=repo_root, env=dict(os.environ, HOME=str(home)), capture_output=True, text=True,
                    )
                    self.assertEqual(result.returncode, 0, msg=result.stderr)
                    self.assertIn(f"{status}: base: config/codex/quick.config.toml", result.stdout)
                    self.assertEqual(base.read_bytes(), untouched)
                    self.assertEqual(profile.stat().st_mode & 0o777, 0o600)
                    self.assertEqual(read_toml(profile), managed | {
                        "notice": {"model_migrations": {"old-model": "new-model"}},
                    })
                    backups = list((home / ".dotfiles-backup").rglob("quick.config.toml"))
                    self.assertEqual([path.read_bytes() for path in backups], [previous])
                    self.assertEqual({p for p in home.rglob("*") if p.is_file()}, {base, profile, *backups})

    def test_codex_profile_preflight_stops_before_generic_writes(self) -> None:
        repo_root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "home"
            codex_home = home / ".codex"
            codex_home.mkdir(parents=True)
            (home / ".bashrc").write_text("keep this\n", encoding="utf-8")
            (codex_home / "quick.config.toml").write_text('unknown_setting = "synthetic-secret"\n', encoding="utf-8")
            env = dict(os.environ)
            env["HOME"] = str(home)
            result = subprocess.run(
                ["./install", "--yes", "--context", "local"],
                cwd=repo_root, env=env, capture_output=True, text=True, check=False,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Unclassified existing Codex setting: unknown_setting", result.stderr)
            self.assertNotIn("synthetic-secret", result.stderr)
            self.assertEqual((home / ".bashrc").read_text(encoding="utf-8"), "keep this\n")

    def test_dry_run_redacts_retained_profile_values_and_does_not_write(self) -> None:
        repo_root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "home"
            codex_home = home / ".codex"
            codex_home.mkdir(parents=True)
            profile = codex_home / "quick.config.toml"
            before = 'model = "old-model"\n[mcp_servers.synthetic]\ncommand = "fixture"\nenv = { TOKEN = "synthetic-secret" }\n'
            profile.write_text(before, encoding="utf-8")
            env = dict(os.environ)
            env["HOME"] = str(home)
            result = subprocess.run(
                ["./install", "--dry-run", "--context", "local", "--only", "quick.config.toml"],
                cwd=repo_root, env=env, capture_output=True, text=True, check=False,
            )
            self.assertEqual(result.returncode, 0, msg=result.stderr)
            self.assertNotIn("synthetic-secret", result.stdout + result.stderr)
            self.assertIn("existing settings retained: mcp_servers.*.command, mcp_servers.*.env.TOKEN", result.stdout)
            self.assertEqual(profile.read_text(encoding="utf-8"), before)
            self.assertFalse((home / ".dotfiles-backup").exists())

    def test_local_remote_profile_overlay_retention_and_reapply(self) -> None:
        repo_root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            private = root / "private"
            hosts = root / "hosts"
            for layer in (private, hosts):
                (layer / "manifest").mkdir(parents=True)
                (layer / "config" / "codex").mkdir(parents=True)
            (private / "manifest/private.tsv").write_text(
                "config/codex/quick-private.config.toml\t~/.codex/quick.config.toml\t0644\talways\n"
                "config/codex/deep-private.config.toml\t~/.codex/deep.config.toml\t0644\tlocal\n",
                encoding="utf-8",
            )
            (hosts / "manifest/synthetic-host.tsv").write_text(
                "config/codex/quick-host.config.toml\t~/.codex/quick.config.toml\t0644\talways\n",
                encoding="utf-8",
            )
            (private / "config/codex/config.private.toml").write_text(
                '[projects."/tmp/synthetic-private"]\ntrust_level = "trusted"\n', encoding="utf-8"
            )
            (private / "config/codex/config.private.local.toml").write_text(
                '[mcp_servers.local-fragment]\ncommand = "local fixture"\n', encoding="utf-8"
            )
            profile = 'model = "gpt-6-luna"\nmodel_reasoning_effort = "medium"\nplan_mode_reasoning_effort = "medium"\ndeveloper_instructions = "private selected"\n'
            (private / "config/codex/quick-private.config.toml").write_text(profile, encoding="utf-8")
            (hosts / "config/codex/quick-host.config.toml").write_text(profile.replace("private selected", "host selected"), encoding="utf-8")
            (private / "config/codex/deep-private.config.toml").write_text(
                (repo_root / "config/codex/deep.config.toml").read_text(encoding="utf-8")
                + '\n[projects."/tmp/synthetic-private-trust"]\ntrust_level = "trusted"\n', encoding="utf-8"
            )
            public = repo_root / "config/codex"

            def invoke(context, *args):
                command = ["./install", "--context", context, "--private", str(private)]
                if context == "remote":
                    command.extend(["--hosts", str(hosts), "--host-name", "synthetic-host"])
                result = subprocess.run(
                    [*command, *args], cwd=repo_root, env=dict(os.environ, HOME=str(root / context)),
                    capture_output=True, text=True,
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertNotIn("synthetic-secret", result.stdout + result.stderr)
                return result.stdout

            for context, quick_layer, quick_root, deep_layer, deep_source in (
                ("local", "private", private, "private", private / "config/codex/deep-private.config.toml"),
                ("remote", "host", hosts, "base", public / "deep.config.toml"),
            ):
                with self.subTest(context=context):
                    home = root / context
                    codex_home = home / ".codex"
                    codex_home.mkdir(parents=True)
                    secret = f"{context}-synthetic-secret"
                    (codex_home / "config.toml").write_text(
                        'model = "old-standard"\nmodel_reasoning_effort = "xhigh"\n'
                        'plan_mode_reasoning_effort = "max"\nservice_tier = "default"\n'
                        f'[mcp_servers.{context}-fixture]\ncommand = "fixture"\nenv = {{ TOKEN = "{secret}" }}\n'
                    )
                    (codex_home / "quick.config.toml").write_text(
                        'model = "old-model"\n[notice.model_migrations]\n"old-model" = "new-model"\n'
                    )
                    (codex_home / "deep.config.toml").write_text(
                        'model = "old-deep"\nmodel_reasoning_effort = "high"\nplan_mode_reasoning_effort = "xhigh"\n'
                        '[projects."/tmp/synthetic-target-trust"]\ntrust_level = "trusted"\n'
                        '[plugins."synthetic-deep"]\nenabled = true\n'
                    )
                    previous = {p.name: p.read_bytes() for p in codex_home.iterdir()}
                    quick_source = f"config/codex/quick-{quick_layer}.config.toml"
                    preview = invoke(context, "--dry-run", "--only", "quick.config.toml")
                    self.assertIn(f"would apply: {quick_layer}: {quick_source}", preview)
                    self.assertEqual({p.name: p.read_bytes() for p in codex_home.iterdir()}, previous)
                    self.assertFalse((home / ".dotfiles-backup").exists())

                    invoke(context, "--yes")
                    standard = read_toml(codex_home / "config.toml")
                    quick = read_toml(codex_home / "quick.config.toml")
                    deep = read_toml(codex_home / "deep.config.toml")
                    for profile, source in ((standard, public / "config.public.toml"), (deep, deep_source)):
                        managed = read_toml(source)
                        for key in ("model", "model_reasoning_effort", "plan_mode_reasoning_effort", "service_tier"):
                            self.assertEqual(profile[key], managed[key], f"{source.name}: {key}")
                    for name in ("reviewer.config.toml", "subagent.config.toml"):
                        self.assertEqual(read_toml(codex_home / name), read_toml(public / name))
                    self.assertEqual(standard["agents"], read_toml(public / "config.public.toml")["agents"])
                    self.assertEqual(standard["mcp_servers"][f"{context}-fixture"]["env"]["TOKEN"], secret)
                    self.assertEqual("local-fragment" in standard["mcp_servers"], context == "local")
                    self.assertEqual(quick, read_toml(quick_root / quick_source) | {
                        "notice": {"model_migrations": {"old-model": "new-model"}},
                    })
                    self.assertEqual("/tmp/synthetic-private-trust" in deep["projects"], context == "local")
                    self.assertIn("/tmp/synthetic-target-trust", deep["projects"])
                    self.assertTrue(deep["plugins"]["synthetic-deep"]["enabled"])
                    self.assertNotIn("synthetic-deep", standard.get("plugins", {}))
                    self.assertNotIn("mcp_servers", deep)

                    backup_root = home / ".dotfiles-backup"
                    backups = {p: p.read_bytes() for p in backup_root.rglob("*") if p.is_file()}
                    self.assertCountEqual([(p.name, data) for p, data in backups.items()], previous.items())
                    deployed = {p: p.read_bytes() for p in codex_home.glob("*.toml")}
                    rerun = invoke(context, "--yes")
                    self.assertIn("nochange: codex:", rerun)
                    self.assertIn(f"nochange: {quick_layer}: {quick_source}", rerun)
                    self.assertIn(f"nochange: {deep_layer}: config/codex/{deep_source.name}", rerun)
                    self.assertEqual({p: p.read_bytes() for p in codex_home.glob("*.toml")}, deployed)
                    self.assertEqual({p: p.read_bytes() for p in backup_root.rglob("*") if p.is_file()}, backups)

    def test_install_generates_codex_agents_from_common_and_local_fragments(self) -> None:
        repo_root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as tmp:
            temp_root = Path(tmp)
            private_repo = temp_root / "private"
            home = temp_root / "home"
            private_repo.mkdir()
            (private_repo / "manifest").mkdir()
            (private_repo / "config" / "codex").mkdir(parents=True)
            home.mkdir()

            (private_repo / "manifest" / "private.tsv").write_text("", encoding="utf-8")
            (private_repo / "config" / "codex" / "config.private.toml").write_text("", encoding="utf-8")
            (private_repo / "config" / "codex" / "AGENTS.common.md").write_text("# Common\n", encoding="utf-8")
            (private_repo / "config" / "codex" / "AGENTS.local.extra.md").write_text(
                "## Local\n",
                encoding="utf-8",
            )

            env = dict(os.environ)
            env["HOME"] = str(home)
            result = subprocess.run(
                ["./install", "--yes", "--context", "local", "--private", str(private_repo), "--only", "AGENTS.md"],
                cwd=repo_root,
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )

            self.assertEqual(result.returncode, 0, msg=result.stderr)
            self.assertEqual((home / ".codex" / "AGENTS.md").read_text(encoding="utf-8"), "# Common\n\n\n## Local\n")
            self.assertIn(
                "applied: codex-agents: config/codex/AGENTS.common.md + config/codex/AGENTS.local.extra.md -> ~/.codex/AGENTS.md",
                result.stdout,
            )

    def test_dry_run_reports_codex_config_generation_without_writing(self) -> None:
        repo_root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "home"
            home.mkdir()

            env = dict(os.environ)
            env["HOME"] = str(home)
            result = subprocess.run(
                ["./install", "--dry-run", "--context", "local"],
                cwd=repo_root,
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )

            self.assertEqual(result.returncode, 0, msg=result.stderr)
            self.assertIn("would apply: codex: config/codex/config.public.toml -> ~/.codex/config.toml", result.stdout)
            self.assertIn(
                "would apply: base: config/codex/quick.config.toml -> ~/.codex/quick.config.toml",
                result.stdout,
            )
            self.assertIn(
                "would apply: base: config/codex/deep.config.toml -> ~/.codex/deep.config.toml",
                result.stdout,
            )
            self.assertFalse((home / ".codex" / "config.toml").exists())
            self.assertFalse((home / ".codex" / "quick.config.toml").exists())
            self.assertFalse((home / ".codex" / "deep.config.toml").exists())

    def test_only_filter_limits_output(self) -> None:
        repo_root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(os.environ)
            env["HOME"] = tmp
            result = subprocess.run(
                ["./install", "--dry-run", "--context", "local", "--only", "vimrc"],
                cwd=repo_root,
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
        self.assertEqual(result.returncode, 0)
        self.assertEqual(
            result.stdout.strip().splitlines(),
            ["would apply: base: home/.vimrc -> ~/.vimrc", "Dry run summary: applied=0 skipped=0 nochange=0 overridden=0"],
        )

    @unittest.skipUnless(
        os.environ.get("DOTFILES_PRIVATE_ROOT") and os.environ.get("DOTFILES_HOSTS_ROOT"),
        "requires DOTFILES_PRIVATE_ROOT and DOTFILES_HOSTS_ROOT",
    )
    def test_dgx_ollama_overlay_selection_with_real_companion_roots(self) -> None:
        repo_root = Path(__file__).resolve().parents[1]
        private_root = Path(os.environ["DOTFILES_PRIVATE_ROOT"]).resolve()
        hosts_root = Path(os.environ["DOTFILES_HOSTS_ROOT"]).resolve()

        def run_dry(context: str, only: str) -> subprocess.CompletedProcess[str]:
            return subprocess.run(
                [
                    "./install",
                    "--dry-run",
                    "--context",
                    context,
                    "--private",
                    str(private_root),
                    "--hosts",
                    str(hosts_root),
                    "--host-name",
                    "dgx",
                    "--only",
                    only,
                ],
                cwd=repo_root,
                capture_output=True,
                text=True,
                check=False,
            )

        local_launcher = run_dry("local", "95-codex-dgx.fish")
        self.assertEqual(local_launcher.returncode, 0, msg=local_launcher.stderr)
        self.assertRegex(
            local_launcher.stdout,
            r"(?m)^(?:would apply|nochange): base: config/fish/conf\.d/95-codex-dgx\.fish -> ~/\.config/fish/conf\.d/95-codex-dgx\.fish$",
        )
        self.assertNotIn(": host:", local_launcher.stdout)

        remote_launcher = run_dry("remote", "95-codex-dgx.fish")
        self.assertEqual(remote_launcher.returncode, 0, msg=remote_launcher.stderr)
        self.assertRegex(
            remote_launcher.stdout,
            r"(?m)^(?:would apply|nochange): host: config/fish/conf\.d/95-codex-dgx\.fish -> ~/\.config/fish/conf\.d/95-codex-dgx\.fish$",
        )
        self.assertNotIn(": private:", remote_launcher.stdout)

        remote_hook = run_dry("remote", "codex-dgx-refresh")
        self.assertEqual(remote_hook.returncode, 0, msg=remote_hook.stderr)
        self.assertNotIn("codex-dgx-refresh", remote_hook.stdout)

        for legacy_path in (
            "gptoss.config.toml",
            "dgx.config.toml",
            "model-catalogs/gpt-oss.json",
        ):
            with self.subTest(legacy_path=legacy_path):
                legacy = run_dry("local", legacy_path)
                self.assertEqual(legacy.returncode, 0, msg=legacy.stderr)
                self.assertEqual(
                    legacy.stdout.strip(),
                    "Dry run summary: applied=0 skipped=0 nochange=0 overridden=0",
                )

    def test_dry_run_reports_overridden_entries(self) -> None:
        repo_root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as tmp:
            temp_root = Path(tmp)
            private_repo = temp_root / "private"
            home = temp_root / "home"
            private_repo.mkdir()
            (private_repo / "manifest").mkdir()
            (private_repo / "home").mkdir()
            home.mkdir()

            (private_repo / "manifest" / "private.tsv").write_text(
                "home/.vimrc_private\t~/.vimrc\t0644\talways\n",
                encoding="utf-8",
            )
            (private_repo / "home" / ".vimrc_private").write_text("private\n", encoding="utf-8")

            env = dict(os.environ)
            env["HOME"] = str(home)
            result = subprocess.run(
                [
                    "./install",
                    "--dry-run",
                    "--context",
                    "local",
                    "--private",
                    str(private_repo),
                    "--only",
                    "vimrc",
                ],
                cwd=repo_root,
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0)
            self.assertIn("would apply: private: home/.vimrc_private -> ~/.vimrc", result.stdout)
            self.assertIn("overridden: base: home/.vimrc -> ~/.vimrc", result.stdout)
            self.assertIn("Dry run summary: applied=0 skipped=0 nochange=0 overridden=1", result.stdout)

    def test_host_name_requires_hosts_option(self) -> None:
        repo_root = Path(__file__).resolve().parents[1]
        result = subprocess.run(
            ["./install", "--dry-run", "--host-name", "h200"],
            cwd=repo_root,
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("--host-name requires --hosts", result.stderr)

    def test_hosts_option_fails_when_host_manifest_is_missing(self) -> None:
        repo_root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as tmp:
            temp_root = Path(tmp)
            hosts_repo = temp_root / "hosts"
            home = temp_root / "home"
            hosts_repo.mkdir()
            (hosts_repo / "manifest").mkdir()
            home.mkdir()

            env = dict(os.environ)
            env["HOME"] = str(home)
            result = subprocess.run(
                [
                    "./install",
                    "--dry-run",
                    "--hosts",
                    str(hosts_repo),
                    "--host-name",
                    "h200",
                ],
                cwd=repo_root,
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Host manifest not found", result.stderr)


    def test_dry_run_supports_binary_manifest_entries(self) -> None:
        repo_root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as tmp:
            temp_root = Path(tmp)
            private_repo = temp_root / "private"
            home = temp_root / "home"
            private_repo.mkdir()
            (private_repo / "manifest").mkdir()
            (private_repo / "config").mkdir()
            home.mkdir()

            (private_repo / "manifest" / "private.tsv").write_text(
                "config/icon.png\t~/.config/example/icon.png\t0644\tlocal\n",
                encoding="utf-8",
            )
            (private_repo / "config" / "icon.png").write_bytes(b"\x89PNG\r\n\x1a\n\x00\xff")

            env = dict(os.environ)
            env["HOME"] = str(home)
            result = subprocess.run(
                ["./install", "--dry-run", "--context", "local", "--private", str(private_repo), "--only", "icon.png"],
                cwd=repo_root,
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )

            self.assertEqual(result.returncode, 0, msg=result.stderr)
            self.assertIn("would apply: private: config/icon.png -> ~/.config/example/icon.png", result.stdout)

if __name__ == "__main__":
    unittest.main()
