"""Preenche um capítulo-fonte da TSA com o texto original e a TB.

Uso: python -I preencher.py <Dan.xml do OSHB> <TB do Wikisource, wikitexto> <capítulo> <fonte.adoc> <saída.adoc>

Na fonte, {{HEB:n}} e {{TB:n}} marcam o texto original e a TB do versículo n; {{HEB:c.v}} dá capítulo e versículo do
original quando a numeração dele difere da portuguesa. O texto original segue os
manuscritos: o que está escrito (ketiv) fica no texto, sem vogais; o que se lê (qere) fica de fora; o maqaf
não leva espaço; as marcas de parágrafo (pe, samekh) saem. Depois da geração, edita-se a saída diretamente.
"""
import re, sys

oshb, tbsrc, cap, src, dst = sys.argv[1:6]
cap = int(cap)
x = open(oshb, encoding='utf-8').read()

def heb(v, c=None):
    body = re.search(r'<verse osisID="Dan\.%d\.%d">(.*?)</verse>' % (c or cap, v), x, re.S).group(1)
    body = re.sub(r'<note.*?</note>', '', body, flags=re.S)
    t = ''
    for m in re.finditer(r'<(w|seg)([^>]*)>(.*?)</\1>', body, re.S):
        tag, attr, txt = m.groups()
        txt = txt.replace('/', '')
        if tag == 'seg':
            if 'maqqef' in attr: t += '־'
            elif 'sof-pasuq' in attr: t += '׃'
            elif 'paseq' in attr: t += ' ׀'
        else:
            t += ('' if not t or t.endswith('־') else ' ') + txt
    return t.strip()

tbv = [l[2:].strip() for l in open(tbsrc, encoding='utf-8').read().split('\n') if l.startswith('# ')]
tbv = [re.sub(r'<br\s*/?>', '', l).strip() for l in tbv]

s = open(src, encoding='utf-8').read()
s = re.sub(r'\{\{HEB:(\d+)\}\}', lambda m: heb(int(m.group(1))), s)
# {{HEB:c.v}}: capítulo e versículo do texto original, quando a numeração dele difere da portuguesa (Dn 4: 3:31–33 e 4:1–34)
s = re.sub(r'\{\{HEB:(\d+)\.(\d+)\}\}', lambda m: heb(int(m.group(2)), int(m.group(1))), s)
s = re.sub(r'\{\{TB:(\d+)\}\}', lambda m: tbv[int(m.group(1)) - 1], s)
assert '{{' not in s
open(dst, 'w', encoding='utf-8').write(s)
