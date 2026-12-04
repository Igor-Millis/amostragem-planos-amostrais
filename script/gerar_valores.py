"""Converte resultados.json em macros LaTeX (valores.tex) com formatação pt-BR.
Assim cada número do relatório vem direto do cálculo, sem digitação manual."""
import json
import math
from pathlib import Path

AQUI = Path(__file__).parent
R = json.loads((AQUI / "resultados.json").read_text(encoding="utf-8"))
OUT = AQUI.parent / "relatorio" / "valores.tex"


def br(v, d=4, sci=False):
    """Número em pt-BR, seguro em modo texto e matemático."""
    if sci or (v != 0 and abs(v) < 1e-3):
        e = math.floor(math.log10(abs(v)))
        m = v / 10 ** e
        return r"\ensuremath{" + f"{m:.{d}f}".replace(".", "{,}") + r"\times 10^{" + str(e) + "}}"
    s = f"{v:,.{d}f}".replace(",", "X").replace(".", "{,}").replace("X", "{.}")
    return r"\ensuremath{" + s + "}"


M = {}
def put(nome, v, d=4, **k): M[nome] = br(v, d, **k)

s1, s2, s3, s4, s5 = R["s1"], R["s2"], R["s3"], R["s4"], R["s5"]
# --- 1
put("N", s1["N"], 0); put("muRenda", s1["mu_renda"]); put("muTam", s1["mu_tam"])
put("TMor", s1["T_moradores"], 0); put("PProg", s1["P_prog"]); put("PProgPct", s1["P_prog"] * 100, 2)
put("NProg", s1["N_prog"], 0); put("TFum", s1["T_fumantes"], 0); put("RFum", s1["R"])
put("SRenda", s1["S2_renda"]); put("STam", s1["S2_tam"]); put("SFum", s1["S2_fum"]); put("SProg", s1["S2_prog"])
put("muFum", s1["T_fumantes"] / s1["N"])
# --- 2
put("n", s2["n"], 0); put("f", s2["f"], 5); put("fpc", s2["fpc"], 5)
for k, nm in [("renda", "Renda"), ("tam", "Tam")]:
    r = s2[k]
    put(f"aas{nm}", r["est"]); put(f"aasS{nm}", r["s2"]); put(f"aasV{nm}", r["var"], 6)
    put(f"aasEP{nm}", r["ep"]); put(f"aasCV{nm}", r["cv"] * 100, 2)
    put(f"aasVV{nm}", s2["var_verdadeira"][k], 6)
r = s2["T_moradores"]; put("aasTMor", r["est"], 2); put("aasVTMor", r["var"], 2); put("aasEPTMor", r["ep"], 2); put("aasCVTMor", r["cv"] * 100, 2)
put("aasVVTMor", s2["var_verdadeira"]["T_moradores"], 2)
r = s2["prog"]; put("aasP", r["est"]); put("aasVP", r["var"], 4, sci=True); put("aasEPP", r["ep"]); put("aasCVP", r["cv"] * 100, 2)
put("aasNSim", r["n_sim"], 0); put("aasLI", r["li"]); put("aasLS", r["ls"]); put("aasMargP", r["ep"] * 2.33)
put("aasVVP", s2["var_verdadeira"]["prog"], 4, sci=True)
put("aasPq", r["est"] * (1 - r["est"]))
# --- 3
for k in ["Tx", "Xbar", "ybar", "xbar", "R", "s2e", "s2y", "s2x", "sxy", "rho", "cvx", "cvy", "limiar", "efic",
          "T_razao", "V_T_razao", "ep_T_razao", "T_aas", "V_T_aas", "ep_T_aas", "V_R", "ep_R", "V_R_xbar"]:
    d = 0 if k == "Tx" else (2 if k.startswith(("T_", "V_T", "ep_T")) else 4)
    sci = k in ("V_R", "V_R_xbar")
    put("raz" + k.replace("_", "").replace("2", "Q"), s3[k], d, sci=sci)
