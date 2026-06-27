#!/usr/bin/env python3
import sys
import time
import subprocess

from solve_clustering import solve_clustering
from solve_flow import solve_min_cost_max_flow

# --- DATA STRUCTURES & INPUT/OUTPUT READERS ---

def read_input(file_path):
    """
    Reads the input file according to the challenge format:
    - Line 1: o (orders), i (items), a (aisles)
    - Next o lines: k, followed by k pairs [item_index, quantity]
    - Next a lines: l, followed by l pairs [item_index, quantity_available]
    - Last line: LB UB
    """
    with open(file_path, 'r') as file:
        lines = file.readlines()
        
    first_line = lines[0].strip().split()
    o = int(first_line[0])
    i = int(first_line[1])
    a = int(first_line[2])
    
    # Read orders
    orders = []
    for j in range(o):
        order_line = lines[j + 1].strip().split()
        d = int(order_line[0])
        order_map = {int(order_line[2 * k + 1]): int(order_line[2 * k + 2]) for k in range(d)}
        orders.append(order_map)
        
    # Read aisles
    aisles = []
    for j in range(a):
        aisle_line = lines[j + o + 1].strip().split()
        d = int(aisle_line[0])
        aisle_map = {int(aisle_line[2 * k + 1]): int(aisle_line[2 * k + 2]) for k in range(d)}
        aisles.append(aisle_map)
        
    # Read wave size bounds
    bounds = lines[o + a + 1].strip().split()
    LB = int(bounds[0])
    UB = int(bounds[1])
    
    return o, i, a, orders, aisles, LB, UB

def write_output(file_path, selected_orders, visited_aisles):
    """
    Writes the solution in the exact format required by checker.py:
    - Line 1: n (number of orders in wave)
    - Next n lines: index of each order in wave
    - Next line: m (number of visited aisles)
    - Next m lines: index of each visited aisle
    """
    with open(file_path, 'w') as file:
        file.write(f"{len(selected_orders)}\n")
        for order in sorted(selected_orders):
            file.write(f"{order}\n")
        file.write(f"{len(visited_aisles)}\n")
        for aisle in sorted(visited_aisles):
            file.write(f"{aisle}\n")

# --- BENCHMARKING FRAMEWORK ---

def run_benchmark(input_file):
    print("=" * 60)
    print(f"Executando Benchmark para a Instância: {input_file}")
    print("=" * 60)
    
    # 1. Read input
    o_num, i_num, a_num, orders, aisles, LB, UB = read_input(input_file)
    print(f"Backlog total: {o_num} pedidos")
    print(f"Itens distintos: {i_num} itens")
    print(f"Corredores no armazém: {a_num} corredores")
    print(f"Parâmetros da Wave: LB = {LB}, UB = {UB}\n")
    
    # 2. Run Algorithm 1: Clustering
    t0 = time.perf_counter()
    wave_clust, aisles_clust = solve_clustering(orders, aisles, LB, UB)
    t_clust = time.perf_counter() - t0
    
    # Calculate objectives
    units_clust = sum(sum(orders[o].values()) for o in wave_clust)
    obj_clust = units_clust / len(aisles_clust) if aisles_clust else 0.0
    
    # Write output for Alg 1
    out_clust_file = "saida_agrupamento.txt"
    write_output(out_clust_file, wave_clust, aisles_clust)
    
    # Run checker for Alg 1
    try:
        res = subprocess.run(
            [sys.executable, "Dataset/checker.py", input_file, out_clust_file],
            capture_output=True, text=True, check=True
        )
        checker_out_clust = res.stdout.strip()
        is_feasible_clust = "Is solution feasible: True" in checker_out_clust
    except Exception as e:
        checker_out_clust = f"Erro ao executar checker.py: {e}"
        is_feasible_clust = False
        
    # 3. Run Algorithm 2: Min-Cost Max-Flow
    t0 = time.perf_counter()
    wave_flow, aisles_flow = solve_min_cost_max_flow(orders, aisles, LB, UB)
    t_flow = time.perf_counter() - t0
    
    # Calculate objectives
    units_flow = sum(sum(orders[o].values()) for o in wave_flow)
    obj_flow = units_flow / len(aisles_flow) if aisles_flow else 0.0
    
    # Write output for Alg 2
    out_flow_file = "saida_fluxo.txt"
    write_output(out_flow_file, wave_flow, aisles_flow)
    
    # Run checker for Alg 2
    try:
        res = subprocess.run(
            [sys.executable, "Dataset/checker.py", input_file, out_flow_file],
            capture_output=True, text=True, check=True
        )
        checker_out_flow = res.stdout.strip()
        is_feasible_flow = "Is solution feasible: True" in checker_out_flow
    except Exception as e:
        checker_out_flow = f"Erro ao executar checker.py: {e}"
        is_feasible_flow = False
        
    # 4. Print Results Report
    print("-" * 60)
    print("RELATÓRIO DE COMPARAÇÃO DE ALGORITMOS")
    print("-" * 60)
    print(f"{'Métrica':<30} | {'Alg 1: Agrupamento':<18} | {'Alg 2: Fluxo Mín Custo':<18}")
    print("-" * 60)
    print(f"{'Tempo de Execução (s)':<30} | {t_clust:18.6f} | {t_flow:18.6f}")
    print(f"{'Valor da Função Objetivo':<30} | {obj_clust:18.4f} | {obj_flow:18.4f}")
    print(f"{'Pedidos na Wave':<30} | {len(wave_clust):18d} | {len(wave_flow):18d}")
    print(f"{'Unidades Totais na Wave':<30} | {units_clust:18d} | {units_flow:18d}")
    print(f"{'Corredores Ativados':<30} | {len(aisles_clust):18d} | {len(aisles_flow):18d}")
    print(f"{'Validação (checker.py)':<30} | {'VÁLIDO' if is_feasible_clust else 'INVÁLIDO':<18} | {'VÁLIDO' if is_feasible_flow else 'INVÁLIDO':<18}")
    print("-" * 60)
    
    if not is_feasible_clust:
        print(f"[Aviso] Checker de Agrupamento falhou:\n{checker_out_clust}\n")
    if not is_feasible_flow:
        print(f"[Aviso] Checker de Fluxo falhou:\n{checker_out_flow}\n")
        
if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Uso: python3 solve.py <caminho_do_arquivo_de_entrada>")
        sys.exit(1)
        
    run_benchmark(sys.argv[1])
