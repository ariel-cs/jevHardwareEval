# Como contribuir

## Adicionar resultados de uma máquina

1. Siga `docs/protocolo.md` na máquina.
2. Rode `jevbench sysinfo --machine <ID> --out results/<ID>/<RUN_ID>/machine.json`.
3. Rode os experimentos na ordem E1, E2, E3, E4.
4. Rode `jevbench report --machine <ID>` e `make validate`.
5. Crie a branch `results/<ID>-<data>` e abra um PR com a pasta da execução.

Uma pessoa por máquina, um PR por máquina. O orientador revisa os dados.

## Código

- Branches: `feat/<assunto>`, `fix/<assunto>`, `docs/<assunto>`.
- Commits no formato `tipo(escopo): descrição`.
- Todo código novo entra com teste; `ruff` e `pytest` precisam passar.
- Nunca commite binário do Jev, modelos, chaves ou dados pessoais.
- Não sobrescreva resultados: use um novo `run_id`.

## Dados

- Perguntas e textos ficam em `data/`; mudanças exigem revisão de outra pessoa.
- Registre divergências em `docs/divergencias.md` em vez de supor.
