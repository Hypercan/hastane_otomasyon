import json
import unittest
from pathlib import Path
from scripts.build_cloud_workflow import cloud_workflow


class CloudWorkflowTests(unittest.TestCase):
    def test_cloud_export_has_no_unprotected_trigger_or_local_address(self):
        workflow = cloud_workflow()
        saved = json.loads((Path(__file__).resolve().parents[1] / 'n8n/Hastane_ChatBot_Bulut.json').read_text())
        self.assertEqual(workflow, saved)
        self.assertFalse(workflow['active'])
        self.assertNotIn('id', workflow)
        webhooks = [n for n in workflow['nodes'] if n['type'] == 'n8n-nodes-base.webhook']
        self.assertEqual(len(webhooks), 1)
        self.assertEqual(webhooks[0]['parameters']['authentication'], 'headerAuth')
        self.assertFalse(any(n['type'].endswith('.chatTrigger') for n in workflow['nodes']))
        self.assertFalse(any(n.get('credentials') for n in workflow['nodes']))
        self.assertNotIn('host.docker.internal', json.dumps(workflow))
        self.assertNotIn('localhost', json.dumps(workflow))
