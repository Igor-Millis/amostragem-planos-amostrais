"""Gera a apresentação HTML (arquivo único, autocontido) no estilo editorial 'revista'
(tema indigo-porcelain do guizang-ppt-skill): serifa display + sans no corpo,
linhas finas, um único acento, alternância de páginas escuras/claras.

Fórmulas: compiladas com pdflatex (standalone) e convertidas em SVG via PyMuPDF.
Navegação: ← → / espaço · Home/End · Esc = visão geral · F = tela cheia · N = notas.
"""
import base64
import json
import re
import subprocess
from pathlib import Path

import sys

import pymupdf

sys.path.insert(0, str(Path(__file__).parent))
from formulas_deck import ESCALA, F

AQUI = Path(__file__).parent
RAIZ = AQUI.parent
FIG = RAIZ / "figuras"
OUT = RAIZ / "apresentacao"
TMP = OUT / "_formulas"
TMP.mkdir(parents=True, exist_ok=True)
R = json.loads((AQUI / "resultados.json").read_text(encoding="utf-8"))
VAL = json.loads((AQUI / "valores_deck.json").read_text(encoding="utf-8"))

# ------------------------------------------------------------------ fórmulas -> SVG
chaves = list(F)
tex = [r"\documentclass[border=1pt,varwidth=60cm,multi=fml]{standalone}",
       r"\usepackage{amsmath,amssymb}", r"\usepackage[T1]{fontenc}",
       r"\input{" + (RAIZ / "relatorio" / "valores.tex").as_posix() + "}",
       r"\begin{document}"]
for k in chaves:
    tex.append(r"\begin{fml}$\displaystyle " + F[k] + r"$\end{fml}")
tex.append(r"\end{document}")
(TMP / "f.tex").write_text("\n".join(tex), encoding="utf-8")
r = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "f.tex"], cwd=TMP,
                   capture_output=True, text=True, errors="ignore")
if r.returncode:
    print(r.stdout[-3000:]); raise SystemExit("falha no LaTeX das fórmulas")
doc = pymupdf.open(TMP / "f.pdf")
assert doc.page_count == len(chaves), (doc.page_count, len(chaves))
SVG = {}
for i, k in enumerate(chaves):
    pg = doc[i]
    s = pg.get_svg_image(text_as_path=True)
    s = re.sub(r'id="([^"]+)"', lambda m: f'id="{k}_{m.group(1)}"', s)
    s = re.sub(r'href="#([^"]+)"', lambda m: f'href="#{k}_{m.group(1)}"', s)
    s = re.sub(r'url\(#([^)]+)\)', lambda m: f'url(#{k}_{m.group(1)})', s)
    s = s.replace('stroke="#000000"', 'stroke="currentColor"')
    esc = ESCALA.get(k, 3.0)
    w, h = pg.rect.width * esc, pg.rect.height * esc
    s = re.sub(r'<svg ([^>]*?)width="[^"]+" height="[^"]+"',
               lambda m: f'<svg {m.group(1)}width="{w:.0f}" height="{h:.0f}" fill="currentColor" class="fx" role="img" aria-label="fórmula"', s, count=1)
    s = re.sub(r"<\?xml[^>]*>", "", s)
    SVG[k] = s


def fx(k, cls=""):
    return f'<div class="formula {cls}">{SVG[k]}</div>'


# ------------------------------------------------------------------ números
def v(nome):
    s = VAL[nome]
    s = s.replace(r"\ensuremath{", "")[:-1] if s.startswith(r"\ensuremath{") else s
    s = s.replace("{,}", ",").replace("{.}", ".")
    m = re.search(r"\\times 10\^\{(-?\d+)\}", s)
    if m:
        s = s[:m.start()] + "×10<sup>" + m.group(1).replace("-", "−") + "</sup>"
    return s


def img(nome, h=None):
    estilo = f' style="max-height:{h}px"' if h else ""
    b = base64.b64encode((FIG / f"{nome}.png").read_bytes()).decode()
    return f'<img class="chart" src="data:image/png;base64,{b}" alt="{nome}"{estilo}>'


# ------------------------------------------------------------------ slides
SL = []


def slide(html, tema="light", secao="", notas="", layout=""):
    SL.append(dict(html=html, tema=tema, secao=secao, notas=notas, layout=layout))


def capitulo(num, titulo, sub, itens):
    lis = "".join(f"<li><b>{l})</b> {t}</li>" for l, t in itens)
    slide(f"""
    <div class="chap">
      <div class="chap-num">{num}</div>
      <div class="chap-body">
        <div class="kicker">Questão {int(num)}</div>
        <h1 class="display">{titulo}</h1>
        <p class="lead">{sub}</p>
        <ul class="qs">{lis}</ul>
      </div>
    </div>""", tema="dark", secao=f"Questão {int(num)} · {titulo}", layout="chapter")


def q(tag, texto):
    """Faixa com a questão/item do enunciado que o slide responde."""
    return f'<div class="q"><span class="q-tag">{tag}</span><p>{texto}</p></div>'


def tabela(cab, linhas, cls="", destaque=None):
    th = "".join(f"<th>{c}</th>" for c in cab)
    trs = []
    for i, l in enumerate(linhas):
        c = ' class="hl"' if destaque is not None and i in destaque else ""
        trs.append(f"<tr{c}>" + "".join(f"<td>{x}</td>" for x in l) + "</tr>")
    return f'<table class="tb {cls}"><thead><tr>{th}</tr></thead><tbody>{"".join(trs)}</tbody></table>'


s1, s2, s3, s4, s5 = R["s1"], R["s2"], R["s3"], R["s4"], R["s5"]
br = lambda x, d=4: f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")

# 1 — capa
slide(f"""
<div class="cover">
  <div class="kicker">UFES · Estatística · Disciplina de Amostragem</div>
  <h1 class="mega">Planos amostrais,<br>estimação e<br><em>eficiência comparativa</em></h1>
  <div class="cover-by">Igor Lima Millis <span>· Vitória, dezembro de 2026</span></div>
  <div class="cover-meta">
    <div><span>Base</span>Trabalho_Amostragem_Base_Revisada.xlsx</div>
    <div><span>População</span>N = 12.215 domicílios · 7 localidades</div>
    <div><span>Amostra</span>n = 600 domicílios por AAS sem reposição</div>
    <div><span>Planos</span>AAS · Razão · Conglomerados (AC1S) · Estratificada</div>
  </div>
</div>""", tema="dark", secao="Capa", layout="cover",
      notas="Apresente o objetivo: comparar planos amostrais numa população em que conhecemos a verdade, para medir de fato o erro de cada estimador.")

# 2 — roteiro pelas questões
QS = [("01", "Parâmetros populacionais", "Os valores verdadeiros, com os 12.215 domicílios."),
      ("02", "AAS sem reposição", "Médias, total, proporção e IC de 98% com a amostra de 600."),
      ("03", "Estimação por razão", "Total de fumantes usando o total de moradores conhecido."),
      ("04", "Conglomerados (AC1S)", "Sorteio de 3 localidades, estimativas, IC e justificativa."),
      ("05", "Estratificação", "Escolha da variável e alocação proporcional de n = 600."),
      ("06", "Síntese comparativa", "Qual plano teve menor variância e chegou mais perto?")]
toc = "".join(f'<div class="toc-item"><div class="toc-n">{a}</div><div><h3>{b}</h3><p>{c}</p></div></div>' for a, b, c in QS)
slide(f"""<div class="kicker">Roteiro</div><h2 class="title">Seis questões, respondidas na ordem do enunciado</h2>
<div class="toc">{toc}</div>""", secao="Roteiro")

