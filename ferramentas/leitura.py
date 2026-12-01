"""Gera a leitura corrida da TSA (leitura.adoc) a partir das linhas da tradução dos capítulos.

Uso (a partir de tsa/): python -I ferramentas/leitura.py && asciidoctor -v -o leitura.html leitura.adoc
Para o HAP: python -I ferramentas/leitura.py --hap  (leitura-hap.adoc: remissões <<id,rótulo>>; o grafo em {url-grafo})

Não se edita leitura.adoc à mão: ele é refeito a cada execução. O texto vem da linha "Tradução" de cada versículo,
com as marcas de enlace; os parágrafos vêm da seção "A Divisão do Texto e as Vozes" de cada arquivo (o primeiro
versículo de cada parte e subparte), das mudanças de voz (rubrica "Quem fala") e do começo de cada capítulo.
Cada versículo leva a âncora ler-dnC-vN / ler-apC-vN, para as remissões dos volumes, e o seu número leva à análise
do versículo em tsa.html.
"""
import os, re, sys

sys.stdout.reconfigure(encoding='utf-8')
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARQUIVOS = ['dn01', 'dn02', 'dn03', 'dn04', 'dn05', 'dn06', 'dn07', 'dn08', 'dn09', 'dn10-12',
            'ap01', 'ap02-03', 'ap04-05', 'ap06-07', 'ap08-09', 'ap10-11', 'ap12', 'ap13', 'ap14-16', 'ap17-18', 'ap19-20', 'ap21-22']
LIVROS = [('dn', 'Daniel', 12), ('ap', 'Apocalipse', 22)]
TSA = 'tsa.html'


def ler_arquivo(nome):
    s = open(os.path.join(RAIZ, nome + '.adoc'), encoding='utf-8').read()
    linhas = s.split('\n')
    cap_anc = re.search(r'^\[\[(tsa-[\w-]+)\]\]\n== ', s, re.M).group(1)
    glos = re.search(r'^\[\[([\w-]*glossario)\]\]', s, re.M).group(1)
    # inícios de parágrafo, pela divisão do texto
    inicios = set()
    m = re.search(r'^=== A Divisão do Texto e as Vozes\n(.*?)\n\[\[', s, re.M | re.S)
    if m:
        for c, v in re.findall(r'^\.{1,3} \**(\d+):(\d+)', m.group(1), re.M):
            inicios.add((int(c), int(v)))
    blocos = {int(c): nota.strip() for c, nota in re.findall(r'^// leitura-bloco: (\d+): (.*)$', s, re.M)}
    versos, ref, voz, apos = [], None, None, False
    for l in linhas:
        a = re.match(r'\[\[trad-(dn|ap)(\d+)-v(\d+)\]\]', l)
        if a:
            ref, voz, apos = (a.group(1), int(a.group(2)), int(a.group(3))), None, False
            continue
        if ref and l.startswith('__Quem fala:__'):
            voz = l[len('__Quem fala:__'):].strip()
            continue
        if l.startswith('|[.trad-nossa]'):
            apos = True
            continue
        if apos and ref and l.startswith('**'):
            texto = l.strip()
            if texto.startswith('**') and texto.endswith('**'):
                texto = texto[2:-2]
            versos.append(dict(livro=ref[0], cap=ref[1], v=ref[2], texto=texto, voz=voz,
                               novo=(ref[1], ref[2]) in inicios, cap_anc=cap_anc, glos=glos,
                               bloco=blocos.get(ref[1])))
            apos = False
    return versos


HAP = False  # --hap: remissões em <<id,rótulo>> (o HAP as resolve pelo id) e grafo em {url-grafo}


def ref(id_, rotulo, papel=None):
    if HAP:
        return f'<<{id_},{rotulo}>>'
    return 'link:{tsa-ref}' + id_ + '[' + rotulo + (f',role={papel}' if papel else '') + ']'


def grafo(rotulo):
    return 'link:{url-grafo}[' + rotulo + ']'


def remissoes(t):
    """As remissões internas da TSA viram links para tsa.html (o # entra por atributo, depois das marcas)."""
    if HAP:
        return t
    t = re.sub(r'<<([\w-]+),([^>]+)>>', lambda m: ref(m.group(1), m.group(2)), t)
    return re.sub(r'<<([\w-]+)>>', lambda m: ref(m.group(1), 'ver'), t)


