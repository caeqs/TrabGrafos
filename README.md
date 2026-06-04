# 📦 Otimização de Coleta em Centros de Distribuição

> Projeto desenvolvido para a disciplina de ** Grafos**, aplicação de conceitos e algoritmos de grafos à otimização do processo de *wave picking* em centros de distribuição de e-commerce.

---

## 🧭 Contexto

Em grandes plataformas de comércio eletrônico, como o Mercado Livre, cada pedido realizado por um cliente precisa ter seus itens **localizados, coletados e preparados para expedição** dentro de prazos cada vez mais restritos. Uma prática amplamente adotada é a **coleta em waves**: subconjuntos de pedidos são processados simultaneamente, permitindo reduzir deslocamentos e concentrar a coleta em regiões específicas do armazém.

Este projeto aborda o **Problema de Seleção Ótima de Pedidos em Waves** (SBPO 2025 / Mercado Livre), cujo objetivo é selecionar, a cada ciclo operacional, um subconjunto de pedidos — a *wave* — que **maximize a produtividade da coleta**, medida como o número médio de unidades coletadas por corredor visitado:

$$\max \frac{\sum_{o \in O'} \sum_{i \in I_o} u_{oi}}{|A'|}$$

sujeito a:
- Limite inferior e superior no número total de unidades da wave: $LB \leq \sum_{o \in O'} \sum_{i \in I_o} u_{oi} \leq UB$
- Disponibilidade suficiente de estoque nos corredores selecionados para todos os itens da wave.

A solução é modelada como um **problema em grafos**, onde pedidos, itens e corredores são representados como vértices e suas relações como arestas ponderadas. Algoritmos de Teoria dos Grafos são aplicados para identificar subconjuntos coesos e eficientes.

---

## 🚀 Como Executar

### 1. Instalar dependências

ADICIONAR

### 2. Rodar um algoritmo em uma instância

ADICIONAR

### 3. Verificar a solução com o checker oficial

ADICIONAR

### 4. Rodar todos os experimentos

ADICIONAR

---

## 📐 Modelagem em Grafos

O problema é representado por um **grafo tripartido** com três tipos de vértices:

| Tipo de Vértice | Representação |
|---|---|
| **Pedido** $o \in O$ | Nó de demanda, com atributos: itens solicitados e quantidades |
| **Item** $i \in I$ | Nó intermediário, conectando pedidos a corredores |
| **Corredor** $a \in A$ | Nó de estoque, com disponibilidade por item |

As **arestas** representam:
- Pedido → Item: quantidade $u_{oi}$ solicitada (peso)
- Item → Corredor: disponibilidade $u_{ai}$ (peso)

A partir desse grafo, métricas de centralidade e algoritmos de agrupamento são usados para identificar pedidos com alta sobreposição de corredores, guiando a formação da wave.

---

## 📊 Formato do Dataset

O dataset segue o padrão do **Desafio SBPO 2025 / Mercado Livre**.

**Entrada (`instance_*.txt`):**
```
<nº pedidos> <nº itens> <nº corredores>
<k> <item_0> <qtd_0> ... <item_k-1> <qtd_k-1>   ← um pedido por linha
...
<l> <item_0> <qtd_0> ... <item_l-1> <qtd_l-1>   ← um corredor por linha
...
<LB> <UB>
```

**Saída (`solution_*.txt`):**
```
<nº pedidos na wave>
<índice do pedido>
...
<nº corredores visitados>
<índice do corredor>
...
```

---

## 🧪 Experimentos

Os algoritmos são avaliados em instâncias de três tamanhos:

| Instância | Pedidos | Itens | Corredores |
|---|---|---|---|
| `instance_small`  | ~50   | ~20  | ~10  |
| `instance_medium` | ~200  | ~100 | ~50  |
| `instance_large`  | ~1000 | ~500 | ~200 |

As métricas comparadas incluem: **valor objetivo**, **tempo de execução**, **número de corredores visitados** e **viabilidade da solução**.

---

## 📋 Metodologia

O projeto segue o framework **CRISP-NET** — integração do modelo CRISP-DM com análise de redes (Acuña-Cid et al., 2025):

| Fase CRISP-DM | Atividade de Análise em Grafos |
|---|---|
| Entendimento do Negócio | Definição de nós, arestas e relações entre entidades |
| Entendimento dos Dados | Identificação de atributos relacionais e conexões |
| Preparação dos Dados | Construção da matriz de adjacência |
| Modelagem | Aplicação de métricas de centralidade; sociogramas |
| Avaliação | Validação de padrões relacionais detectados |
| Implantação | Suporte à tomada de decisão operacional |

---

## 👥 Equipe

| Membro | Papel Principal |
|---|---|
| **Ana Clara** | Coordenador do Projeto e Integração |
| **Juliana** | Analista do Problema e do Domínio |
| **Nikolas** | Arquiteto da Solução |

---

## 📚 Referências

- **SBPO 2025 / Mercado Livre.** *Desafio de Otimização — O Problema da Seleção Ótima de Pedidos em Waves.* Janeiro de 2025.
- **Acuña-Cid et al. (2025).** *CRISP-NET: Integration of the CRISP-DM Model with Network Analysis.* Machine Learning and Knowledge Extraction, 7, 101.

---