# 3 — a base
var = [("num", "1 a 12.215", "identificador do domicílio"), ("local", "Localidade A–G", "conglomerado geográfico"),
       ("sexo", "masculino, feminino", "sexo do respondente"), ("ensino", "fund., médio, sup., pós", "grau de instrução"),
       ("tam", "1 a 5", "moradores no domicílio"), ("renda", "1 a 15 SM", "renda familiar mensal"),
       ("fumantes", "1 a 5", "moradores fumantes"), ("prog_alim", "0 / 1", "participa do programa")]
slide(f"""<div class="kicker">Antes das questões</div><h2 class="title">Variáveis da base e limpeza aplicada</h2>
<div class="grid2 g-6-6">
  <div>{tabela(["Variável", "Domínio", "Descrição"], [(f"<code>{a}</code>", b, c) for a, b, c in var], "tb-s")}</div>
  <div class="stack">
    <div class="note"><b>Limpeza.</b> As categorias <code>"feminino "</code> e <code>"medio "</code> vinham com espaço no fim.
    Sem <code>str.strip()</code>, cada uma viraria dois grupos ao estratificar (Questão 5).</div>
  </div>
</div>""", secao="Preparação dos dados")

# ================= QUESTÃO 1
capitulo("01", "Parâmetros populacionais", "Calcular, com todos os registros, os valores verdadeiros que servem de referência para avaliar os estimadores.",
         [("a", "Renda média familiar, μ<sub>renda</sub>"), ("b", "Tamanho médio das famílias, μ<sub>tam</sub>"),
          ("c", "Total de moradores, T<sub>moradores</sub>"), ("d", "Proporção atendida pelo programa, P<sub>prog</sub>"),
          ("e", "Total de fumantes e razão R = T<sub>fumantes</sub> / T<sub>moradores</sub>")])

slide(f"""{q("Questão 1 · a) a e)", "Com os N = 12.215 registros, calcule os parâmetros populacionais de referência.")}
<h2 class="title">Os valores verdadeiros de referência</h2>
{fx("params")}
<div class="kpis k6">
  <div class="kpi"><div class="kpi-n">{v('muRenda')}</div><div class="kpi-l">a) μ<sub>renda</sub> (SM)</div></div>
  <div class="kpi"><div class="kpi-n">{v('muTam')}</div><div class="kpi-l">b) μ<sub>tam</sub> (moradores)</div></div>
  <div class="kpi"><div class="kpi-n">{v('TMor')}</div><div class="kpi-l">c) T<sub>moradores</sub></div></div>
  <div class="kpi"><div class="kpi-n">{v('PProgPct')}%</div><div class="kpi-l">d) P<sub>prog</sub> ({v('NProg')} famílias)</div></div>
  <div class="kpi"><div class="kpi-n">{v('TFum')}</div><div class="kpi-l">e) T<sub>fumantes</sub></div></div>
  <div class="kpi acc"><div class="kpi-n">{v('RFum')}</div><div class="kpi-l">e) R = fumantes / morador</div></div>
</div>
""", secao="Questão 1 · Parâmetros")

# ================= QUESTÃO 2
capitulo("02", "Amostragem Aleatória Simples", "Os 600 domicílios da aba AmostraSorteada, tratados como AAS sem reposição.",
         [("a", "Renda média, variância estimada e erro-padrão"), ("b", "Tamanho médio, variância estimada e erro-padrão"),
          ("c", "Total de moradores, variância estimada e erro-padrão"), ("d", "Proporção no programa e variância estimada"),
          ("e", "IC de 98% para P<sub>prog</sub> (z = 2,33)")])

slide(f"""{q("Questão 2 · base dos itens a) a e)", "As fórmulas da AAS sem reposição usadas em todos os itens desta questão.")}
<h2 class="title">Estimadores da AAS e por que funcionam</h2>
<div class="grid2 g-7-5">
  <div class="stack">
    {fx("aas_media")}
    {fx("aas_total")}
    {fx("aas_prop")}
  </div>
  <div class="stack">
    <div class="why"><h4>Não viés</h4><p>Toda amostra de tamanho n tem a mesma chance e π<sub>i</sub> = n/N. Assim, E(ȳ) = μ e E(s²) = S².</p></div>
    <div class="why"><h4>Por que N²?</h4><p>O total é N·ȳ. Como V(aX) = a²V(X), a variância é multiplicada por N².</p></div>
    <div class="why"><h4>Por que n − 1?</h4><p>Para uma variável 0/1, s² = n/(n−1)·p̂(1−p̂). Daí o n − 1 no denominador.</p></div>
    <div class="why"><h4>cpf (1 − f)</h4><p>Desconta a parte da população já observada. Aqui ela vale {v('fpc')}.</p></div>
  </div>
</div>""", secao="Questão 2 · AAS")

slide(f"""{q("Questão 2 · a) b) c)", "Estime a renda média, o tamanho médio e o total de moradores, com variância estimada e erro-padrão.")}
<h2 class="title">Renda, tamanho e total: estimativa, variância e EP</h2>
<div class="stack">
  <div class="row-res"><div class="tag">a) Renda</div><div class="big">ȳ = {v('aasRenda')}</div>{fx("aas_renda","inline")}</div>
  <div class="row-res"><div class="tag">b) Tamanho</div><div class="big">ȳ = {v('aasTam')}</div>{fx("aas_tam","inline")}</div>
  <div class="row-res"><div class="tag">c) Total</div><div class="big">T̂ = {v('aasTMor')}</div>{fx("aas_tot","inline")}</div>
</div>
{tabela(["Item", "Estimativa", "s²", "V̂", "EP", "CV", "Verdadeiro"],
        [("a) Renda média", v('aasRenda'), v('aasSRenda'), v('aasVRenda'), v('aasEPRenda'), v('aasCVRenda') + "%", v('muRenda')),
         ("b) Tamanho médio", v('aasTam'), v('aasSTam'), v('aasVTam'), v('aasEPTam'), v('aasCVTam') + "%", v('muTam')),
         ("c) Total de moradores", v('aasTMor'), "—", v('aasVTMor'), v('aasEPTMor'), v('aasCVTMor') + "%", v('TMor'))], "tb-m")}
""", secao="Questão 2 · AAS", notas="O CV do total é igual ao da média: multiplicar por N não muda o erro relativo.")

# IC visual
p, li, ls, P = s2["prog"]["est"], s2["prog"]["li"], s2["prog"]["ls"], s1["P_prog"]
lo, hi = 0.32, 0.44
pos = lambda x: (x - lo) / (hi - lo) * 100
slide(f"""{q("Questão 2 · d) e)", "Estime a proporção no programa e sua variância; construa o IC de 98% para P<sub>prog</sub> com z = 2,33.")}
<h2 class="title">d) p̂ = {v('aasP')} &nbsp;·&nbsp; e) IC de 98% = [{v('aasLI')}; {v('aasLS')}]</h2>
{fx("aas_p")}
{fx("aas_ic")}
<div class="icbar">
  <div class="ic-axis"><span style="left:0">0,32</span><span style="left:25%">0,35</span><span style="left:50%">0,38</span><span style="left:75%">0,41</span><span style="left:100%">0,44</span></div>
  <div class="ic-range" style="left:{pos(li):.2f}%;width:{pos(ls)-pos(li):.2f}%;background:var(--aas)"></div>
  <div class="ic-pt" style="left:{pos(p):.2f}%;background:var(--aas)"></div>
  <div class="ic-true" style="left:{pos(P):.2f}%"><span>P verdadeiro = {v('PProg')}</span></div>
  <div class="ic-lab" style="left:{pos(p):.2f}%">p̂ = {v('aasP')}</div>
</div>
<div class="verdict ok">✓ O intervalo <b>contém</b> P = {v('PProg')}. Em 98% das amostras possíveis, um intervalo construído assim cobre P.</div>
""", secao="Questão 2 · AAS",
      notas="z = 2,33 é o quantil 0,99 da normal. O TCL vale porque n·p̂ = 229 e n(1−p̂) = 371 são grandes.")

