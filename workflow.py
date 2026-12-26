"""Evaluate a local knowledge assistant across multiple questions, use confidence thresholds for uncertain answers, and track which questions need review."""
from app import answer

def run(data):
    rows = []
    for q in data['questions']:
        response = answer(q, data['knowledge'])
        accepted = response['score'] >= data.get('threshold', 0.2)
        rows.append({'question': q, 'response': response['answer'] if accepted else 'Review required', 'score': response['score'], 'accepted': accepted})
    return {'answers': rows, 'coverage': sum((r['accepted'] for r in rows)) / max(1, len(rows)), 'review_queue': [r['question'] for r in rows if not r['accepted']]}
