"""Gera uma cópia do script principal com caracteres seguros para o pacote listings (Apêndice do relatório de entrega)."""
import unicodedata
from pathlib import Path

AQUI = Path(__file__).parent
src = (AQUI / "analise_amostragem.py").read_text(encoding="utf-8")
troca = {"≈": "~", "−": "-", "—": "-", "·": "*", "²": "^2"}
out = []
for c in src:
    if c in troca:
        out.append(troca[c])
    elif unicodedata.combining(c):  # x̄, p̂ -> x, p
        continue
    else:
        out.append(c)
(AQUI.parent / "relatorio" / "codigo_listagem.py").write_text("".join(out), encoding="utf-8")
print("ok")
