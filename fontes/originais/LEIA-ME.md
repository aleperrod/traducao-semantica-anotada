# Fontes originais (cópias locais permanentes)

Recolhidas em 2026-11-15 das áreas temporárias das sessões anteriores, sem novo download.
**Antes de baixar qualquer texto, procurar aqui.** O que for baixado de novo entra aqui, e não na área temporária.

- `oshb-wlc/`: WLC com a morfologia do OSHB, todo o Antigo Testamento (github.com/openscriptures/morphhb, pasta `wlc`).
  Licença: WLC em domínio público; morfologia CC BY 4.0.
- `morphgnt/`: MorphGNT, texto do SBLGNT (github.com/morphgnt/sblgnt): `87-Re-morphgnt.txt` (Apocalipse),
  `64-Jn.txt`, `67-1Co.txt`. Licença: CC BY-SA 3.0; texto do SBLGNT sob a licença do SBLGNT.
- `sblgnt-aparato/Rev.txt`: aparato do SBLGNT para o Apocalipse (github.com/LogosBible/SBLGNT, `data/sblgntapp/text`).
- `tb-wikisource/`: TB 1917, wikitexto bruto do Wikisource, um arquivo por capítulo (`Livro_CAPÍTULO.txt`).
  Os capítulos já usados num arquivo da TSA têm também a sua cópia em `fontes/tb-*-wikisource.txt`.

Uso: `python -I ferramentas/preencher.py fontes/originais/oshb-wlc/Dan.xml fontes/tb-dnNN-wikisource.txt N fontes/dnNN.src.adoc dnNN.adoc`.

## Cuidado com a TB do Wikisource

A página de Daniel III foi vandalizada em 2025-11-18/20 por contas temporárias (paródia: "Senhor Nezzer", "coelho de ouro").
`tb-wikisource/Daniel_III.txt` é a revisão 197039 (2010-02-08), a última íntegra, baixada por
`https://pt.wikisource.org/w/index.php?oldid=197039&action=raw`. Conferido em 2026-11-15: Daniel I–XII e Apocalipse I–V, XIII
estão íntegros (as edições posteriores a 2010 em Apocalipse III e XIII são reversões de vandalismo).
Conferido em 2026-11-22: Apocalipse VI–XI têm só a revisão de criação (2009). Apocalipse XII: a revisão 557371
(2026-08-01, conta temporária, "correção") apagou o v. 18; `tb-wikisource/Apocalipse_XII.txt` é a revisão 189903 (2009), íntegra. Antes de usar um capítulo
novo, conferir o histórico da página (API: `action=query&prop=revisions&rvprop=ids|timestamp|user`).

Baixados em 2026-11-22, para as notas de Ap 6–7, com o histórico conferido: Isaías II, XXV, XXXIV, XLIX; Oseias X; Zacarias I
(só edições de 2009–2010, de manutenção); Gênesis IX (edição de 2019 só ortográfica: maiúsculas e "cinqüenta" → "cinquenta").

Baixados em 2026-11-22, para as notas de Ap 8–9, com o histórico conferido: Êxodo VII, IX, X; Gênesis XIX; Jeremias IX, LI;
Salmos CXV (edições de 2010–2019, só ortográficas ou de manutenção); Jó XXVI é a revisão 197948 (2010), porque a de 2019
(conta anônima) introduziu um erro em 26:12 ("Raabee").

Baixados em 2026-11-22, para as notas de Ap 10–11, com o histórico conferido (só revisões de 2009–2010): Ezequiel III,
XXXVII, XL; Zacarias II; I Reis XVII; II Reis I, II; Jeremias V; Amós III.

Baixado em 2026-11-23, para Ap 21–22, com o histórico conferido: Apocalipse XXI (rev. 189912) tem só a revisão de
criação (2009). Apocalipse XXII (já local): a edição anônima de 2012-03-24 (rev. 235227) foi revertida no dia seguinte
(rev. 235244, mesmo tamanho da revisão de criação 189913); a cópia local tem esse texto.
Baixados em 2026-11-23, para Ap 14–16, com o histórico conferido: Apocalipse XV (rev. 189906) e XVI (189907) têm só a
revisão de criação (2009). Apocalipse XIV (já local, rev. 189905) também.
Baixados em 2026-11-23, para Ap 17–20, com o histórico conferido: Apocalipse XVII (rev. 189908) e XVIII (189909) têm só a
revisão de criação (2009). Apocalipse XIX e XX foram editados em 2025-01-31/02-01 por contas anônimas (revs. 526692, 526603,
526693), que trocaram frases inteiras por redação de outra tradução, sem fonte ("fizera os sinais, com que enganou" em 19:20;
"para todo o sempre" em 20:10; "inferno" e "mundo dos mortos" por "Hades" em 20:13–14). As cópias locais são as revisões de
criação: XIX = 189910, XX = 189911 (`https://pt.wikisource.org/w/index.php?oldid=NNN&action=raw`).

## Ben Chayyim (Segunda Bíblia Rabínica, Veneza, Bomberg, 1524–25)

Só há digitalizações (imagens), não transcrições. Baixadas em 2026-11-22, de archive.org (item
The_Second_Rabbinic_Bible_Vol_4, os Escritos), só as páginas necessárias, em `ben-chayyim/`:
- `Dn08_01-08_vol4_n362.jpg` (página n362: Dn 7:22–28 e 8:1–8), largura 1600;
- `Dn08_09-_vol4_n363.jpg` (página n363: começa em Dn 8:9), largura 1600;
- `Dn08_09_recorte.jpg` (recorte em resolução máxima, via IIIF, da primeira linha de Dn 8:9).
Para outras páginas: https://archive.org/download/The_Second_Rabbinic_Bible_Vol_4/page/nNNN_w1600.jpg (conferido: n360 e n361 são Dn 7,
n362–n363 são Dn 8, n364 começa em Dn 9); recorte: https://iiif.archive.org/iiif/The_Second_Rabbinic_Bible_Vol_4$NNN/pct:x,y,w,h/full/0/default.jpg.
Conferido: Dn 8:9 igual ao WLC (וּמִן הָאַחַת מֵהֶם יָצָא קֶרֶן אַחַת מִצְּעִירָה…); o tav de אַחַת está dilatado para justificar
a linha, como era uso tipográfico, e não é אחרת.

## Montgomery (International Critical Commentary, Daniel, 1927)

`montgomery/montgomery-icc-daniel-1927.txt`: texto OCR (djvu.txt) de J. A. Montgomery, *A Critical and Exegetical
Commentary on the Book of Daniel* (Edimburgo, T. & T. Clark, 1927), archive.org, item `criticalexegetic22montuoft`.
Baixado em 2026-12-01 (1,5 MB) para o prefácio da edição impressa. Domínio público (autor morto em 1949). O OCR
estraga o hebraico e os números de versículo; conferir na imagem da página antes de citar números ou letras
hebraicas. Dn 8:9: exposição na p. 333; nota textual na p. 338, continuada na 339 (correções de Graetz e Bevan).
Dn 9:26b: pp. 383-384 ("Acc. to the modern interpretation he must be Ant. Epiph."; a correção עַם → עִם, rejeitada).
Graetz (1871) e Bevan (1892) na resenha da literatura, p. 109.
Imagens: `montgomery-p109.jpg`, `-p333.jpg`, `-p338.jpg`, `-p339.jpg`, `-p383.jpg`, `-p384.jpg` (largura 1600), de
https://archive.org/download/criticalexegetic22montuoft/page/nNNN_w1600.jpg, com NNN = página impressa + 35
(mapa em `criticalexegetic22montuoft_page_numbers.json`, no mesmo item).
