"""Preenche um capítulo-fonte grego da TSA com o texto do SBLGNT e a TB.

Uso: python -I preencher_grc.py <87-Re-morphgnt.txt do MorphGNT> <fonte.adoc> <saída.adoc> <cap>=<TB do Wikisource> ...

Na fonte, {{GRC:c.v}} e {{TB:c.v}} marcam o texto grego e a TB de Ap c:v. O grego é o do SBLGNT, na transcrição
do MorphGNT (github.com/morphgnt/sblgnt), com a pontuação da edição; os sinais do aparato (⸀ ⸂ ⸃) saem.
Depois da geração, edita-se a saída diretamente.
"""
import re, sys

morph, src, dst = sys.argv[1:4]
tbs = dict(a.split('=', 1) for a in sys.argv[4:])

rows = [l.split() for l in open(morph, encoding='utf-8') if l.strip()]
def grc(c, v):
    ws = [r[3] for r in rows if int(r[0][2:4]) == c and int(r[0][4:6]) == v]
    assert ws, (c, v)
    return re.sub('[⸀⸁⸂⸃⸄⸅]', '', ' '.join(ws))

def tb(c, v):
    ls = [l[2:].strip() for l in open(tbs[str(c)], encoding='utf-8').read().split('\n') if l.startswith('# ')]
    return re.sub(r'<br\s*/?>', '', ls[v - 1]).strip()

s = open(src, encoding='utf-8').read()
s = re.sub(r'\{\{GRC:(\d+)\.(\d+)\}\}', lambda m: grc(int(m.group(1)), int(m.group(2))), s)
s = re.sub(r'\{\{TB:(\d+)\.(\d+)\}\}', lambda m: tb(int(m.group(1)), int(m.group(2))), s)
assert '{{' not in s
open(dst, 'w', encoding='utf-8').write(s)
