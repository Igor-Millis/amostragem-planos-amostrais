"""
Trabalho Prático de Amostragem - Planos Amostrais, Estimação e Eficiência Comparativa
Script único e auditável: lê a base Excel, calcula todas as seções (1 a 6) e grava
os resultados em resultados.json (consumido pelo relatório e pela apresentação).

Uso:  python analise_amostragem.py Trabalho_Amostragem_Base_Revisada.xlsx
Referências: Cochran (1965) caps. 3, 5, 6 e 9; Silva, Bianchini & Dias caps. 4, 7, 11 e 12.
"""
import json
import sys
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

ARQ = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("Trabalho_Amostragem_Base_Revisada.xlsx")
SAIDA = Path(__file__).with_name("resultados.json")

Z98 = 2.33          # quantil normal indicado no enunciado para 98%
SEMENTE = 2026      # semente do sorteio dos conglomerados (Seção 4)
A_SORT = 3          # número de localidades sorteadas

xl = pd.ExcelFile(ARQ, engine="openpyxl")
pop = pd.read_excel(xl, sheet_name=xl.sheet_names[0])
ids = pd.read_excel(xl, sheet_name=xl.sheet_names[1])["num"]
# limpeza: algumas categorias vêm com espaço sobrando ("feminino ", "medio ")
for c in ["local", "sexo", "ensino"]:
    pop[c] = pop[c].astype(str).str.strip()

N = len(pop)
R = {}  # dicionário de resultados


def var_s(x):
    """Variância com divisor (n-1)."""
    return float(np.var(np.asarray(x, dtype=float), ddof=1))


# =====================================================================
# 1. PARÂMETROS POPULACIONAIS
# =====================================================================
mu_renda = pop.renda.mean()
mu_tam = pop.tam.mean()
T_mor = int(pop.tam.sum())
P_prog = pop.prog_alim.mean()
T_fum = int(pop.fumantes.sum())
R_fum = T_fum / T_mor

R["s1"] = dict(
    N=N, mu_renda=mu_renda, mu_tam=mu_tam, T_moradores=T_mor, P_prog=P_prog,
    N_prog=int(pop.prog_alim.sum()), T_fumantes=T_fum, R=R_fum,
    S2_renda=var_s(pop.renda), S2_tam=var_s(pop.tam), S2_fum=var_s(pop.fumantes),
    S2_prog=var_s(pop.prog_alim), sigma2_prog=P_prog * (1 - P_prog),
    desc={v: dict(media=float(pop[v].mean()), dp=float(pop[v].std()), min=int(pop[v].min()),
                  max=int(pop[v].max()), mediana=float(pop[v].median()))
          for v in ["renda", "tam", "fumantes", "prog_alim"]},
    freq_tam={int(k): int(v) for k, v in pop.tam.value_counts().sort_index().items()},
    freq_renda={int(k): int(v) for k, v in pop.renda.value_counts().sort_index().items()},
    freq_fum={int(k): int(v) for k, v in pop.fumantes.value_counts().sort_index().items()},
    n_fum_maior_tam=int((pop.fumantes > pop.tam).sum()),
)

# =====================================================================
# 2. AAS SEM REPOSIÇÃO (n = 600)
# =====================================================================
amo = pop[pop.num.isin(ids)].copy()
n = len(amo)
f = n / N
fpc = 1 - f


def aas_media(y):
    ybar = float(np.mean(y)); s2 = var_s(y)
    v = fpc * s2 / n
    return dict(est=ybar, s2=s2, var=v, ep=v ** 0.5, cv=v ** 0.5 / ybar)


r_renda = aas_media(amo.renda)
r_tam = aas_media(amo.tam)
# total = N * media
v_Ttam = N ** 2 * r_tam["var"]
r_Ttam = dict(est=N * r_tam["est"], var=v_Ttam, ep=v_Ttam ** 0.5, cv=v_Ttam ** 0.5 / (N * r_tam["est"]))
# proporção
p = float(amo.prog_alim.mean())
v_p = fpc * p * (1 - p) / (n - 1)
ep_p = v_p ** 0.5
r_p = dict(est=p, var=v_p, ep=ep_p, cv=ep_p / p, n_sim=int(amo.prog_alim.sum()),
           li=p - Z98 * ep_p, ls=p + Z98 * ep_p, contem=bool(p - Z98 * ep_p <= P_prog <= p + Z98 * ep_p))

