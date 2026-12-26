import unittest

from dotfiles_installer.context import detect_context


class DetectContextTests(unittest.TestCase):
    def test_explicit_context_overrides_ssh_detection(self) -> None:
        for environ, inferred in (
            ({}, "local"),
            ({"SSH_CONNECTION": "1 2 3 4"}, "remote"),
            ({"SSH_TTY": "/dev/pts/0"}, "remote"),
        ):
            with self.subTest(environ=environ):
                self.assertEqual(detect_context(None, environ), inferred)
                self.assertEqual(detect_context("local", environ), "local")
                self.assertEqual(detect_context("remote", environ), "remote")


if __name__ == "__main__":
    unittest.main()
