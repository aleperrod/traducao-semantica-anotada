"""Enlaces da TSA: marca nos versos as palavras portuguesas com enlaces e gera o modal e o grafo completo.

Uso (a partir de tsa/):
  python -I ferramentas/enlaces.py gerar
      Gera docinfo-footer.html (o modal, para a TSA) e enlaces.html (o grafo completo).
  python -I ferramentas/enlaces.py marcar <arquivo.adoc>...
      Marca a 1.ª ocorrência de cada palavra com enlaces, em cada versículo, na linha da tradução.
      Reconhece a linha da TSA (**...** depois de [.trad-nossa]) e a dos volumes ([.vx-trad-rotulo]...).
      Antes de marcar, tira as marcas antigas: rodar de novo atualiza os números.
  python -I ferramentas/enlaces.py volume <pasta do volume> <nome do mestre, sem .adoc>
      Gera <pasta>/<nome>-docinfo-footer.html (docinfo privado; o mestre usa :docinfo: shared,private):
      o modal dos enlaces e o script que leva as remissões <<trad-…>> à TSA, que não está mais no volume.
      Os endereços usam o atributo {url-tsa} do mestre (o Asciidoctor o substitui no docinfo).
  python -I ferramentas/enlaces.py tabela
      Mostra as palavras marcadas, com a classe e os números (Daniel, Apocalipse).

Fonte única: enlaces/enlaces.json. Uma palavra é marcada quando é disputada (tem um termo afastado dela, ou
o recebeu por ter sido afastado de outra), quando reúne termos sem vínculo entre si, ou quando um termo a recebe
só em alguns lugares. Ligações simples e diretas (um termo de Daniel herdado por um do Apocalipse) não se marcam.
A marca só entra num versículo em que o termo correspondente ocorre no original (lema do OSHB ou do MorphGNT).
"""
import json, os, re, sys

sys.stdout.reconfigure(encoding='utf-8')
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = json.load(open(os.path.join(RAIZ, 'enlaces', 'enlaces.json'), encoding='utf-8'))
T, P = D['termos'], D['palavras']
E = [dict(i=i, t=l[0], p=l[1], k=l[2], r=l[3], n=l[4], frm=l[5].split() if len(l) > 5 else [])
     for i, l in enumerate(D['ligacoes'])]
POS = {'fixa', 'propria', 'herda', 'sentido'}
NEG = {'barra', 'cede'}


def lang(t):
    return T[t][0]


def explicado(a, b):
    ga, gb = T[a['t']][5], T[b['t']][5]
    if ga and ga == gb:
        return True
    def herda(x, y):
        return x['k'] == 'herda' and any(f == y['t'] or (T[f][5] and T[f][5] == T[y['t']][5]) for f in x['frm'])
    return herda(a, b) or herda(b, a) or a['t'] == b['t']


def livro(t):
    return 'ap' if lang(t) == 'grc' else 'dn'


def no(p):
    """Classe da palavra e em que livro(s) a marca é pertinente.

    Termos sem vínculo com a mesma palavra contam como problema só dentro do mesmo livro (o hebraico e o
    aramaico de Daniel são um livro). Entre Daniel e o Apocalipse, a exclusividade vale só nas retomadas
    (regra das alusões); fora delas, a coincidência é "correspondência" e não se marca.
    """
    es = [e for e in E if e['p'] == p]
    pos = [e for e in es if e['k'] in POS]
    neg = [e for e in es if e['k'] in NEG]
    soltos = [(pos[i]['t'], pos[j]['t']) for i in range(len(pos)) for j in range(i + 1, len(pos))
              if not explicado(pos[i], pos[j])]
    mesmo = [(a, b) for a, b in soltos if livro(a) == livro(b)]
    cruz = [(a, b) for a, b in soltos if livro(a) != livro(b)]
    sentido = [e['t'] for e in es if e['k'] == 'sentido']
    refugio = [e for e in pos if any(x['t'] == e['t'] and x['k'] in NEG for x in E)]
    termos = {e['t'] for e in pos}
    cls = ('disputa' if neg else 'coincid' if mesmo else 'sentido' if sentido else 'corresp' if cruz
           else 'heranca' if len(termos) > 1 else 'simples')
    if cls in ('simples', 'corresp', 'heranca') and refugio:
        cls = 'disputa'
    # em que livro a marca é pertinente
    if neg or refugio:
        rel = {'dn', 'ap'}
    else:
        # o problema está nos termos do próprio livro
        rel = {livro(a) for a, b in mesmo} | {livro(t) for t in sentido}
    esq = len({e['t'] for e in es if lang(e['t']) != 'grc'})
    dir_ = len({e['t'] for e in es if lang(e['t']) == 'grc'})
    marcada = cls in ('disputa', 'coincid', 'sentido')
    return dict(cls=cls, esq=esq, dir=dir_, pos=pos, marcada=marcada, rel=rel if marcada else set())


