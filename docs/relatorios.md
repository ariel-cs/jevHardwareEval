# Relatórios

Cada execução em `results/<MÁQUINA>/<RUN_ID>/` tem três artefatos derivados:

| Arquivo | Conteúdo |
| --- | --- |
| `report.md` | relatório legível, com uma seção por experimento |
| `summary.json` | métricas-chave com IDs estáveis, para comparação |
| `notes.md` | observações do operador (entrada manual) |

`reports/machines/<MÁQUINA>.md` consolida a última execução e o histórico da
máquina. `reports/comparacao.md` compara todas as máquinas.

## Comandos

```bash
jevbench report --machine C1                 # gera report.md e summary.json
jevbench report --machine C1 --check         # falha se estiver desatualizado
jevbench report --machine C1 --consolidate   # gera reports/machines/C1.md
jevbench report --machine C1 --compare       # gera reports/comparacao.md
```

O `report.md` é gerado a partir do JSON. Não edite à mão: qualquer observação
deve ir para `notes.md` e ser incorporada na próxima geração.

## IDs de métrica

Os IDs são estáveis entre máquinas e versões do relatório:

- `cpu.*`, `ram.*`, `os.*`: hardware.
- `e1.status`, `e1.startup_s`, `e1.rss_idle_mb`: compatibilidade.
- `lat.<cenário>.p50_ms`, `.p95_ms`, `.cv`, `.rps`: latência por cenário.
- `lat.best_p50_ms`, `lat.worst_p95_ms`, `lat.rps_max`, `lat.cache_gain_pct`: destaques.
- `mem.<fase>_mb`, `mem.peak_mb`, `mem.peak_pct_ram`: memória.
- `acc.<variante>.accuracy`, `.ci95_low`, `.ci95_high`, `.stated_fact`, `.computation`: precisão.
- `parity.<variante>.mad_p`, `mcnemar.<variante>.p`: paridade e teste pareado.
- `viab.*` / `viability.*`: critérios de viabilidade.

## Exemplos

- `docs/exemplo/relatorio-C1.md`: relatório gerado das fixtures de teste.
- `docs/exemplo/comparacao.md`: comparação com uma única máquina de exemplo.

Os exemplos são **ilustrativos** e não contêm medições reais.
