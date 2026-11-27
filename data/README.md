# Dados

## Conteúdo

- `texts/`: quatro textos em inglês, dois curtos e dois longos.
- `questions.jsonl`: lote semente de oito perguntas sim/não, quatro de fato
  declarado e quatro de cálculo.
- `questions.schema.json`: esquema de cada linha, em `schemas/questions.schema.json`.

## Origem e processo

Os textos e as perguntas foram escritos pela equipe para este projeto. Nenhum
texto dos benchmarks públicos do fabricante foi reutilizado. As respostas foram
rotuladas inicialmente por uma pessoa; a segunda rotulagem e o kappa de Cohen
estão pendentes e devem ser registrados aqui antes da coleta final.

Este lote é uma semente para desenvolvimento e validação do pipeline, não o
conjunto final de 100 perguntas. A expansão deve manter o equilíbrio entre
`stated_fact` e `computation` e entre respostas sim e não.

## Licença

Os dados são distribuídos sob CC-BY-4.0. O código do repositório usa MIT.
