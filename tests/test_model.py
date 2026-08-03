import unittest


class ModelReleaseTests(unittest.TestCase):
    def test_canonical_evidence_tag_is_parsed(self):
        from model.evidence import parse_evidence_tag

        parsed = parse_evidence_tag(
            "Evidence: T01/T03-R02/R04; Answer: C",
            num_frames=5,
            num_regions=6,
        )

        self.assertTrue(parsed.valid)
        self.assertEqual(parsed.answer, "C")
        self.assertEqual(parsed.times, frozenset({1, 3}))
        self.assertEqual(parsed.regions, frozenset({2, 4}))

    def test_malformed_evidence_tag_is_rejected(self):
        from model.evidence import parse_evidence_tag

        parsed = parse_evidence_tag(
            "Answer: C",
            num_frames=5,
            num_regions=6,
        )

        self.assertFalse(parsed.valid)
        self.assertIsNone(parsed.answer)

    def test_model_package_exports_public_helpers(self):
        from model import RSVideoConfig, compute_total_reward, parse_evidence_tag

        self.assertEqual(RSVideoConfig.__name__, "RSVideoConfig")
        self.assertTrue(callable(compute_total_reward))
        self.assertTrue(callable(parse_evidence_tag))


if __name__ == "__main__":
    unittest.main()