NOS = {p: no(p) for p in P}


# ---------- ocorrências no original ----------
def numeracao_pt(c, v):
    """Numeração do texto aramaico (OSHB) -> numeração portuguesa, que as âncoras da TSA usam.
    3:31–33 = 4:1–3; 4:1–34 = 4:4–37; 6:1 = 5:31; 6:2–29 = 6:1–28."""
    if c == 3 and v >= 31:
        return (4, v - 30)
    if c == 4:
        return (4, v + 3)
    if c == 6:
        return (5, 31) if v == 1 else (6, v - 1)
    return (c, v)


def lemas_daniel():
    x = open(os.path.join(RAIZ, 'fontes', 'originais', 'oshb-wlc', 'Dan.xml'), encoding='utf-8').read()
    occ = {}
    for m in re.finditer(r'<verse osisID="Dan\.(\d+)\.(\d+)">(.*?)</verse>', x, re.S):
        s = occ.setdefault(numeracao_pt(int(m.group(1)), int(m.group(2))), set())
        for lm in re.findall(r'<w\s[^>]*?lemma="([^"]+)"', m.group(3)):
            s.add(lm.split('/')[-1].split()[0])
    return occ


def lemas_apocalipse():
    occ = {}
    for l in open(os.path.join(RAIZ, 'fontes', 'originais', 'morphgnt', '87-Re-morphgnt.txt'), encoding='utf-8'):
        c = l.split()
        if len(c) < 7:
            continue
        occ.setdefault((int(c[0][2:4]), int(c[0][4:6])), set()).add(c[-1])
    return occ


# ---------- marcação ----------
CLITICO = r'(?:-(?:o|a|os|as|lo|la|los|las|lhe|lhes|se|me|te|nos|vos))?'
MARCA = re.compile(r'\[\.enl(?:\.[\w-]+)*\]#(?:\^\d+\^)?(.*?)(?:\^\d+\^)?#')


def desmarcar(s):
    return MARCA.sub(r'\1', s)


def span(p, palavra):
    n = NOS[p]
    esq = f'^{n["esq"]}^' if n['esq'] else ''
    dir_ = f'^{n["dir"]}^' if n['dir'] else ''
    return f'[.enl.enl-w-{p}.enl-{n["cls"]}]#{esq}{palavra}{dir_}#'


def livro_rel(p, lv):
    return NOS[p]['marcada'] and lv in NOS[p]['rel']


def marcar_linha(linha, livro, lemas, log, ref):
    corpus = ('heb', 'arc') if livro == 'dn' else ('grc',)
    linha = desmarcar(linha)
    # palavras mais longas primeiro, para "prazo marcado" não virar "prazo"
    alvo = sorted((p for p in P if livro_rel(p, livro)), key=lambda p: -len(P[p][0]))
    ocupado = []
    trocas = []
    for p in alvo:
        termos = [e['t'] for e in E if e['p'] == p and e['k'] in POS and lang(e['t']) in corpus]
        if not any(set(T[t][6]) & lemas for t in termos):
            continue
        for m in re.finditer(r'(?<!\w)((?:' + P[p][2] + r')' + CLITICO + r')(?!\w)', linha, re.I):
            if any(a < m.end() and m.start() < b for a, b in ocupado):
                continue
            ocupado.append((m.start(), m.end()))
            trocas.append((m.start(), m.end(), p))
            log.append(f'{ref}: {P[p][0]} <- "{m.group(1)}"')
            break
    for a, b, p in sorted(trocas, reverse=True):
        linha = linha[:a] + span(p, linha[a:b]) + linha[b:]
    return linha


_TEXTOS = {}


