# Versões fixadas

Nenhum experimento é válido sem esta tabela preenchida. Preencha os campos com
os valores do release usado e congele-os até o fim da coleta.

| Item | Valor | Observação |
| --- | --- | --- |
| Versão do binário | TBD | tag do release do Jev |
| Arquivo Linux | TBD | nome do asset `.zip` |
| Arquivo Windows | TBD | nome do asset `.zip` |
| SHA-256 do modelo | TBD | conferir em `/health` |
| Versão do OpenVINO | TBD | se aplicável |
| Data de congelamento | TBD | data da coleta de referência |

## Procedimento

1. Baixar o release e calcular o SHA-256 com `sha256sum` ou `Get-FileHash`.
2. Registrar o hash em `setup/checksums.txt`.
3. Subir o servidor e comparar o hash do modelo informado por `/health`.
4. Se o hash divergir, abortar a coleta e registrar em `docs/divergencias.md`.
