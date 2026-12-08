import importlib.util
import tempfile
import unittest
from pathlib import Path


MODULE_PATH = Path(__file__).parents[1] / "scripts" / "prepare_sources.py"


class PrepareSourcesTests(unittest.TestCase):
    def load_module(self):
        spec = importlib.util.spec_from_file_location("prepare_sources", MODULE_PATH)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def test_discovers_exact_sequence_in_numeric_order(self):
        module = self.load_module()
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory)
            for number in range(322, 290, -1):
                (source / f"IMG_{number:04d}.HEIC").touch()

            files = module.discover_source_files(source)

            self.assertEqual(files[0].name, "IMG_0291.HEIC")
            self.assertEqual(files[-1].name, "IMG_0322.HEIC")
            self.assertEqual(len(files), 32)

    def test_rejects_a_missing_source_image(self):
        module = self.load_module()
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory)
            for number in range(291, 322):
                (source / f"IMG_{number:04d}.HEIC").touch()

            with self.assertRaisesRegex(ValueError, "Expected IMG_0291 through IMG_0322"):
                module.discover_source_files(source)

    def test_cli_requires_source_and_accepts_output_directory(self):
        module = self.load_module()

        args = module.parse_args(["photos", "previews"])

        self.assertEqual(args.source_dir, Path("photos"))
        self.assertEqual(args.output_dir, Path("previews"))

    def test_cli_defaults_output_to_source_preview(self):
        module = self.load_module()

        args = module.parse_args(["photos"])

        self.assertEqual(args.source_dir, Path("photos"))
        self.assertEqual(args.output_dir, Path("source-preview"))


if __name__ == "__main__":
    unittest.main()