def gerar():
    todos = []
    for n in ARQUIVOS:
        todos += ler_arquivo(n)
    out = ['= Tradução Semântica Anotada: Leitura Corrida',
           ':doctype: article', ':lang: pt-BR', ':docinfo: shared', ':toc: left', ':toc-title: Livros e capítulos',
           ':toclevels: 2', ':sectanchors:', f':tsa-ref: {TSA}#', ':url-grafo: enlaces.html', '',
           '// GERADO por ferramentas/leitura.py a partir das linhas da tradução dos capítulos. Não editar à mão.', '',
           '[[ler-abertura]]',
           '[.ler-intro]',
           '--',
           'Este é o texto da Tradução Semântica Anotada para ler de seguida, como num livro. '
           'O número de cada versículo leva à sua análise: o texto original, a Tradução Brasileira de 1917, '
           'a tradução com as notas e os esclarecimentos. No começo de cada capítulo há links para a introdução e o glossário dele.',
           '',
           'Os sinais da tradução continuam aqui. ⸢ ⸣ marcam palavras que o português exige e o original não tem. '
           '° marca o verbo "erguer-se, ficar de pé". Os números pequenos em volta de algumas palavras, como em ^1^prazo^2^, '
           'indicam enlaces com mais de um termo do original; clique na palavra para vê-los, ou leia ' + ref('tsa-enlaces', 'como funcionam os enlaces') + '. '
           'O botão no canto da página oculta essas marcas.',
           '',
           (ref('tsa-apresentacao', 'Abrir a tradução anotada completa') if HAP else f'link:{TSA}[Abrir a tradução anotada completa]')
           + ' · ' + grafo('Abrir o grafo dos enlaces'),
           '--', '']
    for sig, nome, ncaps in LIVROS:
        caps = sorted({(x['cap']) for x in todos if x['livro'] == sig})
        out += [f'[[ler-{sig}]]', f'== {nome}', '']
        faltam = []

        def fechar_faltas():
            if not faltam:
                return
            if len(faltam) == 1:
                out.extend([f'[.ler-falta]', f'{nome} {faltam[0]} ainda não foi traduzido nesta obra.', ''])
            else:
                lig = ' e ' if len(faltam) == 2 else ' a '
                out.extend([f'[.ler-falta]', f'{nome} {faltam[0]}{lig}{faltam[-1]} ainda não foram traduzidos nesta obra.', ''])
            faltam.clear()

        for c in range(1, ncaps + 1):
            if c not in caps:
                faltam.append(c)
                continue
            fechar_faltas()
            vs = [x for x in todos if x['livro'] == sig and x['cap'] == c]
            vs.sort(key=lambda x: x['v'])
            out += [f'[[ler-{sig}{c}]]', f'=== {nome} {c}', '',
                    '[.ler-links]',
                    ref(vs[0]['cap_anc'], 'Introdução e notas') + ' · ' + ref(vs[0]['glos'], 'Glossário') + ' · ' + grafo('Grafo dos enlaces'),
                    '']
            if vs[0]['bloco']:
                # trecho sem divisão nos manuscritos: os parágrafos são da TSA, e o leitor pode juntá-los
                out += ['[.ler-nota]', vs[0]['bloco'], '', '[.ler-run]', '--']
            par, voz_atual = [], None
            for i, x in enumerate(vs):
                quebra = i == 0 or x['novo'] or (x['voz'] and x['voz'] != voz_atual)
                if quebra and par:
                    out += ['[.ler-p]', ' '.join(par), '']
                    par = []
                if x['voz'] and x['voz'] != voz_atual:
                    out += ['[.ler-voz]', remissoes(x['voz']), '']
                    voz_atual = x['voz']
                ancora = f'ler-{sig}{c}-v{x["v"]}'
                par.append(f'[[{ancora}]]' + ref(f'trad-{sig}{c}-v{x["v"]}', str(x['v']), 'vn') + ' ' + remissoes(x['texto']))
            if par:
                out += ['[.ler-p]', ' '.join(par), '']
            if vs[0]['bloco']:
                out += ['--', '']
        fechar_faltas()
    nome = 'leitura-hap.adoc' if HAP else 'leitura.adoc'
    open(os.path.join(RAIZ, nome), 'w', encoding='utf-8', newline='\n').write('\n'.join(out))
    print(f'{nome}: {len(todos)} versículos')


if __name__ == '__main__':
    HAP = '--hap' in sys.argv
    gerar()