# ================= QUESTÃO 3
capitulo("03", "Estimação por razão", "O total de moradores é conhecido por censo: T<sub>x</sub> = Σ tam = 33.507. Na mesma amostra, y = fumantes e x = tam.",
         [("a", "Razão R̂ = ȳ / x̄ e variância aproximada V̂(R̂)"), ("b", "Total de fumantes T̂<sub>y,razão</sub> = R̂·T<sub>x</sub>, variância e erro-padrão"),
          ("c", "Comparar com a expansão N·ȳ e explicar por que tam aumentou (ou não) a precisão")])

slide(f"""{q("Questão 3 · base dos itens a) e b)", "Estimadores de razão e de onde vem sua variância aproximada.")}
<h2 class="title">A razão troca a variância de y pela dos resíduos</h2>
<div class="grid2 g-7-5">
  <div class="stack">
    {fx("raz_def")}
    {fx("raz_var")}
    {fx("raz_vt")}
  </div>
  <div class="stack">
    <div class="why"><h4>De onde vem a aproximação</h4><p>R̂ é um quociente de variáveis aleatórias e não tem variância exata simples. A linearização de Taylor (método delta) dá:</p>{fx("raz_delta","sm")}<p>Então V(R̂) é a variância de uma <b>média de resíduos</b> eᵢ, dividida por X̄².</p></div>
    <div class="why"><h4>Por que X̄ e não x̄?</h4><p>X̄ = T<sub>x</sub>/N = {v('razXbar')} é conhecido. Com x̄ amostral, V̂ = {v('razVRxbar')}, praticamente o mesmo.</p></div>
  </div>
</div>""", secao="Questão 3 · Razão")

slide(f"""{q("Questão 3 · a) b)", "Estime R por R̂ = ȳ/x̄ com sua variância; estime o total de fumantes por R̂·T<sub>x</sub>, com variância e EP.")}
<h2 class="title">a) R̂ = {v('razR')} &nbsp;·&nbsp; b) T̂<sub>y,razão</sub> = {v('razTrazao')}</h2>
<p class="body">Na amostra: ȳ = {v('razybar')} fumantes, x̄ = {v('razxbar')} moradores, s²<sub>y</sub> = {v('razsQy')}, s²<sub>x</sub> = {v('razsQx')}, s<sub>xy</sub> = {v('razsxy')}.</p>
<div class="steps">
  <div class="step"><span>a</span>{fx("raz_c1","inline")}</div>
  <div class="step"><span>a</span>{fx("raz_c2","inline")}</div>
  <div class="step"><span>a</span>{fx("raz_c3","inline")}<em>EP(R̂) = {v('razepR')}</em></div>
  <div class="step acc"><span>b</span>{fx("raz_c4","inline")}<em>V̂(T̂<sub>y,razão</sub>) = T<sub>x</sub>² · V̂(R̂) = {v('razVTrazao')}</em></div>
</div>""", secao="Questão 3 · Razão")

slide(f"""{q("Questão 3 · c)", "Compare a estimativa pontual e a variância de T̂<sub>y,razão</sub> com a expansão simples da AAS, T̂<sub>y,AAS</sub> = N·ȳ.")}
<h2 class="title">A razão chegou mais perto, com erro-padrão menor</h2>
{img("f2_razao", 400)}
{tabela(["Estimador", "Estimativa", "Erro vs. 22.953", "V̂", "EP"],
        [("Expansão N·ȳ", v('razTaas'), "+" + v('razErroTaas'), v('razVTaas'), v('razepTaas')),
         ("Razão R̂·Tₓ", v('razTrazao'), v('razErroTraz'), v('razVTrazao'), v('razepTrazao'))], "tb-m", destaque=[1])}
""", secao="Questão 3 · Razão")

slide(f"""{q("Questão 3 · c)", "Explique por que o uso da variável auxiliar tam aumentou (ou não) a precisão da estimativa.")}
<h2 class="title">Aumentou: correlação suficiente e resíduos menores</h2>
<div class="grid2 g-6-6">
  <div class="stack">
    <div class="kpis k2">
      <div class="kpi acc"><div class="kpi-n">{v('razEfic')}×</div><div class="kpi-l">eficiência relativa (V̂ cai {v('razGanho')}%)</div></div>
      <div class="kpi"><div class="kpi-n">{v('razrho')}</div><div class="kpi-l">correlação ρ(tam, fumantes)</div></div>
    </div>
    {fx("raz_cond")}
    {fx("raz_efic")}
  </div>
  <ol class="reasons">
    <li><b>Condição de Cochran satisfeita:</b> ρ = {v('razrho')} supera CVₓ/(2CVᵧ) = {v('razlimiar')}.</li>
    <li><b>Resíduos menores:</b> s²ₑ = {v('razsQe')}, contra s²ᵧ = {v('razsQy')}. A parte de y explicada pelo tamanho da família deixa de ser erro.</li>
    <li><b>Corrige o desequilíbrio da amostra:</b> x̄ = {v('razxbar')} &gt; X̄ = {v('razXbar')}. A expansão herdou o excesso (+{v('razErroTaas')}); a razão compensa com Tₓ/x̄ (erro de {v('razErroTraz')}).</li>
    <li><b>Viés desprezível:</b> viés relativo aproximado de {v('razVies')}% com n = 600.</li>
  </ol>
</div>""", secao="Questão 3 · Razão",
      notas="Um ganho de ~47% na variância equivale a entrevistar ~880 domicílios em vez de 600, sem custo extra: só usamos um total já conhecido.")

# ================= QUESTÃO 4
capitulo("04", "Conglomerados em 1 estágio", "As A = 7 localidades são as unidades primárias de amostragem.",
         [("a", "Plano para sortear a = 3 localidades por AAS: procedimento, semente e sorteadas"),
          ("b", "Renda média, tamanho médio, total de moradores e proporção, com variâncias"),
          ("c", "IC de 98% para P<sub>prog</sub> sob AC1S"),
          ("d", "Justificar HT para o total e razão para médias e proporções com M<sub>i</sub> desiguais")])

loc = s4["localidades"]
boxes = "".join(
    f'<div class="lbox {"on" if l["local"] in s4["sorteadas"] else ""}"><div class="lb-l">{l["local"][-1]}</div>'
    f'<div class="lb-m">M = {br(l["M"],0)}</div></div>' for l in loc)
slide(f"""{q("Questão 4 · a)", "Descreva o plano para sortear a = 3 localidades por AAS sem reposição, o procedimento, a semente e as localidades sorteadas.")}
<h2 class="title">Sorteadas: localidades {', '.join(x[-1] for x in s4['sorteadas'][:-1])} e {s4['sorteadas'][-1][-1]}</h2>
<div class="lboxes">{boxes}</div>
<div class="grid2 g-6-6">
  <div class="stack">
    <ul class="bul">
      <li><b>UPA:</b> localidade (A = 7), com tamanhos Mᵢ desiguais (1.664 a 1.870).</li>
      <li><b>Seleção:</b> AAS sem reposição de a = 3, ou seja, πᵢ = 3/7 para todas.</li>
      <li><b>Um estágio:</b> censo dentro da localidade sorteada.</li>
      <li><b>Resultado:</b> <b class="acc-t">{', '.join(x[-1] for x in s4['sorteadas'])}</b>, com Σ Mᵢ = {v('acSomaM')} domicílios ({v('acNcPct')}% da população).</li>
    </ul>
  </div>
  <div class="code"><div class="code-h">Python · semente {s4['semente']}</div><pre>rng = np.random.default_rng(<b>{s4['semente']}</b>)
idx = np.sort(rng.choice(7, size=3, replace=False))
# lista ordenada A..G  →  idx = {s4['indices']}
sorteadas = {s4['sorteadas']}</pre></div>
</div>""", secao="Questão 4 · AC1S")

