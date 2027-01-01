"""Check the standalone C replay against the printed synthetic examples."""
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


@unittest.skipUnless(shutil.which("cc"), "requires a C11 compiler")
class BoardGuideTest(unittest.TestCase):
    def test_guide_pages_10_and_13(self):
        source = Path(__file__).resolve().parents[1] / "examples" / "board_guide.c"
        with tempfile.TemporaryDirectory() as directory:
            exe = Path(directory) / "board_guide.exe"
            subprocess.run(
                ["cc", "-std=c11", "-Wall", "-Wextra", "-pedantic", source, "-o", exe],
                check=True,
            )
            output = subprocess.check_output([exe], text=True)
        for result in (
            "Rails 960 J, mean 240 W, 2.4 J/output token",
            "Counter 912 J (-5.0% vs rails)",
            "Sampled power (given) 936 J (-2.5% vs rails)",
            "1260 J total, 18/20 qualified, 70.00 J/qualified answer",
            "1340 J total, 17/20 qualified, 78.82 J/qualified answer",
            "B minus A  -120 J service, +80 J total",
        ):
            self.assertIn(result, output)
