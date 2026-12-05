import unittest

from exporter import check, render


class ExporterTest(unittest.TestCase):
    def test_render(self):
        text = render(True, 0.5)
        self.assertIn("gitea_health_up 1\n", text)
        self.assertIn("gitea_health_duration_seconds 0.5000\n", text)

    def test_unreachable_is_down(self):
        up, _ = check("http://127.0.0.1:1", timeout=1)
        self.assertFalse(up)


if __name__ == "__main__":
    unittest.main()
