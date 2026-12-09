"""Yerel akıştan anahtar içermeyen, Header Auth zorunlu bulut akışı üretir."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def cloud_workflow():
    source = json.loads((ROOT / 'n8n/Hastane_ChatBot_Gemini_CRUD.json').read_text())
    removed = {node['name'] for node in source['nodes'] if node['type'].endswith('.chatTrigger')}
    source['nodes'] = [node for node in source['nodes'] if node['name'] not in removed]
    source['connections'] = {name: value for name, value in source['connections'].items() if name not in removed}
    source['name'] = 'Hastane ChatBot — Ortak Sunucu'
    source['active'] = False
    for field in ('id', 'versionId', 'activeVersionId', 'meta', 'pinData', 'createdAt', 'updatedAt'):
        source.pop(field, None)
    for node in source['nodes']:
        node.pop('credentials', None)
        if node['type'] == 'n8n-nodes-base.webhook':
            node['parameters']['authentication'] = 'headerAuth'
        if node['name'] == 'randevu_islemleri':
            node['parameters']['url'] = 'http://api.railway.internal:8000/v1/commands'
    return source


if __name__ == '__main__':
    target = ROOT / 'n8n/Hastane_ChatBot_Bulut.json'
    target.write_text(json.dumps(cloud_workflow(), ensure_ascii=False, indent=2) + '\n')
    print(target.name)
