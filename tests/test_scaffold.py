import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from eosmotility import __version__
from eosmotility.cli import main
from eosmotility.config import ProjectConfig, write_example


class ScaffoldTests(unittest.TestCase):
    def test_init_is_reusable_and_non_destructive(self):
        with tempfile.TemporaryDirectory() as location:
            config = Path(location) / "movie.yaml"
            write_example(config)
            with self.assertRaisesRegex(ValueError, "Confirm channel"):
                ProjectConfig.from_file(config)
            config.write_text(config.read_text(encoding="utf-8").replace("confirmed: false", "confirmed: true"), encoding="utf-8")
            loaded = ProjectConfig.from_file(config)
            self.assertEqual(loaded.cell_channel, 0)
            self.assertEqual(loaded.tissue_channel, 1)
            self.assertEqual(loaded.input, config.parent / "movie.ome.tif")
            with self.assertRaises(FileExistsError):
                write_example(config)

    def test_duplicate_or_unconfirmed_channels_are_rejected(self):
        for cell, tissue, confirmed in [(0, 0, True), (0, 1, False), (True, 1, True)]:
            with self.subTest(cell=cell, tissue=tissue, confirmed=confirmed):
                with self.assertRaises(ValueError):
                    ProjectConfig.from_mapping({"input":"x.oir","output":"new",
                        "movie_id":"movie-01","channels":{"cell":cell,"tissue":tissue,"confirmed":confirmed}},
                        Path.cwd())

    def test_doctor_labels_pending_external_checks(self):
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(main(["doctor"]), 0)
        self.assertIn("Java/Fiji functional smoke tests: planned", out.getvalue())
        self.assertTrue(__version__.endswith(".dev0"))
