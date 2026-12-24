"""A reaped child may still have an open process handle on Windows."""
import os
import subprocess
import sys
import unittest
import tasker


class ProcessTests(unittest.TestCase):
    def test_exit_with_parent_handle_open(self):
        self.assertTrue(tasker.alive(os.getpid()))
        with subprocess.Popen([sys.executable, '-B', '-c', 'pass']) as child:
            self.assertEqual(child.wait(timeout=20), 0)
            self.assertFalse(tasker.alive(child.pid))
