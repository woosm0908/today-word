"""표준국어대사전 CSV(forkonlp/stdkor, MIT) -> 게임용 자모 사전 words.js

사용: python -I build_words.py <alldic.csv> <out words.js>
- 접사(앞뒤 '-'), 띄어 쓰는 구(^, 공백), 옛한글·자모 낱자 들어간 표제어는 뺀다.
- 뜻풀이가 전부 북한어/방언/옛말/잘못/어근/어미/조사 뿐인 표제어도 뺀다.
- 자모를 한 칸씩(쌍자음·복합모음·겹받침은 기본 자모로 풀어서) 세어 MIN~MAX칸만 남긴다.
- 기본 자모 24개를 a~x 한 글자로 바꾸고, 칸 수별로 정렬해 이어 붙인다(고정 폭 -> 이분 탐색).
"""
import re, sys, json, collections, csv
csv.field_size_limit(10**7)

MIN, MAX = 4, 8
CHO = ['ㄱ','ㄲ','ㄴ','ㄷ','ㄸ','ㄹ','ㅁ','ㅂ','ㅃ','ㅅ','ㅆ','ㅇ','ㅈ','ㅉ','ㅊ','ㅋ','ㅌ','ㅍ','ㅎ']
JUNG = ['ㅏ','ㅐ','ㅑ','ㅒ','ㅓ','ㅔ','ㅕ','ㅖ','ㅗ','ㅘ','ㅙ','ㅚ','ㅛ','ㅜ','ㅝ','ㅞ','ㅟ','ㅠ','ㅡ','ㅢ','ㅣ']
JONG = ['','ㄱ','ㄲ','ㄳ','ㄴ','ㄵ','ㄶ','ㄷ','ㄹ','ㄺ','ㄻ','ㄼ','ㄽ','ㄾ','ㄿ','ㅀ','ㅁ','ㅂ','ㅄ','ㅅ','ㅆ','ㅇ','ㅈ','ㅊ','ㅋ','ㅌ','ㅍ','ㅎ']
SPLIT = {
    'ㄲ':'ㄱㄱ','ㄸ':'ㄷㄷ','ㅃ':'ㅂㅂ','ㅆ':'ㅅㅅ','ㅉ':'ㅈㅈ',
    'ㄳ':'ㄱㅅ','ㄵ':'ㄴㅈ','ㄶ':'ㄴㅎ','ㄺ':'ㄹㄱ','ㄻ':'ㄹㅁ','ㄼ':'ㄹㅂ','ㄽ':'ㄹㅅ','ㄾ':'ㄹㅌ','ㄿ':'ㄹㅍ','ㅀ':'ㄹㅎ','ㅄ':'ㅂㅅ',
    'ㅐ':'ㅏㅣ','ㅒ':'ㅑㅣ','ㅔ':'ㅓㅣ','ㅖ':'ㅕㅣ','ㅘ':'ㅗㅏ','ㅙ':'ㅗㅏㅣ','ㅚ':'ㅗㅣ','ㅝ':'ㅜㅓ','ㅞ':'ㅜㅓㅣ','ㅟ':'ㅜㅣ','ㅢ':'ㅡㅣ',
}
BASIC = 'ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊㅋㅌㅍㅎㅏㅑㅓㅕㅗㅛㅜㅠㅡㅣ'
ENC = {j: chr(97 + i) for i, j in enumerate(BASIC)}

def jamo(word):
    out = []
    for ch in word:
        s = ord(ch) - 0xAC00
        c, v, t = s // 588, (s % 588) // 28, s % 28
        for j in (CHO[c], JUNG[v], JONG[t]):
            if j:
                out.append(SPLIT.get(j, j))
    return ''.join(out)

BAD = re.compile(r"(’|')의 (북한어|방언|옛말|잘못|어근|준말이 아님)|^『북한어』|『옛말』|^‘[^’]*’의 (북한어|방언|옛말|잘못|어근)")
GRAMMAR = re.compile(r"(어미|조사|접사)\.?\s*$|^\(?\s*(어미|조사)")

def main(src, out):
    good, seen = set(), set()
    # 뜻풀이가 여러 줄에 걸친 항목이 많아서(예: 깻-잎, 코뿔-소) 줄 단위가 아니라 CSV로 읽는다.
    with open(src, encoding='utf-8', newline='') as f:
        for row in csv.reader(f, delimiter=' ', quotechar='"'):
            if len(row) < 2 or row[0] == 'word':
                continue
            raw, d = row[0].strip(), ' '.join(row[1:]).strip()
            if raw.startswith('-') or raw.endswith('-') or '^' in raw or ' ' in raw:
                continue
            w = raw.replace('-', '')
            if not w or not all('가' <= c <= '힣' for c in w):
                continue
            seen.add(w)
            if BAD.search(d) or GRAMMAR.search(d):
                continue
            good.add(w)
    by_len = collections.defaultdict(set)
    for w in good:
        j = jamo(w)
        if MIN <= len(j) <= MAX:
            by_len[len(j)].add(''.join(ENC[x] for x in j))
    data = {str(n): ''.join(sorted(s)) for n, s in sorted(by_len.items())}
    with open(out, 'w', encoding='utf-8') as f:
        f.write('/* 표준국어대사전 표제어(forkonlp/stdkor, MIT) 가공. 자모 24자를 a~x로 바꿔 칸 수별로 정렬해 붙임 */\n')
        f.write('window.WORDS=' + json.dumps(data, separators=(',', ':')) + ';\n')
    print('headwords seen', len(seen), 'kept', len(good))
    for n, s in sorted(by_len.items()):
        print(n, '칸', len(s))
    for t in ['시민', '전세', '대응', '사과', '닭', '꽃', '마가담', '무색', '서약', '바다', '사랑', '컴퓨터', '하늘', '깻잎', '코뿔소']:
        print(t, jamo(t), t in good)

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
