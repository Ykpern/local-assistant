"""Evaluate a local knowledge assistant across multiple questions, use confidence thresholds for uncertain answers, and track which questions need review."""
from lexical_assistant import answer

def base_run(data):
    rows = []
    for q in data['questions']:
        response = answer(q, data['knowledge'])
        accepted = response['score'] >= data.get('threshold', 0.2)
        rows.append({'question': q, 'response': response['answer'] if accepted else 'Review required', 'score': response['score'], 'accepted': accepted})
    return {'answers': rows, 'coverage': sum((r['accepted'] for r in rows)) / max(1, len(rows)), 'review_queue': [r['question'] for r in rows if not r['accepted']]}


from retrieval_explanations import analyze as engineering_analysis

def run(data):
    """Execute core and independent engineering analyses on a shared scenario."""
    report = base_run(data)
    return {**report, "engineering_analysis": engineering_analysis(data)}
