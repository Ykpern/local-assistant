import re

def words(text):
    return set(re.findall('\\w+', text.lower()))

def answer(query, knowledge):
    q = words(query)
    ranked = [(len(q & words(k)) / (len(q | words(k)) or 1), k, v) for k, v in knowledge.items()]
    if not ranked:
        return {'answer': 'No matching answer', 'score': 0}
    score, _, text = max(ranked)
    return {'answer': text if score > 0 else 'No matching answer', 'score': round(score, 3)}
if __name__ == '__main__':
    import sys
    print(answer(' '.join(sys.argv[1:]) or 'how to run test', {'run test': 'Use python test_lexical_assistant.py', 'install python': 'Install Python 3.10+'}))
