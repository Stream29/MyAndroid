"""Offline unit and security-boundary tests for MyAndroid/bin/fcitx5-llm-android."""

from __future__ import annotations

import importlib.machinery
import importlib.util
from pathlib import Path
import sys
import unittest


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT_PATH = REPO_ROOT / "bin" / "fcitx5-llm-android"


def _load_android_llm_module():
    loader = importlib.machinery.SourceFileLoader("fcitx5_llm_android_mod", str(SCRIPT_PATH))
    spec = importlib.util.spec_from_loader("fcitx5_llm_android_mod", loader)
    assert spec is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules["fcitx5_llm_android_mod"] = mod
    loader.exec_module(mod)
    return mod


AND = _load_android_llm_module()


class Fcitx5LlmAndroidTests(unittest.TestCase):
    def test_pull_logs_rejects_push_repository_paths(self) -> None:
        bad = Path.home() / "ACodeSpace/push/DeviceManagement/secret_leak"
        with self.assertRaises(AND.AndroidLlmError):
            AND.validate_private_output_dir(bad)

        good = REPO_ROOT.parent / "MyUbuntu/fcitx5-llm-completion/.local/history/mobile"
        self.assertEqual(AND.validate_private_output_dir(good), good.resolve())

    def test_online_state_reset_detection(self) -> None:
        self.assertEqual(
            AND.should_reset_online_state({"vocab_size": 4096, "n_embd": 512}, {"vocab_size": 266, "n_embd": 512}),
            (True, True),
        )
        self.assertEqual(
            AND.should_reset_online_state({"vocab_size": 266, "n_embd": 384}, {"vocab_size": 266, "n_embd": 512}),
            (True, False),
        )
        self.assertEqual(
            AND.should_reset_online_state({"vocab_size": 266, "n_embd": 512}, {"vocab_size": 266, "n_embd": 512}),
            (False, False),
        )

    def test_script_has_no_hardcoded_device_serials(self) -> None:
        src = SCRIPT_PATH.read_text(encoding="utf-8")
        self.assertNotIn("6TMBIJDIM799NFQC", src)


if __name__ == "__main__":
    unittest.main()
