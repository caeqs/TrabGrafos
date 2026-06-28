# 📦 Otimização de Processos de Coleta em Centros de Distribuição

> **Uma Abordagem Baseada em Teoria dos Grafos para o Problema de Coleta de Pedidos em Waves**
> Trabalho da disciplina de Algoritmos em Grafos — Instituto de Matemática e Computação, UNIFEI (2026)

**Autores:** Ana Clara da Costa Caetano, Juliana Vieira Azevedo, Nikolas Simões Pires

---

## 📝 Resumo

A coleta de pedidos (*order picking*) é a etapa mais cara da operação de um centro de distribuição, respondendo por 50%–65% dos custos operacionais. Este projeto trata do **Desafio de Otimização SBPO 2025 / Mercado Livre**: selecionar, a partir de um *backlog*, um subconjunto de pedidos (a *wave*) e os corredores necessários à sua coleta, maximizando a quantidade média de itens coletados por corredor visitado.

O problema foi modelado com duas representações em grafos complementares — um **grafo tripartido** (pedido–item–corredor) e um **grafo de co-ocorrência** entre pedidos — e resolvido por duas estratégias comparadas empiricamente: uma **heurística gulosa de afinidade** (*Affinity-Greedy*) e uma **resolução exata por fluxo de custo mínimo** (*MCMF-Refine*). Os algoritmos foram testados em **20 instâncias**, todas validadas pelo `checker.py` oficial. A heurística de afinidade superou o fluxo de custo mínimo em 12 das 20 instâncias e empatou nas demais, além de ser consistentemente mais rápida.

**Palavras-chave:** coleta de pedidos; agrupamento de pedidos; teoria dos grafos; fluxo de custo mínimo; centros de distribuição.

---

## 🧭 Contexto e Problema

Ao processar um pedido individualmente, ignora-se a sobreposição entre os locais de coleta de pedidos diferentes. A prática consolidada é a **coleta em waves**: agrupar pedidos do *backlog* para coletá-los juntos, aproveitando sinergias entre os endereços de armazenamento.

### Definições

- **Item**: produto que pode ser solicitado.
- **Pedido**: lista de itens solicitados por um cliente, com quantidades.
- **Backlog**: conjunto de pedidos cujos itens ainda não foram coletados.
- **Wave**: subconjunto de pedidos do backlog processado em conjunto.
- **Corredor**: espaço de circulação entre fileiras de estantes do armazém, por onde os itens são coletados.

### Função objetivo

Seja `O'` o subconjunto de pedidos da wave e `A'` o subconjunto de corredores visitados:

