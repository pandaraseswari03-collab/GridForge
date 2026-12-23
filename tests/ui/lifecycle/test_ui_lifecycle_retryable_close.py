"""Regression coverage for retryable presentation lifecycle teardown."""

from __future__ import annotations

import unittest

from ui.lifecycle.ui_lifecycle import UILifecycle, UILifecyclePhase


class UILifecycleRetryableCloseTests(unittest.TestCase):
    def test_failed_document_close_is_retried_without_repeating_completed_stages(self):
        calls = {"document": 0, "workspace": 0, "cleanup": 0}

        def close_document():
            calls["document"] += 1
            if calls["document"] == 1:
                raise RuntimeError("document close failed")

        def teardown_workspace():
            calls["workspace"] += 1

        def cleanup():
            calls["cleanup"] += 1

        lifecycle = UILifecycle(
            document_close=close_document,
            workspace_teardown=teardown_workspace,
            cleanup=cleanup,
        )
        lifecycle.start()
        lifecycle.activate_document()

        with self.assertRaisesRegex(RuntimeError, "document close failed"):
            lifecycle.close()

        self.assertEqual(lifecycle.phase, UILifecyclePhase.CLOSING)
        self.assertFalse(lifecycle.closed)
        self.assertEqual(calls, {"document": 1, "workspace": 1, "cleanup": 1})

        self.assertEqual(lifecycle.close(), UILifecyclePhase.CLOSED)
        self.assertEqual(calls, {"document": 2, "workspace": 1, "cleanup": 1})

    def test_failed_workspace_teardown_is_retried_but_cleanup_is_not_repeated(self):
        calls = {"workspace": 0, "cleanup": 0}

        def teardown_workspace():
            calls["workspace"] += 1
            if calls["workspace"] == 1:
                raise RuntimeError("workspace teardown failed")

        def cleanup():
            calls["cleanup"] += 1

        lifecycle = UILifecycle(
            workspace_teardown=teardown_workspace,
            cleanup=cleanup,
        )
        lifecycle.start()

        with self.assertRaisesRegex(RuntimeError, "workspace teardown failed"):
            lifecycle.close()

        self.assertEqual(lifecycle.phase, UILifecyclePhase.CLOSING)
        self.assertFalse(lifecycle.closed)
        self.assertEqual(calls, {"workspace": 1, "cleanup": 1})

        self.assertEqual(lifecycle.close(), UILifecyclePhase.CLOSED)
        self.assertEqual(calls, {"workspace": 2, "cleanup": 1})

    def test_close_continues_to_cleanup_when_workspace_teardown_fails(self):
        calls = []

        def teardown_workspace():
            calls.append("workspace")
            raise RuntimeError("workspace teardown failed")

        def cleanup():
            calls.append("cleanup")

        lifecycle = UILifecycle(
            workspace_teardown=teardown_workspace,
            cleanup=cleanup,
        )
        lifecycle.start()

        with self.assertRaisesRegex(RuntimeError, "workspace teardown failed"):
            lifecycle.close()

        self.assertEqual(calls, ["workspace", "cleanup"])
        self.assertFalse(lifecycle.closed)

    def test_close_without_start_is_idempotent(self):
        lifecycle = UILifecycle()
        self.assertEqual(lifecycle.close(), UILifecyclePhase.CLOSED)
        self.assertEqual(lifecycle.close(), UILifecyclePhase.CLOSED)


if __name__ == "__main__":
    unittest.main()