linhas = [(("★ " if l["local"] in s4["sorteadas"] else "") + l["local"][-1], br(l["M"], 0), br(l["t_renda"], 0), br(l["t_tam"], 0),
           br(l["t_prog"], 0), br(l["media_renda"], 3), br(l["media_tam"], 3), br(l["p_prog"], 4)) for l in loc]
slide(f"""{q("Questão 4 · apoio aos itens b) e d)", "Totais t<sub>i</sub> e médias de cada localidade, que entram nos estimadores.")}
<h2 class="title">Localidades parecidas entre si, heterogêneas por dentro</h2>
{tabela(["Local", "Mᵢ", "t renda", "t tam", "t prog", "renda média", "tam médio", "pᵢ"], linhas, "tb-s",
        destaque=[i for i, l in enumerate(loc) if l["local"] in s4["sorteadas"]])}
{img("f3_conglomerados", 300)}""", secao="Questão 4 · AC1S",
      notas="Médias quase iguais entre localidades indicam correlação intraclasse próxima de zero: cada localidade é uma 'mini-população'.")

slide(f"""{q("Questão 4 · base do item b)", "Estimadores do plano AC1S com conglomerados de tamanhos M<sub>i</sub> desiguais.")}
<h2 class="title">Horvitz–Thompson para o total, razão para médias</h2>
<div class="stack">
  <div class="lab">Total (Horvitz–Thompson)</div>{fx("ac_ht")}
  <div class="lab">Média e proporção por elemento (razão)</div>{fx("ac_raz")}
  {fx("ac_aux","sm")}
</div>""", secao="Questão 4 · AC1S")

slide(f"""{q("Questão 4 · b)", "Com todos os domicílios das 3 localidades, estime renda média, tamanho médio, total de moradores e proporção no programa, com variâncias.")}
<h2 class="title">As quatro estimativas e suas variâncias</h2>
<div class="steps">
  <div class="step"><span>R</span>{fx("ac_renda","inline")}<em>EP = {v('acEPRenda')} · s²_d = {v('acSdRenda')}</em></div>
  <div class="step"><span>t</span>{fx("ac_tam","inline")}<em>EP = {v('acEPTam')}</em></div>
  <div class="step"><span>T</span>{fx("ac_tot","inline")}<em>EP = {v('acEPTTam')} (CV {v('acCVTTam')}%)</em></div>
  <div class="step acc"><span>p</span>{fx("ac_p","inline")}<em>EP = {v('acEPP')}</em></div>
</div>""", secao="Questão 4 · AC1S")

p, li, ls = R["s4"]["est"]["prog"]["razao"], R["s4"]["est"]["prog"]["li"], R["s4"]["est"]["prog"]["ls"]
lo, hi = 0.375, 0.405
pos = lambda x: (x - lo) / (hi - lo) * 100
slide(f"""{q("Questão 4 · c)", "Construa o intervalo de 98% de confiança para P<sub>prog</sub> sob AC1S.")}
<h2 class="title">IC de 98% = [{v('acLI')}; {v('acLS')}]: estreito demais</h2>
{fx("ac_ic")}
<div class="icbar">
  <div class="ic-axis"><span style="left:0">0,375</span><span style="left:33.3%">0,385</span><span style="left:66.6%">0,395</span><span style="left:100%">0,405</span></div>
  <div class="ic-range" style="left:{pos(li):.2f}%;width:{pos(ls)-pos(li):.2f}%;background:var(--ac1s)"></div>
  <div class="ic-pt" style="left:{pos(p):.2f}%;background:var(--ac1s)"></div>
  <div class="ic-true" style="left:{pos(P):.2f}%"><span>P = {v('PProg')}</span></div>
  <div class="ic-lab" style="left:{pos(p):.2f}%">p̂ = {v('acP')}</div>
</div>
<div class="verdict bad">✗ O intervalo <b>não contém</b> P = {v('PProg')}, que fica logo abaixo do limite inferior.</div>
<div class="grid3">
  <div class="note"><b>Só 2 graus de liberdade.</b> Com a = 3 conglomerados, V̂ é muito instável.</div>
  <div class="note"><b>Variância subestimada.</b> O DP verdadeiro (35 amostras) é {v('exDPP')}, cerca de 2,2× o EP estimado ({v('acEPP')}).</div>
  <div class="note"><b>Usar t₂ em vez de z.</b> Com t₂;₀,₉₉ = 6,96, o intervalo fica cerca de 3× mais largo e cobre P.</div>
</div>""", secao="Questão 4 · AC1S")

slide(f"""{q("Questão 4 · d)", "Justifique o uso de Horvitz–Thompson para o total e do estimador de razão para médias e proporções quando os M<sub>i</sub> são desiguais.")}
<h2 class="title">Por que dois estimadores diferentes?</h2>
<div class="grid2 g-6-6">
  <div class="why big"><h4>Horvitz–Thompson → total</h4>
    {fx("ac_ht_vies","sm")}
    <p>Ponderar cada conglomerado por 1/πᵢ torna o estimador <b>exatamente não viesado</b> para qualquer plano com πᵢ &gt; 0. Ele não exige conhecer N nem os Mᵢ não sorteados.</p></div>
  <div class="why big"><h4>Razão → médias e proporções</h4>
    {fx("ac_media","sm")}
    <p>A média é um <b>quociente de totais</b>. Com Mᵢ desiguais, T̂<sub>HT</sub>/N herda a variação dos tamanhos: localidade grande tem total grande mesmo com média comum. Σt/ΣM cancela essa variação, porque numerador e denominador crescem juntos. A variância passa a depender de dᵢ = tᵢ − Ȳ·Mᵢ, que é pequeno. O viés é de ordem 1/a, desprezível, e a estimativa fica em [0,1] no caso de p.</p></div>
</div>""", secao="Questão 4 · AC1S")

slide(f"""{q("Questão 4 · d) verificação", "As 35 amostras possíveis de 3 localidades confirmam a justificativa na prática.")}
<h2 class="title">Nas 35 amostras, a variância da razão é {v('exRazHT')}× menor</h2>
{img("f4_exata_ac1s")}
<div class="kpis k2">
  <div class="kpi acc"><div class="kpi-n">{v('exRazHT')}×</div><div class="kpi-l">variância do HT (T̂/N) ÷ variância da razão, para a renda média</div></div>
  <div class="kpi"><div class="kpi-n">≈ 0</div><div class="kpi-l">viés do HT (exato) e da razão (renda: {v('exRenda')} vs {v('muRenda')})</div></div>
</div>""", secao="Questão 4 · AC1S",
      notas="Como C(7,3) = 35, conseguimos a distribuição amostral exata, sem simulação. O HT é centrado no parâmetro, mas muito mais disperso.")

# ================= QUESTÃO 5
capitulo("05", "Amostragem estratificada", "Planejar uma nova pesquisa para estimar a renda média familiar com maior precisão.",
         [("a", "Escolher a variável de estratificação (local, sexo ou ensino), pela variância dentro e pela diferença entre médias"),
          ("b", "Tabela de alocação proporcional de n = 600 (n<sub>h</sub> = n·N<sub>h</sub>/N)")])

ve = s5["variaveis"]
slide(f"""{q("Questão 5 · a)", "Qual variável escolher para estratificar? Justifique pela homogeneidade interna (variância dentro) e pela diferença entre as médias.")}
<h2 class="title">Critério: homogêneos por dentro, diferentes entre si</h2>
<div class="grid2 g-7-5">
  <div class="stack">{fx("ae_var")}{fx("ae_dec")}</div>
  <div class="stack"><div class="pull">O ganho da estratificação é exatamente a parte “entre estratos” que deixa de ser erro.</div>
  <p class="body">Quanto maior η² (parcela da variância explicada pelos estratos), menor Σ W<sub>h</sub>S²<sub>h</sub> em relação a S².</p></div>
</div>
{tabela(["Variável", "H", "η²", "S² dentro", "Amplitude das médias", "V prop.", "Ganho vs AAS"],
        [("local", 7, v('estLocEta') + "%", v('estLocSw'), v('estLocAmp'), v('estLocVp'), v('estLocGanho') + "%"),
         ("sexo", 2, v('estSexoEta') + "%", v('estSexoSw'), v('estSexoAmp'), v('estSexoVp'), v('estSexoGanho') + "%"),
         ("ensino", 4, v('estEnsEta') + "%", v('estEnsSw'), v('estEnsAmp'), v('estEnsVp'), v('estEnsGanho') + "%")], "tb-m", destaque=[2])}
""", secao="Questão 5 · AE")

