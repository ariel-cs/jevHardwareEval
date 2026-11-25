# Divergências e itens a verificar

Registro de diferenças entre a documentação e o observado. Nenhum item abaixo
deve ser resolvido por suposição.

| Item | Situação | Ação |
| --- | --- | --- |
| Versão do modelo (jevos-v5 vs. jevos-v2) | não confirmada | conferir README oficial |
| Formato exato de `questions` na API | não confirmado | isolar em `build_question` |
| Seleção da variante de quantização | não confirmada | flag, pasta ou binário distinto |
| Limpeza do cache de textos | desconhecida | testar reinício do servidor |
| RAM mínima exigida | não informada | medir no E1/E3 |
| Tempo interno exposto na resposta | desconhecido | verificar payload do `/health` |