$$\max \frac{\sum_{o \in O'} \sum_{i \in I_o} u_{oi}}{|A'|}$$

sujeito a três famílias de restrições:

| # | Restrição | Formulação |
|---|-----------|------------|
| (2) | Limite inferior da wave | $\sum_{o \in O'}\sum_{i \in I_o} u_{oi} \geq LB$ |
| (3) | Limite superior da wave | $\sum_{o \in O'}\sum_{i \in I_o} u_{oi} \leq UB$ |
| (4) | Capacidade dos corredores | $\sum_{o \in O'} u_{oi} \leq \sum_{a \in A'} u_{ai}, \ \forall i$ |

O modelo abstrai distâncias físicas, ordem de visitação e pontos de entrada/saída: o que importa é apenas o **número de corredores ativados**, que funciona como *proxy* da dispersão da coleta.

---

## 📐 Modelagem em Grafos

Foram adotados **dois modelos complementares**, conforme detalhado no relatório.

### Modelo 1 — Grafo Tripartido $G_1 = (V, E)$ (pedido–item–corredor)

Três conjuntos disjuntos de vértices — pedidos ($O$), itens ($I$) e corredores ($A$) — conectados por:

- **Pedido → Item**, peso $u_{oi}$ (demanda);
- **Item → Corredor**, peso $u_{ai}$ (oferta).

Essa estrutura evidencia diretamente a natureza de **fluxo** do problema (itens fluem dos corredores para os pedidos) e fundamenta o Algoritmo 2.

### Modelo 2 — Grafo de Co-ocorrência de Corredores $G_2 = (O, E_2)$

Para evitar atravessar a cadeia *corredor → item → pedido* a cada comparação, define-se a **assinatura espacial** de cada pedido:

$$A_o = \bigcup_{i \in I_o} A_i$$

e o peso de uma aresta entre dois pedidos como a interseção de suas assinaturas:

$$w(o_1, o_2) = |A_{o_1} \cap A_{o_2}|$$

$G_2$ nunca é materializado por completo (evitando $O(|O|^2)$ arestas); cada pedido guarda apenas seu conjunto $A_o$ (estrutura `order_aisles`), e a co-ocorrência é calculada sob demanda por interseção de conjuntos. É esse princípio que sustenta a **afinidade** usada pelo Algoritmo 1.

---

## ⚙️ Algoritmos Implementados

Ambos compartilham a mesma estratégia de seleção de sementes (`select_seeds`) e a mesma sub-rotina de cobertura de corredores; diferem na forma como determinam o conjunto final de corredores `A'`.

### Seleção de sementes (`select_seeds`)

Regra de corte adaptativa pelo tamanho do backlog $n$:
- $n \leq 100$: todos os pedidos são sementes;
- $100 < n \leq 500$: os 10 pedidos de maior volume + 10 amostrados aleatoriamente;
- $n > 500$: os 3 pedidos de maior volume + 2 amostrados aleatoriamente.

### Sub-rotina Greedy-Aisles (cobertura gulosa de corredores)

A cada iteração, escolhe o corredor com maior ganho imediato sobre a demanda restante $r_i$:

$$\text{Score}(a) = \sum_i \min\{u_{ai}, r_i\}$$

Remove o corredor escolhido da demanda, repete até zerar a demanda ou declarar inviabilidade.

### Algoritmo 1 — Affinity-Greedy (heurística gulosa de afinidade)

Cresce a wave a partir de uma semente, avaliando candidatos por afinidade com os corredores já ativos $A'$:

$$\text{Afinidade}(o, A') = \frac{|A' \cap A_o|}{\max(1,\ |A_o| - |A' \cap A_o|)}$$

Pedidos que "pegam carona" nos corredores já ativos recebem afinidade máxima e entram sem custo logístico extra. Quando um candidato exige novos corredores, `greedy_aisles` é recalculada e as afinidades dos candidatos restantes são reordenadas. Inspirado nos *seed algorithms* clássicos de Elsayed & Stern (1983) e de Koster et al. (1999).

### Algoritmo 2 — MCMF-Refine (fluxo de custo mínimo)

Modela a alocação de corredores como uma rede direcionada $s \to \text{Corredores} \to \text{Itens} \to \text{Pedidos} \to t$, resolvida por **Caminhos Mínimos Sucessivos (SSP)** com Dijkstra:

- Arestas $s \to a$: capacidade = estoque útil do corredor; custo dinâmico (**0** se já há fluxo, **1** caso contrário — o "pedágio" de abrir um novo corredor);
- Demais arestas: custo zero, capacidade limitada por estoque/demanda real.

A cada iteração, o SSP busca o caminho mais barato (priorizando corredores já abertos), envia o fluxo no gargalo da rede residual e repete até saturar a demanda da wave ou esgotar os caminhos viáveis. Garante a **alocação ótima de estoque** para uma wave já definida pelo Algoritmo 1.

### Complexidade

| Componente | Custo |
|---|---|
| Greedy-Aisles (sub-rotina) | $O(c^2 \cdot L)$, $c$ = corredores candidatos, $L$ = itens médios/corredor |
| Algoritmo 1 (por backlog) | $O(\lvert S\rvert \cdot n^2 \cdot m)$, $\lvert S\rvert$ = nº de sementes |
| Algoritmo 2 (por wave) | $O(E^2 \log V)$, $E/V$ = arestas/vértices da rede de fluxo da wave |

O Algoritmo 1 é mais barato por iteração mas pode reabrir o cálculo de corredores várias vezes; o Algoritmo 2 paga um custo maior, mas apenas uma vez por wave, em troca de uma alocação comprovadamente ótima.

---

## 🚀 Como Executar

```bash
# Dependência (usada pelo checker.py)
pip install numpy

# Executa os dois algoritmos em uma instância e gera o relatório comparativo
python3 solve.py Dataset/Data_Instances/instance_0001.txt

# Valida uma solução com o checker oficial
python3 Dataset/checker.py Dataset/Data_Instances/instance_0001.txt saida_agrupamento.txt
```

```bash
# Rodar todas as 20 instâncias
for f in Dataset/Data_Instances/*.txt; do
    python3 solve.py "$f"
done
```

---

## 📊 Formato do Dataset

**Entrada (`instance_*.txt`):**

```
<nº pedidos> <nº itens> <nº corredores>
<k> <item_0> <qtd_0> ... <item_k-1> <qtd_k-1>   ← um pedido por linha
...
<l> <item_0> <qtd_0> ... <item_l-1> <qtd_l-1>   ← um corredor por linha
...
<LB> <UB>
```

**Saída (`saida_*.txt`):**

```
<nº pedidos na wave>
<índice do pedido>
...
<nº corredores visitados>
<índice do corredor>
...
```

---

## 🧪 Ambiente Experimental

- **Hardware:** Intel i7-2200, NVIDIA GTX 1700 8 GB, 16 GB RAM DDR3.
- **Software:** Linux (Ubuntu via WSL), Python 3.10 em `venv`, apenas estruturas nativas (`dict`, `set`, `heapq`) — sem dependências externas pesadas.
- **20 instâncias**, agrupadas em três perfis: pequeno porte e esparsas (0001–0004, 0012, 0020), médio porte e alta densidade (0008, 0010, 0011, 0016–0019) e escala industrial (0005–0007, 0013–0015), com backlogs de até 12.402 pedidos.

### Resultados consolidados (20 instâncias)

| Instância | Pedidos/Itens/Corredores | LB / UB | Tempo Alg. 1 (s) | Tempo Alg. 2 (s) | Obj. Alg. 1 | Obj. Alg. 2 |
|---|---|---|---:|---:|---:|---:|
| 0001 | 61 / 155 / 116 | 30 / 68 | 0,097 | 0,218 | **13,00** | 13,00 |
| 0002 | 7 / 7 / 33 | 0 / 2 | 0,000 | 0,001 | **2,00** | 2,00 |
| 0003 | 82 / 246 / 124 | 33 / 106 | 0,641 | 0,949 | **9,25** | 8,33 |
| 0004 | 16 / 59 / 91 | 4 / 40 | 0,023 | 0,052 | **3,50** | 2,13 |
| 0005 | 2625 / 6407 / 161 | 1322 / 4395 | 4,809 | 16,609 | **95,37** | 95,37 |
| 0006 | 10341 / 7089 / 184 | 452 / 3892 | 6,563 | 24,733 | **120,33** | 103,14 |
| 0007 | 8320 / 5747 / 180 | 1306 / 3847 | 5,888 | 17,849 | **131,47** | 131,47 |
| 0008 | 2185 / 5831 / 168 | 1304 / 2840 | 3,740 | 9,127 | **115,50** | 115,50 |
| 0009 | 70 / 222 / 304 | 52 / 153 | 2,398 | 5,252 | **8,30** | 3,60 |
| 0010 | 1602 / 3689 / 383 | 416 / 1746 | 65,566 | 71,885 | **9,09** | 8,95 |
| 0011 | 1029 / 2784 / 375 | 330 / 2045 | 70,977 | 81,416 | **10,24** | 9,66 |
| 0012 | 133 / 337 / 342 | 35 / 177 | 1,933 | 2,241 | **6,86** | 6,33 |
| 0013 | 8375 / 7525 / 413 | 1510 / 4583 | 73,850 | 123,080 | **39,43** | 31,98 |
| 0014 | 12402 / 10974 / 413 | 1947 / 7739 | 116,087 | 235,517 | **48,37** | 44,22 |
| 0015 | 7367 / 6633 / 402 | 384 / 3679 | 54,630 | 83,923 | **33,28** | 27,65 |
| 0016 | 1108 / 1051 / 88 | 149 / 686 | 0,590 | 1,134 | **56,33** | 42,25 |
| 0017 | 417 / 411 / 83 | 54 / 175 | 0,320 | 0,427 | **32,00** | 32,00 |
| 0018 | 2682 / 2309 / 90 | 537 / 1205 | 0,823 | 2,568 | **49,10** | 46,74 |
| 0019 | 2257 / 2104 / 134 | 152 / 999 | 1,198 | 2,971 | **35,68** | 23,93 |
| 0020 | 5 / 5 / 5 | 5 / 12 | 0,000 | 0,001 | **5,00** | 3,33 |

> Negrito = melhor (ou empate) valor objetivo por instância. Todas as 20 soluções foram validadas como **VÁLIDO** pelo `checker.py`.

**Síntese:** o Algoritmo 1 (Affinity-Greedy) superou o Algoritmo 2 (MCMF-Refine) em **12 de 20 instâncias** e empatou nas outras **8**, sendo também consistentemente mais rápido — inclusive em instâncias de escala industrial (ex.: 116 s vs. 235 s na instância 0014). O Algoritmo 2 só é competitivo em instâncias de alta densidade/microescala (0001, 0002, 0005, 0007), onde a solução exata coincide com a heurística.

---

## 📋 Conclusão

A modelagem em grafos (tripartido + co-ocorrência) ofereceu uma base adequada para representar e resolver o problema. A heurística **Affinity-Greedy** se consolidou como a alternativa mais promissora para cenários reais de e-commerce — produção em tempo real, alta escala e resposta rápida — enquanto o **MCMF-Refine** é recomendável apenas em ambientes de microescala ou altíssima densidade de estoque, onde a otimalidade garantida compensa o custo computacional maior. Como trabalho futuro, propõe-se uma abordagem híbrida (triagem por afinidade seguida de refinamento por fluxo) e a inclusão de janelas de tempo dinâmicas.

---

## 🗂️ Estrutura do Repositório

```
.
├── solve.py                          # orquestrador / benchmark dos dois algoritmos
├── solve_clustering.py               # Algoritmo 1: Affinity-Greedy (+ Greedy-Aisles)
├── solve_flow.py                     # Algoritmo 2: MCMF-Refine (SSP + Dijkstra)
├── Dataset/
│   ├── checker.py                    # verificador oficial de soluções
│   └── Data_Instances/                # 20 instâncias (instance_0001 … instance_0020)
├── saida_agrupamento.txt             # última saída do Algoritmo 1
├── saida_fluxo.txt                   # última saída do Algoritmo 2
├── Descrição do Problema e Datasets.pdf
└── README.md
```

---

## 📚 Metodologia (CRISP-DM / CRISP-NET)

| Fase CRISP-DM | Atividade no projeto |
|---|---|
| Entendimento do Negócio | Delimitação do problema de coleta em waves; objetivos e restrições |
| Entendimento dos Dados | Análise do formato das instâncias; estatísticas descritivas |
| Preparação dos Dados | Conversão de $u_{oi}$/$u_{ai}$ em estruturas esparsas de adjacência |
| Modelagem | Grafo tripartido e grafo de co-ocorrência; seleção de algoritmos |
| Avaliação | Verificação via `checker.py`; comparação entre instâncias |
| Implantação | Protótipo de software; documentação e reprodutibilidade |

---

## 👥 Equipe

| Integrante | Papel Principal |
|---|---|
| **Ana Clara da Costa Caetano** | Coordenadora do Projeto e Integração |
| **Juliana Vieira Azevedo** | Analista do Problema e do Domínio |
| **Nikolas Simões Pires** | Arquiteto da Solução |
