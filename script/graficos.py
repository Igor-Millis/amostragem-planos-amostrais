"""Gera as figuras do relatório e da apresentação a partir de resultados.json."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

AQUI = Path(__file__).parent
OUT = AQUI.parent / "figuras"
OUT.mkdir(exist_ok=True)
R = json.loads((AQUI / "resultados.json").read_text(encoding="utf-8"))

# papéis de cor (paleta categórica validada: slots 1-3) + tintas de texto
C_AAS, C_AC, C_RAZ = "#257de0", "#f47230", "#00a888"
INK, INK2, GRID, MUTED = "#0a1f3d", "#5b6577", "#d9dde3", "#b8bfca"
Z = 2.33

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 11, "axes.edgecolor": MUTED,
    "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2, "text.color": INK,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
    "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True,
    "axes.titleweight": "bold", "axes.titlesize": 12.5, "axes.titlelocation": "left",
    "savefig.dpi": 200, "savefig.bbox": "tight", "savefig.transparent": True,
})


from matplotlib.ticker import FuncFormatter
_virg = FuncFormatter(lambda v, _: (f"{v:,.0f}".replace(",", ".") if abs(v) >= 1000 else f"{v:g}".replace(".", ",")))


def salvar(fig, nome):
    import re as _re
    fig.canvas.draw()
    for a in fig.axes:
        for eixo in (a.xaxis, a.yaxis):
            txt = [t.get_text() for t in eixo.get_ticklabels() if t.get_text()]
            if txt and all(_re.fullmatch(r"[\d.,−\-]+", t) for t in txt):
                eixo.set_major_formatter(_virg)
    fig.savefig(OUT / f"{nome}.png")
    plt.close(fig)


fmt = lambda v, d=2: f"{v:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")

s1 = R["s1"]
P = s1["P_prog"]

# 2 ─ estimador de razão ---------------------------------------------------------
s3 = R["s3"]
import pandas as pd
xl = pd.ExcelFile(AQUI / "Trabalho_Amostragem_Base_Revisada.xlsx", engine="openpyxl")
pop = pd.read_excel(xl, sheet_name=xl.sheet_names[0])
ids = pd.read_excel(xl, sheet_name=xl.sheet_names[1])["num"]
amo = pop[pop.num.isin(ids)]
cnt = amo.groupby(["tam", "fumantes"]).size().reset_index(name="k")
fig, ax = plt.subplots(1, 2, figsize=(13, 4.4), gridspec_kw=dict(width_ratios=[1.1, 1]))
a = ax[0]
a.scatter(cnt.tam, cnt.fumantes, s=cnt.k * 9, color=C_RAZ, alpha=0.75, edgecolor="white", linewidth=1.5)
xs = np.linspace(0.6, 5.4, 10)
a.plot(xs, s3["R"] * xs, color=INK, lw=2)
a.text(1.0, 4.6, f"reta ŷ = R̂·x  (R̂ = {fmt(s3['R'], 4)})", ha="left", fontsize=10.5, bbox=dict(facecolor="white", edgecolor="none", pad=1.5))
a.set_xlabel("x = tam (moradores)"); a.set_ylabel("y = fumantes")
a.set_title(f"Amostra AAS (n = 600): ρ = {fmt(s3['rho'], 3)}  ·  área ∝ nº de domicílios")
a.set_xticks(range(1, 6)); a.set_yticks(range(1, 6))
a = ax[1]
T = s1["T_fumantes"]
for i, (nome, est, ep, c) in enumerate([("Expansão AAS\nN·ȳ", s3["T_aas"], s3["ep_T_aas"], C_AAS),
                                        ("Razão\nR̂·Tx", s3["T_razao"], s3["ep_T_razao"], C_RAZ)]):
    a.plot([est - ep, est + ep], [i, i], color=c, lw=6, solid_capstyle="round", alpha=0.35)
    a.plot(est, i, "o", color=c, ms=11, mec="white", mew=2)
    a.text(est, i + 0.22, f"{fmt(est, 0)}  (EP {fmt(ep, 0)})", ha="center", fontsize=10, bbox=dict(facecolor="white", edgecolor="none", pad=1.5))
a.axvline(T, color=INK, lw=1.6, ls="--"); a.text(T, 1.55, f"T verdadeiro = {fmt(T, 0)}", ha="center", fontsize=10, bbox=dict(facecolor="white", edgecolor="none", pad=1.5))
a.set_yticks([0, 1]); a.set_yticklabels(["Expansão AAS\nN·ȳ", "Razão\nR̂·Tx"])
a.set_ylim(-0.6, 1.8); a.set_title("Total de fumantes: estimativa ± 1 EP"); from matplotlib.ticker import MaxNLocator; a.xaxis.set_major_locator(MaxNLocator(5)); a.grid(axis="y", visible=False)
fig.tight_layout(); salvar(fig, "f2_razao")

# 3 ─ conglomerados ---------------------------------------------------------------
s4 = R["s4"]
loc = pd.DataFrame(s4["localidades"])
sel = loc.local.isin(s4["sorteadas"])
fig, ax = plt.subplots(1, 3, figsize=(15, 3.8))
letras = loc.local.str[-1]
for a, col, tit, fmt_d, ref in [(ax[0], "M", "Tamanho Mᵢ (domicílios)", 0, s1["N"] / 7),
                                 (ax[1], "media_renda", "Renda média por localidade", 3, s1["mu_renda"]),
                                 (ax[2], "p_prog", "Proporção no programa", 3, P)]:
    cores = [C_AC if s else MUTED for s in sel]
    if col == "M":
        a.bar(letras, loc[col], color=cores, width=0.7)
        a.set_ylim(1500, 1960)
    else:
        a.vlines(letras, ref, loc[col], color=cores, lw=2)
        a.scatter(letras, loc[col], color=cores, s=70, zorder=3, edgecolor="white", linewidth=1.5)
    a.axhline(ref, color=INK, lw=1.3, ls="--")
    a.set_title(tit); a.grid(axis="x", visible=False)
    if col == "M":
        for xl_, v in zip(letras, loc[col]):
            a.text(xl_, v + 6, fmt(v, 0), ha="center", va="bottom", fontsize=8.5, color=INK2)
    else:
        lo, hi = a.get_ylim(); a.set_ylim(lo - (hi - lo) * 0.04, hi + (hi - lo) * 0.06)
ax[0].text(0.99, 0.98, "■ sorteada (A, B, E)", transform=ax[0].transAxes, ha="right", va="top", color=C_AC, fontsize=10)
ax[0].text(0.99, 0.88, "■ não sorteada", transform=ax[0].transAxes, ha="right", va="top", color=MUTED, fontsize=10)
fig.tight_layout(); salvar(fig, "f3_conglomerados")

# 4 ─ distribuição exata (35 amostras) -------------------------------------------
td = pd.DataFrame(s4["todas"])
fig, a = plt.subplots(1, 1, figsize=(11, 3.4))
cols = [("renda_HT", "HT: T̂/N", C_AAS), ("renda", "Razão: Σt/ΣM", C_AC)]
for i, (c, lab, cor) in enumerate(cols):
    v = td[c].to_numpy()
    jit = np.random.default_rng(1).uniform(-0.15, 0.15, len(v))
    a.scatter(v, i + jit, color=cor, s=34, alpha=0.85, edgecolor="white", linewidth=1)
    a.text(v.max(), i, f"   DP = {fmt(v.std(), 4)}", va="center", fontsize=9.5, color=INK2)
a.axvline(s1["mu_renda"], color=INK, lw=1.5, ls="--")
a.set_yticks([0, 1]); a.set_yticklabels([c[1] for c in cols]); a.set_ylim(-0.6, 1.6)
a.set_title("Renda média — as 35 amostras possíveis de 3 localidades"); a.grid(axis="y", visible=False)
lo, hi = a.get_xlim(); a.set_xlim(lo, hi + (hi - lo) * 0.15)
fig.tight_layout(); salvar(fig, "f4_exata_ac1s")

# 5 ─ estratificação ---------------------------------------------------------------
s5 = R["s5"]["variaveis"]
fig, ax = plt.subplots(1, 3, figsize=(15, 4), gridspec_kw=dict(width_ratios=[1.6, 0.8, 1.3]))
for a, v, tit in [(ax[0], "local", "local"), (ax[1], "sexo", "sexo"), (ax[2], "ensino", "ensino")]:
    tb = pd.DataFrame(s5[v]["tabela"])
    lab = tb.estrato.str.replace("Localidade", "") if v == "local" else tb.estrato
    cor = C_AC if v == "ensino" else C_AAS
    xs = np.arange(len(tb))
    a.errorbar(xs, tb.media, yerr=tb.dp, fmt="o", color=cor, ms=8, mec="white", mew=1.5, elinewidth=2, capsize=0)
    a.axhline(s1["mu_renda"], color=INK, lw=1.2, ls="--")
    a.set_xticks(xs); a.set_xticklabels(lab, fontsize=9.5)
    a.set_ylim(-0.5, 14); a.grid(axis="x", visible=False)
    a.set_title(f"{tit}   η² = {fmt(s5[v]['eta2'] * 100, 2)}%")
ax[0].set_ylabel("renda (SM): média ± 1 DP")
fig.tight_layout(); salvar(fig, "f5_estratos")

# 6 ─ síntese: estimativa ± IC98 por plano ---------------------------------------
sint = pd.DataFrame(R["s6"])
cores = {"AAS": C_AAS, "AC1S": C_AC, "AC1S (HT)": C_AC, "AAS (expansão)": C_AAS, "Razão": C_RAZ}
paineis = [("renda", "Renda média (SM)", 3), ("tam", "Tamanho médio", 3), ("prog", "Proporção P_prog", 4),
           ("T_moradores", "Total de moradores", 0), ("T_fumantes", "Total de fumantes", 0)]
fig, ax = plt.subplots(1, 5, figsize=(17, 3.4))
for a, (p_, tit, d) in zip(ax, paineis):
    sub = sint[sint.parametro == p_].reset_index(drop=True)
    for i, r in sub.iterrows():
        c = cores[r.plano]
        a.plot([r.est - r.ep, r.est + r.ep], [i, i], color=c, lw=6, alpha=0.35, solid_capstyle="round")
        a.plot(r.est, i, "o", color=c, ms=9, mec="white", mew=1.8)
    a.axvline(sub.verdadeiro[0], color=INK, lw=1.4, ls="--")
    a.set_yticks(range(len(sub))); a.set_yticklabels(sub.plano); a.set_ylim(-0.7, len(sub) - 0.3)
    a.set_title(tit, fontsize=11.5); a.grid(axis="y", visible=False)
    a.tick_params(axis="x", labelsize=8.5)
fig.tight_layout(); salvar(fig, "f6_sintese")
print("figuras ok:", sorted(p.name for p in OUT.glob("*.png")))
