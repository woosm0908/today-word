import csv, sys, re, collections, random
path = sys.argv[1]
rows = []
with open(path, encoding='utf-8') as f:
    for line in f:
        line = line.rstrip('\n')
        if line.startswith('"word"'):
            continue
        m = re.match(r'^"(.*?)" "(.*)"$', line)
        if not m:
            continue
        rows.append((m.group(1), m.group(2)))
print('rows', len(rows))
words = collections.Counter(w for w, d in rows)
print('unique words', len(words))
chars = collections.Counter()
for w in words:
    for c in w:
        if not ('가' <= c <= '힣'):
            chars[c] += 1
print('non-hangul chars', chars.most_common(40))
random.seed(1)
for w, d in random.sample(rows, 40):
    print(repr(w), '|', d[:70])
kw = collections.Counter()
for w, d in rows:
    for k in ['옛말', '방언', '북한어', '<옛>', '『북한어』', '「북」', '(방언)', '의 잘못', '준말', '어미', '접사', '조사']:
        if k in d:
            kw[k] += 1
print(kw)
