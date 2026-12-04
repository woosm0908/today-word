"""words.js에 흔한 단어가 다 들어 있는지 확인.
사용: python -I coverage.py <words.js> <단어목록 파일(한 줄에 하나, 뒤 숫자·헤더 무시)>
"""
import sys, json, re
sys.path.insert(0, __import__('os').path.dirname(__file__))
from build_words import jamo, ENC, MIN, MAX

src = open(sys.argv[1], encoding='utf-8').read()
data = json.loads(src[src.index('{'):src.rindex('}') + 1])
sets = {int(n): {s[i:i + n] for i in range(0, len(s), n)} for n, s in ((int(k), v) for k, v in data.items())}

words = []
for line in open(sys.argv[2], encoding='utf-8-sig'):
    w = re.sub(r'\d+$', '', line.strip().split(',')[0].strip('"'))
    if w and all('가' <= c <= '힣' for c in w):
        words.append(w)
words = sorted(set(words))
checked, missing = 0, []
for w in words:
    j = jamo(w)
    if not (MIN <= len(j) <= MAX):
        continue
    checked += 1
    if ''.join(ENC[x] for x in j) not in sets[len(j)]:
        missing.append(w)
print('checked', checked, 'missing', len(missing))
print(' '.join(missing))
