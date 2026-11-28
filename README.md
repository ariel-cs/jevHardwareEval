# jev-hardware-eval

Instrumento de medição para avaliar a execução local de Large Language Models
com o [Jev](https://github.com/feder-cr/jev), apenas em CPU. O repositório
padroniza a coleta, guarda os dados brutos de cada máquina e gera os
relatórios e as tabelas usadas no artigo.

## Contexto

O trabalho investiga em quais configurações de hardware o Jev executa decisões
de um LLM com latência e memória aceitáveis e sem perda relevante de precisão.
O Jev não gera texto: devolve probabilidades para perguntas sim/não, escolha e
pontuação. Por isso medimos latência por requisição, vazão, pico de RSS,
acurácia e paridade entre variantes de quantização.

## Pré-requisitos

- Python 3.10 ou superior.
- Linux, macOS ou Windows.
- CPU x86-64 com AVX2 ou Apple silicon.
- Release do Jev e modelo fixados em `setup/VERSIONS.md`.

## Início rápido

```bash
make setup
make jev
jevbench sysinfo --machine C1 --out results/C1/<RUN_ID>/machine.json
jevbench e1 --machine C1
jevbench e2 --machine C1
jevbench e3 --machine C1
jevbench e4 --machine C1
make validate
jevbench report --machine C1
```

O roteiro completo, incluindo o checklist da máquina, está em
`docs/protocolo.md`.

## Experimentos

| Experimento | O que mede |
| --- | --- |
| E1 | compatibilidade: roda ou não, e em que estágio falha |
| E2 | latência e vazão por threads, texto e perguntas por requisição |
| E3 | RSS em quatro fases e pico durante a execução |
| E4 | acurácia por variante, paridade, perda e McNemar |
| E5 | comparação entre máquinas e critérios de viabilidade |

## Resultados e relatórios

- `results/<MÁQUINA>/<RUN_ID>/`: JSON brutos, `run.log`, `report.md`,
  `summary.json` e `notes.md`.
- `reports/machines/<MÁQUINA>.md`: consolidado da máquina.
- `reports/comparacao.md`: comparação entre máquinas.
- `reports/tables/` e `reports/figures/`: artefatos para o artigo.

Detalhes do formato e dos IDs de métrica em `docs/relatorios.md`.

## Qualidade

- Dados brutos preservados; agregados são derivados e regeneráveis.
- 30 repetições com aquecimento, ordem embaralhada e pausa entre cenários.
- p50, p95, intervalo de confiança e testes pareados.
- Validação de esquema em cada arquivo e checagem de frescor dos relatórios.

## Como citar

Veja `CITATION.cff`. Para a versão anônima de revisão, remova o arquivo e os
nomes dos autores.

## Licença

Código sob MIT; dados de `data/` sob CC-BY-4.0.