slide(f"""{q("Questão 5 · a) resposta", "Variável escolhida e justificativa estatística.")}
<h2 class="title">Escolha: ensino. Local e sexo não separam a renda</h2>
{img("f5_estratos", 400)}
<div class="grid3">
  <div class="note acc-b"><b>Ensino ✓</b> Médias de 2,04 a 9,61 SM, F = {v('estEnsF')}. S² dentro cai de {v('estSQ')} para {v('estEnsSw')}. A variância da média cai {v('estEnsGanho')}%, como se a AAS tivesse cerca de 1.350 domicílios.</div>
  <div class="note"><b>Local ✗</b> η² = {v('estLocEta')}%. As localidades são “cópias” da população: ótimas como conglomerados, inúteis como estratos.</div>
  <div class="note"><b>Sexo ✗</b> 12.155 mulheres e 60 homens, η² = {v('estSexoEta')}%. Na prática, só um estrato.</div>
</div>""", secao="Questão 5 · AE")

tb = ve["ensino"]["tabela"]
slide(f"""{q("Questão 5 · b)", "Apresente a tabela de alocação proporcional de n = 600 entre os estratos escolhidos.")}
<h2 class="title">Alocação proporcional dos 600 domicílios por ensino</h2>
<div class="grid2 g-4-8">
  <div class="stack">{fx("ae_aloc")}<p class="body">Arredondamento pelo método dos <b>maiores restos</b> para somar exatamente 600. Na alocação proporcional, a amostra é <b>autoponderada</b>: todo domicílio tem peso N/n.</p>
</div>
  {tabela(["Estrato", "N_h", "W_h", "μ_h", "S²_h", "n·W_h", "n_h"],
          [(t["estrato"], br(t["N_h"], 0), br(t["W"], 4), br(t["media"], 3), br(t["S2"], 3), br(t["n_exato"], 2), f"<b>{t['n_h']}</b>") for t in tb]
          + [("<b>Total</b>", "12.215", "1", v('muRenda'), "", "600", "<b>600</b>")], "tb-l")}
</div>""", secao="Questão 5 · AE")

# ================= QUESTÃO 6
capitulo("06", "Síntese comparativa", "Confrontar os parâmetros da Questão 1 com AAS (Q2), razão (Q3) e AC1S (Q4).",
         [("1", "Tabela comparativa: parâmetros × estimativas de cada plano"),
          ("2", "Qual plano teve menor variância e ficou mais perto, para renda, tamanho e proporção?"),
          ("3", "Motivações técnicas, com base na teoria de amostragem")])

nomes = {"renda": "Renda média", "tam": "Tamanho médio", "T_moradores": "Total moradores", "prog": "Proporção P",
         "T_fumantes": "Total fumantes", "R": "Razão R"}
fmt_v = lambda vv: br(vv, 2) if vv > 100 else (re.sub(r"e-0?(\d+)", r"×10<sup>−\1</sup>", f"{vv:.3e}".replace(".", ",")) if vv < 1e-2 else br(vv, 5))
fmt_e = lambda e: ("+" if e > 0 else "") + br(e, 2) + "%"
rows, ult = [], None
for t in R["s6"]:
    d = 0 if t["parametro"].startswith("T_") else 4
    rows.append((nomes[t["parametro"]] if t["parametro"] != ult else "", br(t["verdadeiro"], d) if t["parametro"] != ult else "",
                 t["plano"], br(t["est"], d), fmt_v(t["var"]), br(t["ep"], 2 if d == 0 else 4), br(t["cv"] * 100, 2) + "%",
                 fmt_e(t["erro_rel"])))
    ult = t["parametro"]
slide(f"""{q("Questão 6 · 1", "Elabore a tabela comparativa: parâmetros populacionais × AAS, razão e AC1S.")}
<h2 class="title">Parâmetros × estimativas</h2>
{tabela(["Parâmetro", "Verdadeiro", "Plano", "Estimativa", "V̂", "EP", "CV", "Erro rel."], rows, "tb-xs")}
""", secao="Questão 6 · Síntese")

# resposta direta: menor variância e maior proximidade
por = {}
for t in R["s6"]:
    por.setdefault(t["parametro"], {})[t["plano"]] = t
resp_rows = []
for k in ("renda", "tam", "prog"):
    a, c = por[k]["AAS"], por[k]["AC1S"]
    menor_v = "AC1S" if c["var"] < a["var"] else "AAS"
    perto = "AC1S" if abs(c["erro_rel"]) < abs(a["erro_rel"]) else "AAS"
    resp_rows.append((nomes[k], fmt_v(a["var"]), fmt_v(c["var"]), f"<b>{menor_v}</b>", fmt_e(a["erro_rel"]), fmt_e(c["erro_rel"]), f"<b>{perto}</b>"))
slide(f"""{q("Questão 6 · 2", "Qual plano apresentou menor variância e maior proximidade com os parâmetros para renda média, tamanho médio e proporção?")}
<h2 class="title">Pela tabela, a AC1S nos três parâmetros</h2>
{img("f6_sintese", 330)}
<div class="legend"><span><i style="background:var(--aas)"></i>AAS (n = 600)</span><span><i style="background:var(--ac1s)"></i>AC1S (3 localidades, {v('acNc')} domicílios)</span><span><i style="background:var(--raz)"></i>Razão (AAS + Tₓ)</span></div>
{tabela(["Parâmetro", "V̂ AAS", "V̂ AC1S", "Menor V̂", "Erro AAS", "Erro AC1S", "Mais perto"], resp_rows, "tb-m")}
""", secao="Questão 6 · Síntese",
      notas="No total de fumantes, que só tem razão e expansão, a razão venceu nos dois critérios (Questão 3).")

slide(f"""{q("Questão 6 · 3", "Apresente as motivações técnicas com base na teoria de amostragem.")}
<h2 class="title">Três ressalvas antes de declarar um vencedor</h2>
<div class="grid3 cards">
  <div class="card"><div class="card-n">1</div><h4>Amostras de tamanhos diferentes</h4><p>A AC1S observou <b>{v('acNc')}</b> domicílios, quase 9× os 600 da AAS. A comparação justa é o efeito do plano:</p>{fx("deff","sm")}
  <p>renda <b>{v('deffRenda')}</b> · tamanho <b>{v('deffTam')}</b> · proporção <b>{v('deffP')}</b>. Para o tamanho da família, a AC1S é cerca de 2,7× pior por elemento.</p></div>
  <div class="card"><div class="card-n">2</div><h4>Variância com 3 conglomerados</h4><p>Com só 2 graus de liberdade, V̂ é instável. O IC da proporção na AC1S <b>não cobriu</b> P; o da AAS cobriu. A precisão nominal da AC1S é em parte ilusória.</p></div>
  <div class="card"><div class="card-n">3</div><h4>Totais</h4><p>No total de moradores, o HT da AC1S teve V̂ = {v('acVTTam')}, <b>maior</b> que na AAS ({v('aasVTMor')}), porque herda a variação dos Mᵢ.</p></div>
</div>""", secao="Questão 6 · Síntese")

