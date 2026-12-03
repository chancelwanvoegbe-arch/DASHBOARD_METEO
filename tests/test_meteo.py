import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app import app


class MeteoRoutesTest(unittest.TestCase):
    def test_routes_and_plots_from_another_working_directory(self):
        original_dir = Path.cwd()
        with tempfile.TemporaryDirectory() as temp_dir:
            plots_dir = Path(temp_dir) / 'plots'
            try:
                os.chdir(temp_dir)
                with patch('models.graphiques.PLOTS_DIR', plots_dir):
                    with app.test_client() as client:
                        for route in ('/', '/data', '/clean', '/dashboard'):
                            with self.subTest(route=route):
                                response = client.get(route)
                                self.assertEqual(response.status_code, 200)

                        for name in ('temperature', 'pluie', 'histogramme', 'boxplot', 'heatmap'):
                            with self.subTest(plot=name):
                                self.assertIn(f'plots/{name}.png'.encode(), response.data)
                                self.assertEqual(
                                    (plots_dir / f'{name}.png').read_bytes()[:8],
                                    b'\x89PNG\r\n\x1a\n',
                                )
            finally:
                os.chdir(original_dir)


if __name__ == '__main__':
    unittest.main()