def textos_tsa():
    """Texto (sem marcas) da linha "Tradução" de cada versículo da TSA: (livro, cap, v) -> texto."""
    if not _TEXTOS:
        for arq in sorted(os.listdir(RAIZ)):
            if not re.match(r'(dn|ap)\d.*\.adoc$', arq):
                continue
            ref, apos = None, False
            for l in open(os.path.join(RAIZ, arq), encoding='utf-8'):
                m = re.match(r'\[\[trad-(dn|ap)(\d+)-v(\d+)\]\]', l)
                if m:
                    ref, apos = (m.group(1), int(m.group(2)), int(m.group(3))), False
                elif l.startswith('|[.trad-nossa]'):
                    apos = True
                elif apos and ref and l.startswith('**'):
                    t = desmarcar(l.strip())
                    _TEXTOS[ref] = t[2:-2] if t.startswith('**') and t.endswith('**') else t
                    apos = False
    return _TEXTOS


def marcar_vol(corpo, refs, occ, log):
    """Linha "Tradução semântica" de um volume, que pode juntar vários versículos.

    Corta a linha por versículo: pelos números ^N^ que o volume põe dentro dela, ou localizando o texto
    de cada versículo da TSA. Se não conseguir, marca a linha inteira com os lemas de todos os versículos.
    """
    lv = refs[0][0]
    rot = ' / '.join(f'{c}:{v}' for _, c, v in refs) + ' (vol.)'
    if len(refs) == 1:
        _, c, v = refs[0]
        return marcar_linha(corpo, lv, occ[lv].get((c, v), set()), log, rot)
    corpo = desmarcar(corpo)
    cortes = []  # (início, (cap, v))
    nums = list(re.finditer(r'(?:^|(?<=\s))\^(\d+)\^ ', corpo))
    if nums:
        porv = {v: (c, v) for _, c, v in refs}
        for m in nums:
            if int(m.group(1)) in porv:
                cortes.append((m.start(), porv[int(m.group(1))]))
    else:
        tx, pos = textos_tsa(), 0
        for l_, c, v in refs:
            t = tx.get((l_, c, v))
            k = corpo.find(t, pos) if t else -1
            if k < 0:
                cortes = []
                break
            cortes.append((k, (c, v)))
            pos = k + len(t)
    if not cortes:
        lem = set().union(*(occ[lv].get((c, v), set()) for _, c, v in refs))
        log.append(f'{rot}: AVISO linha não cortada por versículo; marcada por inteiro')
        return marcar_linha(corpo, lv, lem, log, rot)
    cortes[0] = (0, cortes[0][1])
    partes = []
    for j, (a, cv) in enumerate(cortes):
        b = cortes[j + 1][0] if j + 1 < len(cortes) else len(corpo)
        partes.append(marcar_linha(corpo[a:b], lv, occ[lv].get(cv, set()), log, f'{cv[0]}:{cv[1]} (vol.)'))
    return ''.join(partes)


def marcar(arquivo):
    occ = {'dn': lemas_daniel(), 'ap': lemas_apocalipse()}
    crlf = b'\r\n' in open(arquivo, 'rb').read()
    linhas = open(arquivo, encoding='utf-8').read().split('\n')
    log, ref, livro, apos_trad = [], None, None, False
    for i, l in enumerate(linhas):
        m = re.match(r'\[\[trad-(dn|ap)(\d+)-v(\d+)\]\]', l)
        if m:
            livro, ref = m.group(1), (int(m.group(2)), int(m.group(3)))
            apos_trad = False
            continue
        if l.startswith('|[.trad-nossa]'):
            apos_trad = True
            continue
        if apos_trad and l.startswith('**') and ref:
            linhas[i] = marcar_linha(l, livro, occ[livro].get(ref, set()), log, f'{livro} {ref[0]}:{ref[1]}')
            apos_trad = False
            continue
        if l.startswith('[.vx-trad-rotulo]'):
            refs = [(m_.group(1), int(m_.group(2)), int(m_.group(3)))
                    for m_ in re.finditer(r'<<trad-(dn|ap)(\d+)-v(\d+),', l)]
            if refs:
                cab, corpo = l.split('#', 2)[0:2], l.split('#', 2)[2]
                linhas[i] = '#'.join(cab) + '#' + marcar_vol(corpo, refs, occ, log)
    open(arquivo, 'w', encoding='utf-8', newline='\r\n' if crlf else '\n').write('\n'.join(linhas))
    print(f'{arquivo}: {len(log)} marcas')
    for x in log:
        print('  ' + x)


