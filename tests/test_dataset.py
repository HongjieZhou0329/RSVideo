import unittest


class DatasetReleaseTests(unittest.TestCase):
    def test_safe_relative_path_normalizes_separators(self):
        from dataset.schema import safe_relative_path

        path = safe_relative_path(r"media\clips\clip-001.mp4")

        self.assertEqual(path.as_posix(), "media/clips/clip-001.mp4")

    def test_safe_relative_path_rejects_absolute_paths(self):
        from dataset.schema import ReleaseError, safe_relative_path

        with self.assertRaises(ReleaseError):
            safe_relative_path(r"C:\private\clip.mp4")

    def test_dataset_package_exports_release_types(self):
        from dataset import BuildConfig, ReleaseError

        self.assertEqual(BuildConfig().version, "rsvideo10k_10773_v1")
        self.assertTrue(issubclass(ReleaseError, RuntimeError))


if __name__ == "__main__":
    unittest.main()