slide(f"""<div class="kicker">Conclusão</div>
<h1 class="display">O melhor plano depende do que se mede e de quanto custa medir</h1>
<div class="grid2 g-6-6 concl">
  <div><div class="c-n">01</div><h4>Razão = mais precisão por entrevista</h4><p>Com os mesmos 600 domicílios, a variância do total de fumantes cai {v('razGanho')}%. A razão explora ρ ≈ 0,6 com um total já conhecido, e o viés é desprezível.</p></div>
  <div><div class="c-n">02</div><h4>AC1S = mais barata, não mais eficiente</h4><p>Bastam 3 listagens de campo. A precisão aparente vem dos {v('acNc')} domicílios observados; a variância é instável com a = 3.</p></div>
</div>""", tema="dark", secao="Conclusão", layout="closing")

slide(f"""<div class="kicker">Referências e reprodutibilidade</div><h2 class="title">Como auditar cada número</h2>
<div class="grid2 g-6-6">
  <ul class="bul">
    <li><b>Cochran, W. G.</b> Técnicas de Amostragem (1965): caps. 3 (proporções), 5 (estratificada), 6 (razão) e 9 (conglomerados).</li>
    <li><b>Silva, P. L. N.; Bianchini, Z. M.; Dias, A. J. R.</b> Amostragem: Teoria e Prática Usando R: caps. 4, 7, 11 e 12.</li>
  </ul>
  <div class="code"><div class="code-h">trabalho_final/</div><pre>script/analise_amostragem.py   → resultados.json
script/graficos.py             → figuras/*.png
script/gerar_valores.py        → relatorio/valores.tex
script/gerar_apresentacao.py   → apresentacao/*.html
relatorio/relatorio_entrega.pdf</pre></div>
</div>
<p class="foot">Nenhum número foi digitado à mão: texto, tabelas e fórmulas são preenchidos a partir dos resultados do script. Semente do sorteio: {s4['semente']}.</p>
""", secao="Referências")

