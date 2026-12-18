"""Exercise real routes, document extraction and PDF export; never call Gemini."""
import io
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

os.environ['GEMINI_API_KEY'] = 'test-placeholder-not-a-real-key'
from app import app


class AppTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()
        network = patch('requests.post', side_effect=AssertionError('External API calls are forbidden in CI'))
        network.start()
        self.addCleanup(network.stop)

    def test_home(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'<html', response.data.lower())

    def test_missing_file(self):
        self.assertEqual(self.client.post('/analyze').get_json(), {'error': 'No file uploaded'})

    def test_unsupported_file(self):
        response = self.client.post('/analyze', data={'file': (io.BytesIO(b'data'), 'test.exe')})
        self.assertIn('Unsupported file type', response.get_json()['error'])

    def test_analyze_exports_lists_and_serves_pdf(self):
        result = {
            'overview': ['A project overview.'],
            'requirements': {key: ['The system shall work.'] for key in
                             ('business', 'functional', 'non_functional', 'technical')},
            'analysis': {key: ['Feasible implementation.'] for key in ('functional', 'technical', 'impact')},
            'uml': 'classDiagram\nclass Project',
        }
        # Isolate generated files from the user's saved reports.
        original_join = os.path.join
        with tempfile.TemporaryDirectory() as folder, patch('app.advisor') as advisor, \
                patch('app.os.path.join') as join, patch.object(app, 'root_path', folder):
            pdf_dir = Path(folder, 'static', 'pdfs')
            def isolated_join(*parts):
                if parts[:2] == ('static', 'pdfs'):
                    return original_join(str(pdf_dir), *parts[2:])
                return original_join(*parts)
            join.side_effect = isolated_join
            advisor.analyze_project.return_value = result
            response = self.client.post('/analyze', data={
                'file': (io.BytesIO(b'The project shall manage tasks and provide reports for users. ' * 4), 'sample.txt')
            })
            self.assertEqual(response.status_code, 200)
            self.assertNotIn('error', response.get_json())
            advisor.analyze_project.assert_called_once()
            self.assertTrue(Path(pdf_dir, 'sample.pdf').read_bytes().startswith(b'%PDF'))
            self.assertEqual(self.client.get('/list_pdfs').get_json()[0]['filename'], 'sample.pdf')
            response = self.client.get('/pdfs/sample.pdf')
            self.assertEqual(response.status_code, 200)
            self.assertTrue(response.data.startswith(b'%PDF'))
            response.close()



if __name__ == '__main__':
    unittest.main()