# variâncias VERDADEIRAS do plano AAS (usando S^2 populacional)
vt = lambda S2: fpc * S2 / n
R["s2"] = dict(
    n=n, f=f, fpc=fpc, renda=r_renda, tam=r_tam, T_moradores=r_Ttam, prog=r_p,
    var_verdadeira=dict(renda=vt(R["s1"]["S2_renda"]), tam=vt(R["s1"]["S2_tam"]),
                        T_moradores=N ** 2 * vt(R["s1"]["S2_tam"]),
                        prog=fpc * N / (N - 1) * P_prog * (1 - P_prog) / n),
    amostra_desc={v: dict(media=float(amo[v].mean()), dp=float(amo[v].std())) for v in ["renda", "tam", "fumantes", "prog_alim"]},
)

# =====================================================================
# 3. ESTIMADOR DE RAZÃO (y = fumantes, x = tam)
# =====================================================================
Tx = T_mor          # total auxiliar conhecido (33.507)
Xbar = Tx / N       # média populacional de x
y = amo.fumantes.to_numpy(float); x = amo.tam.to_numpy(float)
ybar, xbar = y.mean(), x.mean()
Rhat = ybar / xbar
e = y - Rhat * x
s2e = var_s(e)
V_R = fpc / (n * Xbar ** 2) * s2e
V_R_xbar = fpc / (n * xbar ** 2) * s2e            # versão com x amostral (Silva et al.)
T_razao = Rhat * Tx
V_Traz = Tx ** 2 * V_R
T_aas = N * ybar
s2y = var_s(y); s2x = var_s(x); sxy = float(np.cov(x, y, ddof=1)[0, 1])
rho = sxy / (s2x * s2y) ** 0.5
V_Taas = N ** 2 * fpc * s2y / n
cvx = s2x ** 0.5 / xbar; cvy = s2y ** 0.5 / ybar
# decomposição: S_e^2 = S_y^2 + R^2 S_x^2 - 2 R S_xy
# valores populacionais (variância "verdadeira" aproximada)
Ypop = pop.fumantes.to_numpy(float); Xpop = pop.tam.to_numpy(float)
Epop = Ypop - R_fum * Xpop
R["s3"] = dict(
    Tx=Tx, Xbar=Xbar, ybar=ybar, xbar=xbar, R=Rhat, s2e=s2e, V_R=V_R, ep_R=V_R ** 0.5,
    V_R_xbar=V_R_xbar, T_razao=T_razao, V_T_razao=V_Traz, ep_T_razao=V_Traz ** 0.5,
    cv_T_razao=V_Traz ** 0.5 / T_razao,
    T_aas=T_aas, V_T_aas=V_Taas, ep_T_aas=V_Taas ** 0.5, cv_T_aas=V_Taas ** 0.5 / T_aas,
    s2y=s2y, s2x=s2x, sxy=sxy, rho=rho, cvx=cvx, cvy=cvy, limiar=cvx / (2 * cvy),
    efic=V_Taas / V_Traz,
    ic_R=[Rhat - Z98 * V_R ** 0.5, Rhat + Z98 * V_R ** 0.5],
    ic_Traz=[T_razao - Z98 * V_Traz ** 0.5, T_razao + Z98 * V_Traz ** 0.5],
    ic_Taas=[T_aas - Z98 * V_Taas ** 0.5, T_aas + Z98 * V_Taas ** 0.5],
    pop=dict(rho=float(np.corrcoef(Xpop, Ypop)[0, 1]), S2e=var_s(Epop),
             V_Traz_verd=Tx ** 2 * fpc / (n * Xbar ** 2) * var_s(Epop),
             V_Taas_verd=N ** 2 * fpc * var_s(Ypop) / n),
    vies_relativo_aprox=None,
)
# viés aproximado do estimador de razão (Cochran 6.31): B(R) ~ (1-f)/n * (R S_x^2 - S_xy)/X^2
Sx2p = var_s(Xpop); Sxyp = float(np.cov(Xpop, Ypop, ddof=1)[0, 1])
R["s3"]["vies_R_aprox"] = fpc / n * (R_fum * Sx2p - Sxyp) / Xbar ** 2
R["s3"]["vies_relativo_aprox"] = R["s3"]["vies_R_aprox"] / R_fum

# =====================================================================
# 4. CONGLOMERADA EM 1 ESTÁGIO (AC1S): A = 7 localidades, a = 3
# =====================================================================
loc = (pop.groupby("local")
          .agg(M=("num", "size"), t_renda=("renda", "sum"), t_tam=("tam", "sum"),
               t_prog=("prog_alim", "sum"), t_fum=("fumantes", "sum"))
          .reset_index())
loc["media_renda"] = loc.t_renda / loc.M
loc["media_tam"] = loc.t_tam / loc.M
loc["p_prog"] = loc.t_prog / loc.M
A = len(loc)
Mbar = N / A
nomes = loc.local.tolist()

