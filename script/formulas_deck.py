"""Fórmulas da apresentação (LaTeX). Cada chave vira um SVG embutido no deck.
Os números vêm das mesmas macros do relatório (valores.tex)."""

F = {
 # ---------------- notação / parâmetros
 "notacao": r"f=\frac{n}{N},\qquad (1-f)\ \text{= cpf},\qquad S^2=\frac{1}{N-1}\sum_{i=1}^{N}(Y_i-\mu)^2,\qquad s^2=\frac{1}{n-1}\sum_{i\in s}(y_i-\bar y)^2",
 "params": r"\mu=\frac{1}{N}\sum_{i=1}^{N}Y_i\qquad T=\sum_{i=1}^{N}Y_i=N\mu\qquad P=\frac{1}{N}\sum_{i=1}^{N}\text{prog}_i\qquad R=\frac{T_{fum}}{T_{mor}}",
 # ---------------- AAS
 "aas_media": r"\bar y=\frac{1}{n}\sum_{i\in s}y_i\qquad \widehat V(\bar y)=(1-f)\,\frac{s^2}{n}\qquad \mathrm{EP}=\sqrt{\widehat V(\bar y)}",
 "aas_total": r"\hat T=N\,\bar y\qquad \widehat V(\hat T)=N^2(1-f)\,\frac{s^2}{n}",
 "aas_prop": r"\hat p=\frac{a}{n}\qquad \widehat V(\hat p)=(1-f)\,\frac{\hat p(1-\hat p)}{n-1}",
 "aas_renda": r"\widehat V(\bar y_{renda})=\vfpc\times\frac{\vaasSRenda}{600}=\vaasVRenda\ \Rightarrow\ \mathrm{EP}=\vaasEPRenda",
 "aas_tam": r"\widehat V(\bar y_{tam})=\vfpc\times\frac{\vaasSTam}{600}=\vaasVTam\ \Rightarrow\ \mathrm{EP}=\vaasEPTam",
 "aas_tot": r"\hat T_{mor}=\vN\times\vaasTam=\vaasTMor\qquad \widehat V=N^2\,\widehat V(\bar y_{tam})=\vaasVTMor",
 "aas_p": r"\hat p=\frac{\vaasNSim}{600}=\vaasP\qquad \widehat V(\hat p)=\vfpc\times\frac{\vaasP\,(1-\vaasP)}{599}=\vaasVP",
 "aas_ic": r"IC_{98\%}(P)=\hat p\pm z_{0{,}99}\,\mathrm{EP}(\hat p)=\vaasP\pm 2{,}33\times\vaasEPP=[\,\vaasLI\,;\ \vaasLS\,]",
 # ---------------- Razão
 "raz_def": r"\hat R=\frac{\bar y}{\bar x}=\frac{\sum_{s}y_i}{\sum_{s}x_i}\qquad \hat T_{y,raz}=\hat R\,T_x",
 "raz_var": r"\widehat V(\hat R)\approx\frac{1-f}{n\,\bar X^2}\,s_e^2\qquad s_e^2=\frac{\sum_{s}(y_i-\hat R x_i)^2}{n-1}=s_y^2+\hat R^2s_x^2-2\hat R\,s_{xy}",
 "raz_vt": r"\widehat V(\hat T_{y,raz})=T_x^2\,\widehat V(\hat R)=\frac{N^2(1-f)}{n}\,s_e^2",
 "raz_delta": r"\hat R-R\approx\frac{\bar y-R\,\bar x}{\bar X}=\frac{\bar e}{\bar X},\qquad e_i=y_i-R\,x_i",
 "raz_c1": r"\hat R=\frac{\vrazybar}{\vrazxbar}=\vrazR",
 "raz_c2": r"s_e^2=\vrazsQy+\vrazR^2(\vrazsQx)-2(\vrazR)(\vrazsxy)=\vrazsQe",
 "raz_c3": r"\widehat V(\hat R)=\frac{\vfpc}{600\times\vrazXbar^2}\times\vrazsQe=\vrazVR",
 "raz_c4": r"\hat T_{y,raz}=\vrazR\times\vrazTx=\vrazTrazao\qquad \mathrm{EP}=\vrazepTrazao",
 "raz_c5": r"\hat T_{y,AAS}=N\bar y=\vN\times\vrazybar=\vrazTaas\qquad \mathrm{EP}=\vrazepTaas",
 "raz_cond": r"\rho>\frac{\mathrm{CV}_x}{2\,\mathrm{CV}_y}\quad\Longleftrightarrow\quad \vrazrho>\frac{\vrazcvx}{2\times\vrazcvy}=\vrazlimiar",
 "raz_efic": r"\frac{\widehat V(\hat T_{AAS})}{\widehat V(\hat T_{raz})}=\frac{\vrazVTaas}{\vrazVTrazao}=\vrazEfic",
 # ---------------- AC1S
 "ac_ht": r"\hat T_{HT}=\sum_{i\in s}\frac{t_i}{\pi_i}=\frac{A}{a}\sum_{i\in s}t_i\qquad \widehat V(\hat T_{HT})=A^2\,\frac{1-f_c}{a}\,s_t^2",
 "ac_raz": r"\hat{\bar Y}_R=\frac{\sum_{i\in s}t_i}{\sum_{i\in s}M_i}\qquad \widehat V(\hat{\bar Y}_R)=\frac{1-f_c}{a\,\bar M^2}\,s_d^2,\quad d_i=t_i-\hat{\bar Y}_R M_i",
 "ac_aux": r"f_c=\frac{a}{A}=\frac{3}{7},\qquad \pi_i=\frac{3}{7},\qquad \bar M=\frac{N}{A}=\vacMbar",
 "ac_renda": r"\hat{\bar Y}_{renda}=\frac{\vacSomaRenda}{\vacSomaM}=\vacRenda\qquad \widehat V=\frac{\vacFpc}{3\times\vacMbar^2}\times\vacSdRenda=\vacVRenda",
 "ac_tam": r"\hat{\bar Y}_{tam}=\frac{\vacSomaTam}{\vacSomaM}=\vacTam\qquad \widehat V=\vacVTam",
 "ac_tot": r"\hat T_{HT}=\frac{7}{3}\times\vacSomaTam=\vacTTam\qquad \widehat V=49\times\frac{\vacFpc}{3}\times\vacStTam=\vacVTTam",
 "ac_p": r"\hat p_R=\frac{\vacSomaP}{\vacSomaM}=\vacP\qquad \widehat V=\vacVP",
 "ac_ic": r"IC_{98\%}(P)=\vacP\pm2{,}33\times\vacEPP=[\,\vacLI\,;\ \vacLS\,]",
 "ac_ht_vies": r"E\Big[\sum_{i\in s}\frac{t_i}{\pi_i}\Big]=\sum_{i=1}^{A}\pi_i\,\frac{t_i}{\pi_i}=T",
 "ac_media": r"\bar Y=\frac{T}{N}=\frac{\sum_{i=1}^{A}t_i}{\sum_{i=1}^{A}M_i}",
 # ---------------- AE
 "ae_var": r"V(\bar y_{st})_{prop}=\frac{1-f}{n}\sum_{h=1}^{H}W_hS_h^2\qquad\text{vs.}\qquad V(\bar y)_{AAS}=\frac{1-f}{n}\,S^2",
 "ae_dec": r"(N-1)S^2=\underbrace{\sum_h(N_h-1)S_h^2}_{\text{dentro}}+\underbrace{\sum_hN_h(\mu_h-\mu)^2}_{\text{entre}}\qquad \eta^2=\frac{SQ_{entre}}{SQ_{total}}",
 "ae_aloc": r"n_h=n\,\frac{N_h}{N}=600\times W_h",
 "ae_ney": r"n_h^{Neyman}=n\,\frac{N_hS_h}{\sum_k N_kS_k}",
 # ---------------- síntese
 "deff": r"\mathrm{deff}=\frac{V_{AC1S}}{V_{AAS}(n=\vacNc)}",
}

ESCALA = {  # px por pt (padrão 3.0)
 "params": 2.6, "notacao": 2.4, "raz_var": 2.6, "ae_dec": 2.5, "ac_raz": 2.6, "ac_renda": 2.4,
 "ac_tot": 2.5, "aas_ic": 2.6, "raz_c2": 2.7, "ae_var": 2.6,
}
