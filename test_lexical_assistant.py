from lexical_assistant import answer
k = {'python test': 'Run tests', 'database': 'Use SQLite'}
assert answer('test python', k)['answer'] == 'Run tests'
assert answer('unknown', k)['score'] == 0
print('Assistant tests passed')