put("razCVTraz", s3["cv_T_razao"] * 100, 2); put("razCVTaas", s3["cv_T_aas"] * 100, 2)
put("razGanho", (1 - 1 / s3["efic"]) * 100, 1)
put("razICRli", s3["ic_R"][0]); put("razICRls", s3["ic_R"][1])
put("razICTli", s3["ic_Traz"][0], 0); put("razICTls", s3["ic_Traz"][1], 0)
put("razICAli", s3["ic_Taas"][0], 0); put("razICAls", s3["ic_Taas"][1], 0)
put("razRhoPop", s3["pop"]["rho"]); put("razVTrazVerd", s3["pop"]["V_Traz_verd"], 0); put("razVTaasVerd", s3["pop"]["V_Taas_verd"], 0)
put("razEficVerd", s3["pop"]["V_Taas_verd"] / s3["pop"]["V_Traz_verd"], 3)
put("razVies", s3["vies_relativo_aprox"] * 100, 4)
put("razErroTraz", s3["T_razao"] - s1["T_fumantes"], 0); put("razErroTaas", s3["T_aas"] - s1["T_fumantes"], 0)
put("razEfic", s3["efic"], 3)
# --- 4
e = s4["est"]
put("acMbar", s4["Mbar"], 2); put("acF", s4["f"], 4); put("acFpc", 1 - s4["f"], 4); put("acNc", s4["n_elementos"], 0)
put("acNcPct", s4["n_elementos"] / s1["N"] * 100, 1); put("acSomaM", e["M_amostra"], 0); put("acNhat", e["N_hat_HT"], 2)
for k, nm in [("renda", "Renda"), ("tam", "Tam"), ("prog", "P")]:
    x = e[k]
    put(f"ac{nm}", x["razao"]); put(f"acV{nm}", x["v_razao"], 4, sci=True); put(f"acEP{nm}", x["ep_razao"])
    put(f"acSoma{nm}", x["soma_t"], 0); put(f"acSd{nm}", x["s2_d"], 2); put(f"acSt{nm}", x["s2_t"], 2)
    put(f"acT{nm}", x["T_HT"], 2); put(f"acVT{nm}", x["v_T_HT"], 2); put(f"acEPT{nm}", x["ep_T_HT"], 2)
    put(f"acMHT{nm}", x["media_HT"]); put(f"acVMHT{nm}", x["v_media_HT"], 4, sci=True)
    put(f"acTR{nm}", x["T_razao"], 2); put(f"acVTR{nm}", x["v_T_razao"], 2)
    put(f"acCV{nm}", x["ep_razao"] / x["razao"] * 100, 2)
put("acCVTTam", e["tam"]["ep_T_HT"] / e["tam"]["T_HT"] * 100, 2)
put("acLI", e["prog"]["li"]); put("acLS", e["prog"]["ls"]); put("acMargP", 2.33 * e["prog"]["ep_razao"])
ex = s4["exata"]
for k, nm in [("renda", "Renda"), ("tam", "Tam"), ("prog", "P"), ("T_tam_HT", "THT"), ("T_tam_raz", "TRaz"), ("renda_HT", "RendaHT")]:
    put(f"ex{nm}", ex[k]["esperanca"], 2 if nm in ("THT", "TRaz") else 4)
    put(f"exV{nm}", ex[k]["var"], 4, sci=ex[k]["var"] < 1)
    put(f"exDP{nm}", ex[k]["var"] ** .5, 4 if ex[k]["var"] < 1 else 1)
put("exRazHT", ex["renda_HT"]["var"] / ex["renda"]["var"], 1)
put("exRazTHT", ex["T_tam_HT"]["var"] / ex["T_tam_raz"]["var"], 1)
put("exPCob", 2.33 * ex["prog"]["var"] ** .5, 4)
for k, nm in [("renda", "Renda"), ("tam", "Tam"), ("prog", "P")]:
    put(f"deff{nm}", s4["deff"][k]["deff"], 2); put(f"deffVaas{nm}", s4["deff"][k]["v_aas_mesmo_n"], 4, sci=True)
