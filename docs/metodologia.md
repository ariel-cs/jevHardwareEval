# Metodologia

Abordagem mista com predominância quantitativa: pesquisa bibliográfica, estudo
de caso do Jev e experimento controlado.

## Variáveis

- Independentes: hardware, número de threads, variante de quantização, tamanho
  do texto e quantidade de perguntas por requisição.
- Dependentes: latência, vazão, pico de RAM, acurácia e paridade.
- Controladas: versão do binário e do modelo, conjunto de perguntas, processos
  em segundo plano e fonte de energia.

## Desenho

O E2 usa uma matriz fatorial de threads, tamanho de texto e perguntas por
requisição, com ordem embaralhada por semente fixa, aquecimento e pausa entre
cenários. O E3 mede o RSS em quatro fases. O E4 compara variantes de
quantização nas mesmas perguntas.

## Ameaças à validade

- Poucas máquinas e conjunto de perguntas pequeno.
- Ferramenta nova, que pode mudar entre versões.
- Números do fabricante medidos em uma única máquina.
- Ruído térmico em notebooks.
- Perguntas escolhidas pela própria equipe.