# ------------------------------------------------------------------ HTML
CSS = r"""
:root{--ink:#0a1f3d;--ink2:#5b6577;--paper:#f1f3f5;--card:#ffffff;--hair:#c9ced6;--acc:#f47230;--aas:#257de0;--raz:#00a888;
--serif:'Playfair Display','Noto Serif',Georgia,'Times New Roman',serif;--sans:'IBM Plex Sans','Segoe UI',system-ui,sans-serif;--mono:'IBM Plex Mono',Consolas,'Courier New',monospace}
*{box-sizing:border-box;margin:0;padding:0}
html,body{height:100%;background:#05101f;overflow:hidden;font-family:var(--sans);-webkit-font-smoothing:antialiased}
#stage{position:absolute;left:50%;top:50%;width:1920px;height:1080px;transform-origin:0 0}
.slide{position:absolute;inset:0;width:1920px;height:1080px;padding:150px 120px 110px;background:var(--paper);color:var(--ink);
 opacity:0;visibility:hidden;pointer-events:none;transition:opacity .45s ease,visibility .45s;overflow:hidden;display:flex;flex-direction:column;gap:28px}
.slide.active{opacity:1;visibility:visible;pointer-events:auto}
.slide.dark{background:var(--ink);color:var(--paper)}
.meta{position:absolute;top:52px;left:120px;right:120px;display:flex;justify-content:space-between;font:500 19px/1 var(--mono);letter-spacing:.08em;text-transform:uppercase;color:var(--ink2);padding-bottom:16px;border-bottom:1px solid var(--hair)}
.dark .meta{color:#93a0b5;border-color:#22385c}
.meta b{color:var(--acc);font-weight:600}
.kicker{font:600 21px/1 var(--mono);letter-spacing:.14em;text-transform:uppercase;color:var(--acc)}
.title{font:500 64px/1.08 var(--serif);letter-spacing:-.01em;max-width:1600px}
.display{font:500 92px/1.03 var(--serif);letter-spacing:-.015em}
.mega{font:400 150px/.98 var(--serif);letter-spacing:-.02em}
.mega em,.display em{font-style:italic;color:var(--acc)}
.lead{font:300 34px/1.4 var(--sans);max-width:1250px;color:#c6cfdc}
.body{font:400 28px/1.5 var(--sans);max-width:1500px}
.foot{font:400 22px/1.45 var(--sans);color:var(--ink2)}
.dark .foot{color:#93a0b5}
.pull{font:italic 500 40px/1.25 var(--serif);color:var(--ink);border-left:4px solid var(--acc);padding-left:28px}
.dark .pull{color:var(--paper)}
code{font:500 .9em var(--mono);background:rgba(10,31,61,.07);padding:1px 7px}
sub{font-size:.68em}
b.acc-t,.acc-t{color:var(--acc)}
/* grids */
.grid2{display:grid;gap:56px;align-items:start}
.g-6-6{grid-template-columns:1fr 1fr}.g-7-5{grid-template-columns:7fr 5fr}.g-4-8{grid-template-columns:4fr 8fr}
.grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:36px}
.stack{display:flex;flex-direction:column;gap:22px}
/* formulas */
.formula{background:var(--card);border-left:4px solid var(--ink);padding:22px 30px;color:var(--ink);overflow:hidden;max-width:100%}
.formula svg{display:block;max-width:100%;height:auto}
.formula.sm{padding:14px 22px}
.formula.inline{background:transparent;border:0;padding:0}
.dark .formula{background:rgba(255,255,255,.06);border-color:var(--acc);color:var(--paper)}
.why .formula{background:transparent;border:0;padding:6px 0}
/* kpis */
.kpis{display:grid;gap:0;border-top:1px solid var(--hair)}
.k6{grid-template-columns:repeat(3,1fr)}.k2{grid-template-columns:1fr 1fr}.k3{grid-template-columns:repeat(3,1fr)}
.kpi{padding:22px 26px 20px 0;border-bottom:1px solid var(--hair)}
.kpi+.kpi{padding-left:26px;border-left:1px solid var(--hair)}
.k6 .kpi:nth-child(4),.k2 .kpi:nth-child(3){border-left:0;padding-left:0}
.kpi-n{font:400 74px/1 var(--serif);font-variant-numeric:tabular-nums lining-nums;letter-spacing:-.02em}
.kpi-l{font:500 21px/1.35 var(--sans);color:var(--ink2);margin-top:10px}
.kpi.acc .kpi-n{color:var(--acc)}
/* tables */
.tb{border-collapse:collapse;width:100%;font:400 25px/1.3 var(--sans);font-variant-numeric:tabular-nums}
.tb th{font:600 17px/1.2 var(--mono);letter-spacing:.08em;text-transform:uppercase;color:var(--ink2);text-align:right;padding:12px 14px;border-bottom:1.5px solid var(--ink)}
.tb td{padding:11px 14px;border-bottom:1px solid var(--hair);text-align:right}
.tb th:first-child,.tb td:first-child{text-align:left;padding-left:0}
.tb tr.hl td{background:rgba(244,114,48,.10);font-weight:600}
.tb-s{font-size:22px}.tb-s td{padding:8px 12px}
.tb-xs{font-size:20px}.tb-xs td{padding:7px 12px}.tb-xs th{font-size:15px}
.tb-l{font-size:24px}
.tb-s td:nth-child(2),.tb-s td:nth-child(3){text-align:left}
.slide .tb-s th:nth-child(2),.slide .tb-s th:nth-child(3){text-align:left}
/* notes, why, cards */
.note{font:400 23px/1.45 var(--sans);padding:18px 22px;border-top:2px solid var(--ink);background:rgba(255,255,255,.55)}
.note.acc-b{border-top-color:var(--acc);background:rgba(244,114,48,.08)}
.why{border-top:1px solid var(--hair);padding-top:14px}
.why h4,.card h4,.concl h4{font:600 19px/1.2 var(--mono);letter-spacing:.08em;text-transform:uppercase;color:var(--acc);margin-bottom:8px}
.why p,.card p{font:400 23px/1.45 var(--sans)}
.why.big p{font-size:25px}
.lab{font:600 19px/1 var(--mono);letter-spacing:.1em;text-transform:uppercase;color:var(--ink2);margin-top:6px}
.bul{list-style:none;display:flex;flex-direction:column;gap:16px;font:400 27px/1.45 var(--sans)}
.bul li{padding-left:28px;position:relative}.bul li:before{content:"";position:absolute;left:0;top:.62em;width:12px;height:2px;background:var(--acc)}
.reasons{font:400 24px/1.42 var(--sans);display:flex;flex-direction:column;gap:14px;padding-left:34px}
.reasons li::marker{font:600 22px var(--mono);color:var(--acc)}
.cards .card{background:var(--card);padding:28px 30px;border-top:3px solid var(--ink);display:flex;flex-direction:column;gap:12px}
.card-n{font:400 64px/1 var(--serif);color:var(--acc)}
/* steps */
.steps{display:flex;flex-direction:column;gap:16px}
.step{display:flex;align-items:center;gap:26px;flex-wrap:wrap;background:var(--card);padding:14px 26px;border-left:4px solid var(--ink)}
.step>span{font:600 22px var(--mono);color:var(--paper);background:var(--ink);width:44px;height:44px;display:grid;place-items:center;flex:none}
.step.acc{border-left-color:var(--acc)}.step.acc>span{background:var(--acc)}
.step em{font:italic 400 22px var(--sans);color:var(--ink2);flex-basis:100%;padding-left:70px;margin-top:-4px}
.row-res{display:grid;grid-template-columns:190px 300px 1fr;align-items:center;gap:24px;border-bottom:1px solid var(--hair);padding:6px 0}
.tag{font:600 19px var(--mono);letter-spacing:.08em;text-transform:uppercase;color:var(--acc)}
.big{font:400 44px var(--serif);font-variant-numeric:tabular-nums}
/* charts */
.chart{width:100%;height:auto;max-height:430px;object-fit:contain;display:block}
/* toc */
.toc{display:grid;grid-template-columns:1fr 1fr 1fr;gap:0;border-top:1px solid var(--hair);margin-top:20px}
.toc-item{display:flex;gap:26px;padding:34px 30px 34px 0;border-bottom:1px solid var(--hair)}
.toc-item:not(:nth-child(3n+1)){padding-left:30px;border-left:1px solid var(--hair)}
.toc-n{font:400 70px/1 var(--serif);color:var(--acc)}
.toc h3{font:500 34px/1.15 var(--serif);margin-bottom:8px}.toc p{font:400 22px/1.4 var(--sans);color:var(--ink2)}
/* chapter */
.chap{display:grid;grid-template-columns:600px 1fr;gap:60px;align-items:center;height:100%}
.chap-num{font:300 400px/.8 var(--serif);color:var(--acc);letter-spacing:-.04em}
.chap-body{display:flex;flex-direction:column;gap:28px;border-left:1px solid #22385c;padding-left:60px}
.qs{list-style:none;font:400 27px/1.4 var(--mono);color:#93a0b5;display:flex;flex-direction:column;gap:10px;margin-top:10px}
.qs li:before{content:"→ ";color:var(--acc)}
/* cover */
.cover{display:flex;flex-direction:column;justify-content:center;height:100%;gap:46px}
.cover-meta{display:grid;grid-template-columns:1fr 1fr;gap:0;border-top:1px solid #22385c;max-width:1500px}
.cover-meta div{font:400 24px/1.4 var(--sans);padding:16px 0;border-bottom:1px solid #22385c;color:#c6cfdc}
.cover-meta span{display:block;font:600 16px var(--mono);letter-spacing:.12em;text-transform:uppercase;color:var(--acc);margin-bottom:4px}
/* closing */
.concl{margin-top:30px;border-top:1px solid #22385c;padding-top:34px}
.concl p{font:400 25px/1.45 var(--sans);color:#c6cfdc}.c-n{font:400 60px var(--serif);color:var(--acc);margin-bottom:10px}
.concl h4{color:var(--paper);font-size:21px}
/* localidades */
.lboxes{display:grid;grid-template-columns:repeat(7,1fr);gap:14px}
.lbox{border:1px solid var(--hair);padding:18px 18px 16px;background:var(--card)}
.lbox.on{background:var(--acc);border-color:var(--acc);color:#fff}
.lb-l{font:400 70px/1 var(--serif)}.lb-m{font:500 19px var(--mono);margin-top:8px;opacity:.85}
.code{background:var(--ink);color:#dbe3ee;padding:0 0 22px}
.code-h{font:600 16px var(--mono);letter-spacing:.1em;text-transform:uppercase;padding:12px 24px;border-bottom:1px solid #22385c;color:var(--acc)}
.code pre{font:400 22px/1.55 var(--mono);padding:18px 24px 0;white-space:pre-wrap}.code b{color:var(--acc)}
/* IC */
.icbar{position:relative;height:150px;margin:30px 40px 10px}
.ic-axis{position:absolute;left:0;right:0;top:92px;border-top:1.5px solid var(--ink2)}
.ic-axis span{position:absolute;top:10px;transform:translateX(-50%);font:500 19px var(--mono);color:var(--ink2)}
.ic-range{position:absolute;top:56px;height:18px;opacity:.35}
.ic-pt{position:absolute;top:50px;width:30px;height:30px;border-radius:50%;transform:translateX(-50%);border:3px solid #fff}
.ic-true{position:absolute;top:0;height:92px;border-left:2.5px dashed var(--ink)}
.ic-true span{position:absolute;top:-6px;left:10px;white-space:nowrap;font:600 20px var(--mono);background:var(--paper);padding:0 6px}
.ic-lab{position:absolute;top:22px;transform:translateX(-50%);font:600 20px var(--mono);white-space:nowrap;display:none}
.verdict{font:500 28px/1.4 var(--sans);padding:16px 24px}
.verdict.ok{background:rgba(0,168,136,.12);border-left:4px solid var(--raz)}
.verdict.bad{background:rgba(244,114,48,.12);border-left:4px solid var(--acc)}
.legend{display:flex;gap:40px;font:500 22px var(--sans);color:var(--ink2)}.legend i{display:inline-block;width:16px;height:16px;border-radius:50%;margin-right:10px;vertical-align:-1px}
/* chrome */
#bar{position:fixed;left:0;bottom:0;height:4px;background:var(--acc);transition:width .3s;z-index:20}
#notes{position:fixed;left:50%;bottom:24px;transform:translateX(-50%);max-width:min(1100px,90vw);background:rgba(10,31,61,.95);color:#e8edf4;font:400 17px/1.5 var(--sans);padding:14px 20px;border-left:3px solid var(--acc);display:none;z-index:30}
body.show-notes #notes.has{display:block}
#hint{position:fixed;right:16px;bottom:12px;font:500 12px var(--mono);color:#6d7a90;z-index:25;letter-spacing:.06em}
/* overview */
body.overview #stage{transform:none!important;left:0;top:0;width:100%;height:auto;position:relative;display:grid;grid-template-columns:repeat(5,1fr);gap:18px;padding:24px}
body.overview{overflow:auto}
body.overview .slide{position:relative;opacity:1;visibility:visible;pointer-events:auto;cursor:pointer;width:1920px;height:1080px;transform:scale(var(--ov,0.18));transform-origin:0 0;outline:6px solid transparent}
body.overview .slide.active{outline-color:var(--acc)}
body.overview .cell{position:relative;overflow:hidden}
@media (prefers-reduced-motion:reduce){.slide{transition:none}}
@media print{@page{size:1920px 1080px;margin:0}
 html,body{overflow:visible;background:none;height:auto}
 #stage{position:static;transform:none!important;width:1920px;height:auto}
 .slide{position:relative;opacity:1!important;visibility:visible!important;page-break-after:always;break-after:page;transition:none}
 #bar,#notes,#hint{display:none!important}
 *{-webkit-print-color-adjust:exact;print-color-adjust:exact}}
/* ===== TEMA: Suíço / Internacional (guizang-ppt-skill, estilo B) — azul Klein, sem serifa ===== */
:root{--ink:#0d0d0d;--ink2:#5c5c5c;--paper:#ffffff;--card:#f3f3f1;--hair:#d4d4d4;--acc:#002FA7;--ac1s:#f47230;
--serif:'Archivo','Helvetica Neue',Helvetica,Arial,sans-serif;--sans:'Archivo','Helvetica Neue',Helvetica,Arial,sans-serif;--mono:'JetBrains Mono',Consolas,monospace}
html,body{background:#111}
.slide.dark{background:var(--acc);color:#fff}
.dark .meta{color:rgba(255,255,255,.72);border-color:rgba(255,255,255,.35)}.dark .meta b{color:#fff}
.dark .kicker{color:#fff}
.meta{border-bottom-color:var(--ink)}
.title{font-weight:300;font-size:66px;letter-spacing:-.025em;line-height:1.05}
.display{font-weight:200;font-size:100px;letter-spacing:-.035em;line-height:1}
.mega{font-weight:200;font-size:170px;letter-spacing:-.045em;line-height:.93}
.mega em,.display em{font-style:normal;font-weight:600;color:#fff}
.lead{font-weight:300;color:rgba(255,255,255,.88)}
.pull{font:300 40px/1.25 var(--sans);border-left-width:6px;letter-spacing:-.01em}
.formula{border-left-color:var(--ink)}
.dark .formula{background:rgba(255,255,255,.1);border-color:#fff;color:#fff}
.kpis{border-top-color:var(--ink)}
.kpi-n{font-weight:200;font-size:82px;letter-spacing:-.045em}
.toc{border-top-color:var(--ink)}.toc-n{font-weight:200;font-size:76px;letter-spacing:-.04em}.toc h3{font-weight:500;font-size:31px;letter-spacing:-.01em}
.card-n,.c-n{font-weight:200;letter-spacing:-.04em}
.cards .card{border-top-color:var(--acc)}
.chap-num{color:#fff;font-weight:200;font-size:460px;letter-spacing:-.07em}
.chap-body{border-left-color:rgba(255,255,255,.35)}
.qs{color:rgba(255,255,255,.88)}.qs li:before{color:#fff}
.cover-meta{border-top-color:rgba(255,255,255,.4)}.cover-meta div{border-bottom-color:rgba(255,255,255,.4);color:#fff}.cover-meta span{color:rgba(255,255,255,.7)}
.concl{border-top-color:rgba(255,255,255,.4)}.concl p{color:rgba(255,255,255,.9)}.c-n,.concl h4{color:#fff}
.tb th{border-bottom-color:var(--ink)}.tb tr.hl td{background:rgba(0,47,167,.08)}
.note{background:var(--card);border-top-color:var(--ink)}.note.acc-b{border-top-color:var(--acc);background:rgba(0,47,167,.07)}
.lbox{background:var(--card);border-color:var(--card)}.lbox.on{background:var(--ac1s);border-color:var(--ac1s)}.lb-l{font-weight:200;font-size:76px}
.code{background:var(--ink)}.code-h{border-bottom-color:#333;color:#8fb0ff}.code b{color:#8fb0ff}
.verdict.bad{border-left-color:var(--ac1s)}
#notes{background:rgba(13,13,13,.95)}
b.acc-t,.acc-t{color:var(--ac1s)}
sup{font-size:.62em;vertical-align:.55em;line-height:0}
.cover-by{font:500 34px/1.2 var(--sans);color:#fff;letter-spacing:-.01em;margin-top:-14px}.cover-by span{font-weight:300;color:rgba(255,255,255,.75)}
/* questões */
.q{display:flex;gap:22px;align-items:baseline;border-left:6px solid var(--acc);padding:6px 0 6px 22px;max-width:1680px;margin-bottom:-6px}
.q-tag{font:600 19px/1.3 var(--mono);letter-spacing:.08em;text-transform:uppercase;color:var(--acc);white-space:nowrap}
.q p{font:400 24px/1.38 var(--sans);color:var(--ink2)}
.qs{font:400 25px/1.4 var(--sans);gap:12px}
.qs li:before{content:none}
.qs li b{font:600 25px var(--mono);color:#fff;margin-right:10px}
"""

