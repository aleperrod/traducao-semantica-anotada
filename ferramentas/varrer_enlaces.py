"""Varredura dos enlaces: acha o que enlaces/enlaces.json ainda não cobre.

Uso (a partir de tsa/): python -I ferramentas/varrer_enlaces.py > relatorio.txt

1. Glossários: lê as tabelas de termos de todos os capítulos e a tabela do vocabulário fixo do Apocalipse,
   e lista cada palavra portuguesa (em negrito) que aparece em linhas de termos-fonte diferentes.
2. Versos: para cada palavra do JSON, procura-a nas linhas da tradução e lista os versos em que ela aparece
   sem que nenhum dos termos já ligados a ela ocorra no original (outro termo pode estar por trás dela).
O relatório é material de trabalho; o que entra no JSON se decide caso a caso.
"""
import glob, json, os, re, sys, unicodedata

sys.stdout.reconfigure(encoding='utf-8')
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, 'ferramentas'))
import enlaces as EN  # noqa: E402

LINGUA = {'dn02': 'arc', 'dn03': 'arc', 'dn07': 'arc', 'dn08': 'heb', 'dn09': 'heb', 'dn10-12': 'heb'}


def norm_src(s):
    s = unicodedata.normalize('NFD', s)
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'\s+', ' ', s).strip()


def linhas_glossario(arq):
    s = open(arq, encoding='utf-8').read()
    out = []
    for tab in re.findall(r'\[\.trad-glossario[^\]]*\]\n\|===\n(.*?)\n\|===', s, re.S):
        for l in tab.split('\n')[1:]:
            if not l.startswith('|'):
                continue
            cel = [c.strip() for c in l.split('|')[1:]]
            if len(cel) < 3:
                continue
            fontes = [norm_src(x) for x in re.split(r'[,;]', cel[0]) if x.strip()]
            pt_col = cel[2] if len(cel) >= 4 and '**' in cel[2] else next((c for c in cel[1:] if '**' in c), '')
            pts = [re.sub(r'°', '', w).strip().lower() for w in re.findall(r'\*\*(.+?)\*\*', pt_col)]
            if fontes and pts:
                out.append((os.path.basename(arq), fontes, pts, l[:140]))
    return out


def parte1():
    idx = {}
    for arq in sorted(glob.glob(os.path.join(RAIZ, 'dn*.adoc')) + glob.glob(os.path.join(RAIZ, 'ap*.adoc'))):
        for f, fontes, pts, l in linhas_glossario(arq):
            for w in pts:
                idx.setdefault(w, {}).setdefault(' / '.join(fontes), set()).add(f)
    conhecidas = {v[0].lower() for v in EN.P.values()}
    print('=== 1. Palavras portuguesas dadas a mais de uma linha de termos nos glossários ===')
    print('(* = palavra ainda fora do JSON)\n')
    for w in sorted(idx):
        if len(idx[w]) > 1:
            mark = ' ' if w in conhecidas else '*'
            print(f'{mark} {w}')
            for src, fs in sorted(idx[w].items()):
                print(f'      {src}   [{", ".join(sorted(fs))}]')


def parte2():
    occ = {'dn': EN.lemas_daniel(), 'ap': EN.lemas_apocalipse()}
    print('\n=== 2. Palavras do JSON em versos sem nenhum dos seus termos conhecidos ===\n')
    achados = {}
    for arq in sorted(glob.glob(os.path.join(RAIZ, 'dn*.adoc')) + glob.glob(os.path.join(RAIZ, 'ap*.adoc'))):
        ref, livro, apos = None, None, False
        for l in open(arq, encoding='utf-8'):
            m = re.match(r'\[\[trad-(dn|ap)(\d+)-v(\d+)\]\]', l)
            if m:
                livro, ref, apos = m.group(1), (int(m.group(2)), int(m.group(3))), False
                continue
            if l.startswith('|[.trad-nossa]'):
                apos = True
                continue
            if not (apos and l.startswith('**') and ref):
                continue
            apos = False
            txt = EN.desmarcar(l)
            corpus = ('heb', 'arc') if livro == 'dn' else ('grc',)
            lem = occ[livro].get(ref, set())
            for p, (pal, campo, formas) in EN.P.items():
                termos = [e['t'] for e in EN.E if e['p'] == p and lang_ok(e['t'], corpus)]
                mm = re.search(r'(?<!\w)(' + formas + r')(?!\w)', txt, re.I)
                if mm and not any(set(EN.T[t][6]) & lem for t in termos):
                    achados.setdefault(pal, []).append(f'{livro} {ref[0]}:{ref[1]} “{mm.group(1)}”')
    for pal in sorted(achados):
        print(f'{pal}: {len(achados[pal])}')
        for x in achados[pal]:
            print('      ' + x)


def lang_ok(t, corpus):
    return EN.T[t][0] in corpus


if __name__ == '__main__':
    parte1()
    parte2()
