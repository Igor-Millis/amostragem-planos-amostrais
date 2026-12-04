# Planos Amostrais, Estimação e Eficiência Comparativa

Trabalho prático da disciplina de Amostragem: estimação numa população finita de N = 12.215 domicílios (7 localidades) sob diferentes planos amostrais, comparados com os parâmetros populacionais conhecidos.

**Autor:** Igor Lima Millis · Estatística · Universidade Federal do Espírito Santo (UFES)

- **Apresentação:** <https://igor-millis.github.io/amostragem-planos-amostrais/> (← → para navegar, Esc para visão geral, F para tela cheia)
- **Roteiro da apresentação (PDF):** <https://igor-millis.github.io/amostragem-planos-amostrais/apresentacao/roteiro_apresentacao.pdf>
- **Relatório de entrega (PDF):** <https://igor-millis.github.io/amostragem-planos-amostrais/relatorio/relatorio_entrega.pdf>

## Questões respondidas

| Questão | Tema |
|---|---|
| 1 | Parâmetros populacionais de referência |
| 2 | Amostragem aleatória simples sem reposição (n = 600) e IC de 98% |
| 3 | Estimador de razão com variável auxiliar (tamanho da família) |
| 4 | Amostragem por conglomerados em um estágio (3 de 7 localidades) |
| 5 | Planejamento de amostragem estratificada e alocação proporcional |
| 6 | Síntese comparativa entre os planos |

## Arquivos

- `apresentacao/` — slides em HTML (arquivo único) e PDF
- `apresentacao/roteiro_apresentacao.pdf` — roteiro de fala slide a slide, com o que dizer, cada parte do slide e as decisões tomadas
- `relatorio/relatorio_entrega.pdf` — relatório técnico de entrega
- `relatorio/relatorio_amostragem.pdf` — relatório didático, passo a passo
- `script/` — código Python que faz todos os cálculos e gera figuras, relatórios e slides
- `figuras/` — gráficos usados nos relatórios e nos slides

## Reprodução

A planilha base (`Trabalho_Amostragem_Base_Revisada.xlsx`) não está no repositório. Com ela em `script/`:

```bash
cd script
python analise_amostragem.py Trabalho_Amostragem_Base_Revisada.xlsx   # -> resultados.json
python graficos.py                                                     # -> figuras/
python gerar_valores.py                                                # -> relatorio/valores.tex
python preparar_listagem.py                                            # -> relatorio/codigo_listagem.py
python gerar_apresentacao.py                                           # -> apresentacao/*.html
cd ../relatorio && pdflatex relatorio_entrega.tex && pdflatex relatorio_entrega.tex
```

Requer Python 3.12 com pandas, numpy, matplotlib, openpyxl e pymupdf, além de uma distribuição LaTeX com `pdflatex`. Nenhum número dos relatórios ou dos slides foi digitado à mão: todos vêm de `resultados.json`. Semente do sorteio dos conglomerados: 2026.

## Referências

- Cochran, W. G. *Técnicas de Amostragem*, 1965.
- Silva, P. L. N.; Bianchini, Z. M.; Dias, A. J. R. *Amostragem: Teoria e Prática Usando R*.