rng = np.random.default_rng(SEMENTE)
idx = np.sort(rng.choice(A, size=A_SORT, replace=False))
sorteadas = [nomes[i] for i in idx]
fc = A_SORT / A


def ac1s(sel):
    s = loc.iloc[list(sel)]
    a = len(s); M = s.M.to_numpy(float)
    out = {}
    for nome, col in [("renda", "t_renda"), ("tam", "t_tam"), ("prog", "t_prog")]:
        t = s[col].to_numpy(float)
        # estimador de razão (média por elemento)
        yR = t.sum() / M.sum()
        d = t - yR * M
        v_R = (1 - fc) / (a * Mbar ** 2) * var_s(d)
        # estimador HT do total e média "não viesada" (T/N)
        T_HT = A / a * t.sum()
        v_T = A ** 2 * (1 - fc) * var_s(t) / a
        out[nome] = dict(soma_t=float(t.sum()), s2_t=var_s(t), s2_d=var_s(d), t=t.tolist(), d=d.tolist(),
                         razao=yR, v_razao=v_R, ep_razao=v_R ** 0.5,
                         T_HT=T_HT, v_T_HT=v_T, ep_T_HT=v_T ** 0.5,
                         media_HT=T_HT / N, v_media_HT=v_T / N ** 2, ep_media_HT=(v_T / N ** 2) ** 0.5,
                         T_razao=N * yR, v_T_razao=N ** 2 * v_R)
    out["M_amostra"] = float(M.sum()); out["M"] = M.tolist()
    out["N_hat_HT"] = A / a * M.sum()
    return out


ac = ac1s(idx)
pr = ac["prog"]
pr["li"] = pr["razao"] - Z98 * pr["ep_razao"]
pr["ls"] = pr["razao"] + Z98 * pr["ep_razao"]
pr["contem"] = bool(pr["li"] <= P_prog <= pr["ls"])

# distribuição amostral EXATA: todas as C(7,3) = 35 amostras possíveis
todas = []
for comb in combinations(range(A), A_SORT):
    r_ = ac1s(comb)
    todas.append(dict(locs=[nomes[i][-1] for i in comb],
                      renda=r_["renda"]["razao"], tam=r_["tam"]["razao"], prog=r_["prog"]["razao"],
                      T_tam_HT=r_["tam"]["T_HT"], T_tam_raz=r_["tam"]["T_razao"],
                      renda_HT=r_["renda"]["media_HT"]))
td = pd.DataFrame(todas)
exata = {}
for c, par in [("renda", mu_renda), ("tam", mu_tam), ("prog", P_prog), ("T_tam_HT", T_mor),
               ("T_tam_raz", T_mor), ("renda_HT", mu_renda)]:
    m = td[c].mean(); v = ((td[c] - m) ** 2).mean()
    exata[c] = dict(esperanca=m, vies=m - par, var=v, eqm=v + (m - par) ** 2)

R["s4"] = dict(A=A, a=A_SORT, semente=SEMENTE, f=fc, Mbar=Mbar, sorteadas=sorteadas,
               indices=[int(i) for i in idx],
               localidades=loc.to_dict(orient="records"), est=ac, exata=exata,
               todas=todas, n_elementos=int(loc.iloc[idx].M.sum()))

# =====================================================================
# 5. PLANEJAMENTO DA ESTRATIFICAÇÃO (renda)
# =====================================================================
S2_tot = var_s(pop.renda)
SST = float(((pop.renda - mu_renda) ** 2).sum())
estrat = {}
for v in ["local", "sexo", "ensino"]:
    g = pop.groupby(v).renda
    tab = pd.DataFrame(dict(N_h=g.size(), media=g.mean(), S2=g.var(ddof=1), dp=g.std(ddof=1)))
    if v == "ensino":
        tab = tab.loc[["fundamental", "medio", "superior", "posgraduado"]]
    tab["W"] = tab.N_h / N
    H = len(tab)
    SSW = float(((tab.N_h - 1) * tab.S2).sum())
    SSB = float((tab.N_h * (tab.media - mu_renda) ** 2).sum())
    S2w = SSW / (N - H)
    F = (SSB / (H - 1)) / S2w
    V_prop = fpc / n * float((tab.W * tab.S2).sum())
    V_aas = fpc * S2_tot / n
    # alocação proporcional (maiores restos para somar 600)
    exato = n * tab.N_h / N
    base = np.floor(exato).astype(int)
    falta = n - base.sum()
    ordem = (exato - base).sort_values(ascending=False).index[:falta]
    base.loc[ordem] += 1
    tab["n_exato"] = exato
    tab["n_h"] = base
    # alocação de Neyman (referência)
    ney = n * tab.N_h * tab.dp / (tab.N_h * tab.dp).sum()
    tab["n_neyman"] = ney
    estrat[v] = dict(tabela=tab.reset_index().rename(columns={v: "estrato"}).to_dict(orient="records"),
                     H=H, SSW=SSW, SSB=SSB, SST=SST, eta2=SSB / SST, S2w=S2w, F=F,
                     V_prop=V_prop, V_aas=V_aas, efeito_plano=V_prop / V_aas,
                     ganho_pct=(1 - V_prop / V_aas) * 100,
                     amplitude_medias=float(tab.media.max() - tab.media.min()))