put("subestP", ex["prog"]["var"] / e["prog"]["v_razao"], 1)
# --- 5
v5 = s5["variaveis"]
for k, nm in [("local", "Loc"), ("sexo", "Sexo"), ("ensino", "Ens")]:
    x = v5[k]
    put(f"est{nm}Eta", x["eta2"] * 100, 2); put(f"est{nm}Sw", x["S2w"], 3); put(f"est{nm}F", x["F"], 2)
    put(f"est{nm}Vp", x["V_prop"], 5); put(f"est{nm}Ganho", x["ganho_pct"], 2); put(f"est{nm}Amp", x["amplitude_medias"], 3)
    put(f"est{nm}Deff", x["efeito_plano"], 3); put(f"est{nm}SSB", x["SSB"], 1); put(f"est{nm}SSW", x["SSW"], 1)
put("estVaas", v5["ensino"]["V_aas"], 5); put("estSST", v5["ensino"]["SST"], 1); put("estSQ", s5["S2_renda"], 4)


def linhas_estrato(v, neyman=False):
    out = []
    for t in v5[v]["tabela"]:
        cel = [t["estrato"].replace("Localidade", "Localidade "), br(t["N_h"], 0), br(t["W"], 4), br(t["media"], 3),
               br(t["S2"], 3), br(t["n_exato"], 2), r"\textbf{" + br(t["n_h"], 0) + "}"]
        if neyman: cel.append(br(t["n_neyman"], 1))
        out.append(" & ".join(cel) + r" \\")
    return "\n".join(out)


M["tabLoc"] = linhas_estrato("local"); M["tabSexo"] = linhas_estrato("sexo"); M["tabEns"] = linhas_estrato("ensino")

# tabela das localidades
rows = []
for t in s4["localidades"]:
    sel = t["local"] in s4["sorteadas"]
    b = (lambda s: r"\textbf{" + s + "}") if sel else (lambda s: s)
    rows.append(" & ".join(b(c) for c in [t["local"].replace("Localidade", "") + (r"$^\star$" if sel else ""),
                br(t["M"], 0), br(t["t_renda"], 0), br(t["t_tam"], 0), br(t["t_prog"], 0),
                br(t["media_renda"], 3), br(t["media_tam"], 3), br(t["p_prog"], 4)]) + r" \\")
M["tabLocal"] = "\n".join(rows)

# tabela síntese
nomes = {"renda": r"Renda média $\mu$", "tam": r"Tamanho médio $\mu_{tam}$", "T_moradores": r"Total moradores $T$",
         "prog": r"Proporção $P$", "T_fumantes": r"Total fumantes $T_y$", "R": r"Razão $R$"}
rows = []; ult = None
for t in R["s6"]:
    d = 0 if t["parametro"].startswith("T_") else 4
    par = nomes[t["parametro"]] if t["parametro"] != ult else ""
    ver = br(t["verdadeiro"], d) if t["parametro"] != ult else ""
    if t["parametro"] != ult and ult is not None: rows.append(r"\midrule")
    rows.append(" & ".join([par, ver, t["plano"], br(t["est"], d), br(t["var"], 3, sci=t["var"] < 1e-2) if t["var"] < 1e-2 else br(t["var"], 2 if t["var"] > 100 else 5),
                            br(t["ep"], 2 if d == 0 else 4), br(t["cv"] * 100, 2) + r"\%", br(t["erro_rel"], 2) + r"\%"]) + r" \\")
    ult = t["parametro"]
M["tabSintese"] = "\n".join(rows)

M["sorteadas"] = ", ".join(s.replace("Localidade", "Localidade ") for s in s4["sorteadas"])
M["semente"] = str(s4["semente"])

with open(OUT, "w", encoding="utf-8") as fh:
    fh.write("% Gerado automaticamente por gerar_valores.py — não editar à mão\n")
    for k, v in M.items():
        assert k.isalpha(), k
        fh.write(f"\\newcommand{{\\v{k}}}{{{v}}}\n")
print(len(M), "macros ->", OUT)
# também exporta para a apresentação
(AQUI / "valores_deck.json").write_text(json.dumps({k: v for k, v in M.items() if not k.startswith("tab")}, ensure_ascii=False, indent=0), encoding="utf-8")