# ---------- gravação do JSON (uma entrada por linha, para diffs legíveis) ----------
def salvar_json(dados, caminho=os.path.join(RAIZ, 'enlaces', 'enlaces.json')):
    o = ['{']
    ks = list(dados)
    for i, k in enumerate(ks):
        v, fim = dados[k], (',' if i < len(ks) - 1 else '')
        if isinstance(v, list) and k == 'ligacoes':
            o.append(f'"{k}": [')
            o += [' ' + json.dumps(x, ensure_ascii=False) + (',' if j < len(v) - 1 else '') for j, x in enumerate(v)]
            o.append(']' + fim)
        elif isinstance(v, dict):
            o.append(f'"{k}": {{')
            kk = list(v)
            o += [' ' + json.dumps(c, ensure_ascii=False) + ': ' + json.dumps(v[c], ensure_ascii=False)
                  + (',' if j < len(kk) - 1 else '') for j, c in enumerate(kk)]
            o.append('}' + fim)
        else:
            o.append(json.dumps(k, ensure_ascii=False) + ': ' + json.dumps(v, ensure_ascii=False) + fim)
    s = '\n'.join(o + ['}']) + '\n'
    json.loads(s)
    open(caminho, 'w', encoding='utf-8', newline='\n').write(s)


# ---------- geração ----------
def dados_js():
    return json.dumps(D, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')


def footer(url):
    s = open(os.path.join(RAIZ, 'enlaces', 'modal.template.html'), encoding='utf-8').read()
    return s.replace('/*DATA*/null', dados_js()).replace('/*GRAFO_URL*/"enlaces.html"', json.dumps(url))


# Nos volumes, as remissões à TSA ficam <<trad-…>> (o HAP as resolve pelo id). No HTML local o alvo não está na
# página: o verso vai para a leitura corrida (ler-…), o resto para a tradução anotada; os apelidos dos antigos
# apêndices vão para o capítulo.
RESOLVEDOR = '''
<!-- Remissões à TSA (GERADO por ferramentas/enlaces.py; não editar à mão). -->
<script>
(function(){
  var BASE = "{url-tsa}";
  var APELIDOS = {"apendice-traducao-dn7":"tsa-dn7","apendice-traducao-dn8":"tsa-dn8","apendice-traducao-dn11":"tsa-dn10-12"};
  function resolver(){
    document.querySelectorAll('a[href^="#"]').forEach(function(a){
      var id = decodeURIComponent(a.getAttribute("href").slice(1));
      if (!id || document.getElementById(id)) return;
      var m = id.match(/^trad-(dn|ap)(\\d+)-v(\\d+)$/), url = null;
      if (m) url = BASE + "leitura.html#ler-" + m[1] + m[2] + "-v" + m[3];
      else if (APELIDOS[id]) url = BASE + "tsa.html#" + APELIDOS[id];
      else if (/^(trad|tsa)-/.test(id)) url = BASE + "tsa.html#" + id;
      if (url) { a.href = url; a.target = "_blank"; a.rel = "noopener"; }
    });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", resolver); else resolver();
})();
</script>
'''


def gerar():
    open(os.path.join(RAIZ, 'docinfo-footer.html'), 'w', encoding='utf-8', newline='\n').write(footer('enlaces.html'))
    g = open(os.path.join(RAIZ, 'enlaces', 'grafo.template.html'), encoding='utf-8').read()
    open(os.path.join(RAIZ, 'enlaces.html'), 'w', encoding='utf-8', newline='\n').write(g.replace('/*DATA*/null', dados_js()))
    print('gerados: docinfo-footer.html, enlaces.html')


def tabela():
    for p in P:
        n = NOS[p]
        rel = '+'.join(sorted(n['rel'])) if n['marcada'] else '-'
        print(f'{n["esq"] or "":>2} {P[p][0]:<16} {n["dir"] or "":<2} {n["cls"]:<8} marca em: {rel}')


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'gerar':
        gerar()
    elif cmd == 'marcar':
        for a in sys.argv[2:]:
            marcar(a)
    elif cmd == 'volume':
        pasta, nome = sys.argv[2], sys.argv[3]
        destino = os.path.join(pasta, f'{nome}-docinfo-footer.html')
        open(destino, 'w', encoding='utf-8', newline='\n').write(footer('{url-tsa}enlaces.html') + RESOLVEDOR)
        print('gerado:', destino)
    elif cmd == 'tabela':
        tabela()
    else:
        print(__doc__)