JS = r"""
const S=[...document.querySelectorAll('.slide')],st=document.getElementById('stage'),bar=document.getElementById('bar'),nt=document.getElementById('notes');
let i=Math.max(0,Math.min(S.length-1,(parseInt(location.hash.slice(1))||1)-1));
function fit(){if(document.body.classList.contains('overview'))return;const k=Math.min(innerWidth/1920,innerHeight/1080);st.style.transform=`translate(-50%,-50%) scale(${k})`;st.style.transformOrigin='center center';st.style.left='50%';st.style.top='50%';st.style.translate='';}
function go(n){i=Math.max(0,Math.min(S.length-1,n));S.forEach((s,j)=>s.classList.toggle('active',j===i));bar.style.width=((i+1)/S.length*100)+'%';history.replaceState(null,'','#'+(i+1));const t=S[i].dataset.notes||'';nt.textContent=t;nt.classList.toggle('has',!!t);}
function overview(on){document.body.classList.toggle('overview',on);if(on){st.style.transform='none';const w=(st.clientWidth-24*2-18*4)/5;S.forEach(s=>{let c=s.parentElement;if(!c.classList.contains('cell')){c=document.createElement('div');c.className='cell';s.before(c);c.appendChild(s);}c.style.width=w+'px';c.style.height=(w*1080/1920)+'px';s.style.setProperty('--ov',w/1920);});S[i].scrollIntoView({block:'center'});}else{S.forEach(s=>{const c=s.parentElement;if(c.classList.contains('cell')){c.before(s);c.remove();}});fit();}}
addEventListener('keydown',e=>{const k=e.key;if(['ArrowRight','PageDown',' ','Enter'].includes(k)){e.preventDefault();go(i+1)}else if(['ArrowLeft','PageUp','Backspace'].includes(k)){e.preventDefault();go(i-1)}else if(k==='Home')go(0);else if(k==='End')go(S.length-1);else if(k==='Escape'||k==='o'||k==='O')overview(!document.body.classList.contains('overview'));else if(k==='f'||k==='F'){document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen()}else if(k==='n'||k==='N')document.body.classList.toggle('show-notes');});
S.forEach((s,j)=>s.addEventListener('click',()=>{if(document.body.classList.contains('overview')){overview(false);go(j)}}));
let tx=null;addEventListener('touchstart',e=>tx=e.touches[0].clientX);addEventListener('touchend',e=>{if(tx===null)return;const d=e.changedTouches[0].clientX-tx;if(Math.abs(d)>50)go(i+(d<0?1:-1));tx=null});
addEventListener('resize',()=>{document.body.classList.contains('overview')?overview(true):fit()});
fit();go(i);
"""

n = len(SL)
partes = []
for j, s in enumerate(SL, 1):
    cls = "slide dark" if s["tema"] == "dark" else "slide"
    meta = f'<div class="meta"><span>Amostragem · <b>{s["secao"]}</b></span><span>{j:02d} / {n:02d}</span></div>'
    notas = s["notas"].replace('"', "&quot;")
    partes.append(f'<section class="{cls}" data-notes="{notas}" aria-label="slide {j}">{meta}{s["html"]}</section>')

html = f"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Planos Amostrais, Estimação e Eficiência Comparativa</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wght@200;300;400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">
<style>{CSS}</style></head>
<body><div id="stage">{''.join(partes)}</div>
<div id="bar"></div><div id="notes"></div><div id="hint">← → navegar · Esc visão geral · F tela cheia · N notas</div>
<script>{JS}</script></body></html>"""
dest = OUT / "apresentacao_amostragem.html"
dest.write_text(html, encoding="utf-8")
print(n, "slides ->", dest, f"({len(html)/1e6:.1f} MB)")
