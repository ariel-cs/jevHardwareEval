# Teoria

## 1. Inferência de LLM e memória

Um LLM guarda os pesos em memória. O tamanho aproximado é
`número_de_parâmetros × bytes_por_peso`: 2 bytes em 16 bits, 1 byte em 8 bits e
0,5 byte em 4 bits. Além dos pesos existem o cache de chave-valor e as
ativações, que crescem com o contexto.

No Jev o custo é dominado pelo *prefill*: a leitura do texto de entrada. Não há
geração de texto (`output_tokens: 0`), então tokens por segundo não é uma
métrica adequada. Usamos latência por requisição, vazão em requisições por
segundo e, quando disponível, tokens de entrada por segundo.

## 2. Quantização

Quantização representa pesos com menos bits. A quantização pós-treinamento
(PTQ) atua sobre um modelo já treinado. SmoothQuant (Xiao et al., ICML 2023)
permite quantizar pesos e ativações em 8 bits, movendo a dificuldade dos
valores atípicos das ativações para os pesos.

A compressão de pesos do OpenVINO reduz apenas os pesos, mantendo as ativações
em ponto flutuante. É o caso típico de LLMs em CPU, onde o gargalo costuma ser
a largura de banda de memória. Os arquivos GGUF do llama.cpp usam `q8_0` (8
bits por blocos) e `q4_k_m` (cerca de 4 bits com mistura de precisões).

## 3. Runtimes de CPU

O OpenVINO usa instruções vetoriais da CPU (AVX2, AVX-512, AMX, conforme
disponível). O llama.cpp executa modelos GGUF em CPU, inclusive Apple silicon.
O desempenho depende do conjunto de instruções, do número de threads, da
largura de banda de memória e da frequência sustentada.

## 4. Métricas

- Latência: mediana (p50) e p95, porque a distribuição é assimétrica.
- Vazão: requisições concluídas por segundo em carga sequencial.
- Memória: pico de RSS do processo e de seus filhos.
- Partida a frio e morna: medir separadamente e descartar as primeiras
  repetições.
- Acurácia: fração de respostas corretas; para sim/não, `P(sim) >= 0.5`.
- Paridade: diferença absoluta média entre probabilidades de duas variantes.
- Perda por quantização: diferença de acurácia em pontos percentuais.

Para incerteza usamos intervalo de Wilson (proporções), bootstrap percentil
(mediana) e McNemar (comparação pareada entre variantes).
