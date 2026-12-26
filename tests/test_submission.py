import unittest
from unittest.mock import patch

from app.service.judge import judge
from app.service.runner.python_runner import run_python
from app.utils.sandbox import _truncate


class SandboxUnitTests(unittest.TestCase):
    def test_judge_verdicts(self):
        self.assertEqual(
            judge({"status": "OK", "stdout": "42\n", "stderr": ""}, "42")["verdict"],
            "AC",
        )
        self.assertEqual(
            judge({"status": "OK", "stdout": "41\n", "stderr": ""}, "42")["verdict"],
            "WA",
        )
        self.assertEqual(
            judge({"status": "TLE", "stdout": "", "stderr": "Time Limit Exceeded"}, "42")[
                "verdict"
            ],
            "TLE",
        )

    def test_truncate_large_output(self):
        huge = "A" * 70000
        res = _truncate(huge, limit=65536)
        self.assertTrue(len(res) < 66000)
        self.assertIn("[output truncated]", res)

    @patch("app.service.runner.python_runner.run_exec_container")
    def test_python_runner_invokes_hardened_sandbox(self, mock_exec):
        mock_exec.return_value = {
            "stdout": "hello\n",
            "stderr": "",
            "exit_code": 0,
            "status": "OK",
        }
        res = run_python("print('hello')", "")
        self.assertEqual(res["status"], "OK")
        mock_exec.assert_called_once()
        kwargs = mock_exec.call_args.kwargs
        self.assertEqual(kwargs["image"], "juiz-python")
        self.assertEqual(kwargs["cmd"], ["python3", "/app/main.py"])


if __name__ == "__main__":
    unittest.main()
