# AGENTS.md

- Fontes `.py` usam CRLF. Preservar ao editar.
- Imports absolutos do pacote; `from __future__ import annotations` no topo.
- Contratos como ABCs em `abstract.py`; implementacoes nos demais modulos.
- Toda mudanca de comportamento exige teste novo; contagem sempre crescendo.
- Zero deps de runtime alem de logos-cdi. Nao commitar `dist/`.
- Testes: `uv run pytest -q`.
