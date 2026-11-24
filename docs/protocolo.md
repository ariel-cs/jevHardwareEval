# Protocolo experimental

Roteiro operacional para coletar os dados de uma máquina. Execute os passos na
ordem apresentada e registre qualquer desvio no `notes.md` da execução.

## 1. Preparação da máquina

- [ ] Notebook na tomada.
- [ ] Plano de energia em alto desempenho; no Linux, governador `performance`.
- [ ] Fechar navegador, IDE, mensageiros e sincronização de nuvem.
- [ ] Desativar notificações e atualizações automáticas.
- [ ] Ambiente ventilado, temperatura estável, 5 min em repouso.
- [ ] Anotar a temperatura ambiente aproximada.
- [ ] Conferir `setup/VERSIONS.md` e o hash do modelo.
- [ ] Garantir que a porta 8017 está livre.
- [ ] Rodar `jevbench sysinfo --machine <ID>` e conferir a saída.

## 2. Ordem de execução

1. `make setup` e `make jev`.
2. `jevbench e1 --machine <ID>`. Se falhar, registrar e parar.
3. `jevbench e2 --machine <ID>`.
4. `jevbench e3 --machine <ID>`.
5. `jevbench e4 --machine <ID>`.
6. `make validate`.
7. `jevbench report --machine <ID>`.
8. Abrir um PR com `results/<ID>/<timestamp>/`.

## 3. Tratamento de falhas

- Falha no E1 é resultado válido: grave o estágio e a mensagem e encerre.
- Timeout de requisição deve ser registrado, nunca descartado em silêncio.
- Se a máquina aquecer, faça uma pausa e anote no `notes.md`.
- Divergência entre o observado e a documentação vai para `docs/divergencias.md`.

## 4. Pull request

- Um PR por máquina, branch `results/<ID>-<data>`.
- Incluir `machine.json`, os quatro JSON de experimento, `run.log`, `report.md`
  e `notes.md`.
- Confirmar que `make validate` passa e que nenhum arquivo grande entrou.