R["s5"] = dict(S2_renda=S2_tot, variaveis=estrat,
               escolha=max(estrat, key=lambda k: estrat[k]["eta2"]))

# =====================================================================
# 6. SÍNTESE
# =====================================================================
sint = []
def linha(param, verdadeiro, plano, est, var):
    sint.append(dict(parametro=param, verdadeiro=verdadeiro, plano=plano, est=est, var=var,
                     ep=var ** 0.5, cv=var ** 0.5 / est, erro=est - verdadeiro,
                     erro_rel=(est - verdadeiro) / verdadeiro * 100))
linha("renda", mu_renda, "AAS", r_renda["est"], r_renda["var"])
linha("renda", mu_renda, "AC1S", ac["renda"]["razao"], ac["renda"]["v_razao"])
linha("tam", mu_tam, "AAS", r_tam["est"], r_tam["var"])
linha("tam", mu_tam, "AC1S", ac["tam"]["razao"], ac["tam"]["v_razao"])
linha("T_moradores", T_mor, "AAS", r_Ttam["est"], r_Ttam["var"])
linha("T_moradores", T_mor, "AC1S (HT)", ac["tam"]["T_HT"], ac["tam"]["v_T_HT"])
linha("prog", P_prog, "AAS", p, v_p)
linha("prog", P_prog, "AC1S", pr["razao"], pr["v_razao"])
linha("T_fumantes", T_fum, "AAS (expansão)", T_aas, V_Taas)
linha("T_fumantes", T_fum, "Razão", T_razao, V_Traz)
linha("R", R_fum, "Razão", Rhat, V_R)
R["s6"] = sint

# efeito do plano (deff) estimado do AC1S em relação à AAS de mesmo tamanho de elementos
n_c = R["s4"]["n_elementos"]
deff = {}
for nome, S2 in [("renda", R["s1"]["S2_renda"]), ("tam", R["s1"]["S2_tam"]), ("prog", R["s1"]["S2_prog"])]:
    v_aas_mesmo_n = (1 - n_c / N) * S2 / n_c
    key = {"renda": "renda", "tam": "tam", "prog": "prog"}[nome]
    deff[nome] = dict(v_aas_mesmo_n=v_aas_mesmo_n, v_ac1s_exata=exata[key]["eqm"],
                      deff=exata[key]["eqm"] / v_aas_mesmo_n)
R["s4"]["deff"] = deff
R["s4"]["n_c"] = n_c

with open(SAIDA, "w", encoding="utf-8") as fh:
    json.dump(R, fh, ensure_ascii=False, indent=1, default=float)

# ---------------------------------------------------------------- impressão
def pr_(t, v): print(f"{t:<45s} {v}")
print("== 1. Parâmetros =="); [pr_(k, R["s1"][k]) for k in ["mu_renda", "mu_tam", "T_moradores", "P_prog", "T_fumantes", "R"]]
print("== 2. AAS =="); [pr_(k, R["s2"][k]) for k in ["renda", "tam", "T_moradores", "prog"]]
print("== 3. Razão =="); [pr_(k, R["s3"][k]) for k in ["R", "V_R", "T_razao", "V_T_razao", "ep_T_razao", "T_aas", "V_T_aas", "ep_T_aas", "rho", "cvx", "cvy", "limiar", "efic", "vies_relativo_aprox"]]
print("== 4. AC1S =="); pr_("sorteadas", sorteadas)
for k in ["renda", "tam", "prog"]: pr_(k, ac[k])
pr_("IC prog", (pr["li"], pr["ls"], pr["contem"])); pr_("exata", exata); pr_("deff", deff)
print(loc.to_string())
print("== 5. Estratificação ==")
for v, d in estrat.items():
    print(v, {k: d[k] for k in ["eta2", "S2w", "F", "V_prop", "V_aas", "ganho_pct", "amplitude_medias"]})
    print(pd.DataFrame(d["tabela"]).to_string())
print("== 6 =="); print(pd.DataFrame(sint).to_string())
