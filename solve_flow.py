import random
import heapq

class Edge:
    def __init__(self, u, v, cap, cost):
        self.u = u
        self.v = v
        self.cap = cap
        self.flow = 0
        self.cost = cost
        self.rev = None

def select_seeds(orders, order_units):
    """
    Selects a representative set of seed orders to ensure the search runs efficiently
    even on huge instances.
    """
    n = len(orders)
    if n <= 100:
        return list(range(n))
    elif n <= 500:
        sorted_by_units = sorted(range(n), key=lambda x: order_units[x], reverse=True)
        top_10 = sorted_by_units[:10]
        remaining = [o for o in range(n) if o not in top_10]
        random.seed(42)
        sampled = random.sample(remaining, min(len(remaining), 10))
        return top_10 + sampled
    else:
        # For huge instances, try only a few high-quality seeds
        sorted_by_units = sorted(range(n), key=lambda x: order_units[x], reverse=True)
        top_3 = sorted_by_units[:3]
        remaining = [o for o in range(n) if o not in top_3]
        random.seed(42)
        sampled = random.sample(remaining, min(len(remaining), 2))
        return top_3 + sampled

def solve_mcmf_for_wave(O_prime, orders, aisles, aisles_by_item):
    """
    Builds the tripartite flow network for the candidate wave O_prime and solves
    the Min-Cost Max-Flow problem using Successive Shortest Path (SSP) with dynamic costs
    to select the minimal number of aisles.
    """
    active_orders = list(O_prime)
    
    active_items = set()
    for o in active_orders:
        active_items.update(orders[o].keys())
    active_items = list(active_items)
    
    active_aisles = set()
    for item in active_items:
        active_aisles.update(aisles_by_item.get(item, []))
    active_aisles = list(active_aisles)
    
    num_aisles = len(active_aisles)
    num_items = len(active_items)
    num_orders = len(active_orders)
    
    t = num_aisles + num_items + num_orders + 1
    V = t + 1
    
    aisle_to_node = {a: idx + 1 for idx, a in enumerate(active_aisles)}
    item_to_node = {i: idx + 1 + num_aisles for idx, i in enumerate(active_items)}
    order_to_node = {o: idx + 1 + num_aisles + num_items for idx, o in enumerate(active_orders)}
    
    adj = [[] for _ in range(V)]
    s_to_aisle_edges = []
    
    # Edges: s -> aisle
    for a in active_aisles:
        u = 0
        v = aisle_to_node[a]
        cap = sum(aisles[a].get(item, 0) for item in active_items)
        if cap > 0:
            e1 = Edge(u, v, cap, 1)
            e2 = Edge(v, u, 0, -1)
            e1.rev = e2
            e2.rev = e1
            adj[u].append(e1)
            adj[v].append(e2)
            s_to_aisle_edges.append((a, e1))
        
    # Edges: aisle -> item
    for a in active_aisles:
        u = aisle_to_node[a]
        for item in active_items:
            qty = aisles[a].get(item, 0)
            if qty > 0:
                v = item_to_node[item]
                e1 = Edge(u, v, qty, 0)
                e2 = Edge(v, u, 0, 0)
                e1.rev = e2
                e2.rev = e1
                adj[u].append(e1)
                adj[v].append(e2)
                
    # Edges: item -> order
    for o in active_orders:
        v = order_to_node[o]
        for item, qty in orders[o].items():
            u = item_to_node[item]
            e1 = Edge(u, v, qty, 0)
            e2 = Edge(v, u, 0, 0)
            e1.rev = e2
            e2.rev = e1
            adj[u].append(e1)
            adj[v].append(e2)
            
    # Edges: order -> t
    total_demand = 0
    for o in active_orders:
        u = order_to_node[o]
        v = t
        demand = sum(orders[o].values())
        total_demand += demand
        e1 = Edge(u, v, demand, 0)
        e2 = Edge(v, u, 0, 0)
        e1.rev = e2
        e2.rev = e1
        adj[u].append(e1)
        adj[v].append(e2)
        
    total_flow = 0
    
    while True:
        # Update costs for s -> aisle edges based on flow
        for a, edge in s_to_aisle_edges:
            if edge.flow > 0:
                edge.cost = 0
                edge.rev.cost = 0
            else:
                edge.cost = 1
                edge.rev.cost = -1
                
        # Dijkstra's algorithm with early exit when sink is reached
        dist = [float('inf')] * V
        parent_edge = [None] * V
        dist[0] = 0
        
        pq = [(0, 0)]
        found_sink = False
        while pq:
            d, u = heapq.heappop(pq)
            if u == t:
                found_sink = True
                break
            if d > dist[u]:
                continue
            for edge in adj[u]:
                res_cap = edge.cap - edge.flow
                if res_cap > 0:
                    weight = edge.cost
                    if dist[u] + weight < dist[edge.v]:
                        dist[edge.v] = dist[u] + weight
                        parent_edge[edge.v] = edge
                        heapq.heappush(pq, (dist[edge.v], edge.v))
                        
        if not found_sink or dist[t] == float('inf'):
            break # No path to sink
            
        curr = t
        bottleneck = float('inf')
        path_edges = []
        while curr != 0:
            edge = parent_edge[curr]
            path_edges.append(edge)
            bottleneck = min(bottleneck, edge.cap - edge.flow)
            curr = edge.u
            
        for edge in path_edges:
            edge.flow += bottleneck
            edge.rev.flow -= bottleneck
            
        total_flow += bottleneck
        
    if total_flow == total_demand:
        visited_aisles = []
        for a, edge in s_to_aisle_edges:
            if edge.flow > 0:
                visited_aisles.append(a)
        return visited_aisles
    else:
        return None

def solve_min_cost_max_flow(orders, aisles, LB, UB):
    # Precompute aisles containing each item
    aisles_by_item = {}
    for a_idx, aisle_map in enumerate(aisles):
        for item in aisle_map:
            if item not in aisles_by_item:
                aisles_by_item[item] = []
            aisles_by_item[item].append(a_idx)

    # Precompute total stock of each item in the entire warehouse
    warehouse_stock = {}
    for a_idx, aisle_map in enumerate(aisles):
        for item, qty in aisle_map.items():
            warehouse_stock[item] = warehouse_stock.get(item, 0) + qty

    # Precompute aisles associated with each order
    order_aisles = []
    for o_idx, order_map in enumerate(orders):
        a_set = set()
        for item in order_map:
            a_set.update(aisles_by_item.get(item, []))
        order_aisles.append(a_set)

    # Precompute total units per order
    order_units = [sum(order_map.values()) for order_map in orders]

    def greedy_aisles(O_prime):
        demand = {}
        for o in O_prime:
            for item, qty in orders[o].items():
                demand[item] = demand.get(item, 0) + qty
        
        remaining = {item: qty for item, qty in demand.items() if qty > 0}
        
        # Build candidate aisles once
        candidate_aisles = set()
        for item in remaining:
            candidate_aisles.update(aisles_by_item.get(item, []))
            
        A_prime = set()
        
        while remaining:
            best_a = -1
            best_score = 0
            
            for a in candidate_aisles:
                score = 0
                for item, qty_avail in aisles[a].items():
                    qty_needed = remaining.get(item, 0)
                    if qty_needed > 0:
                        score += min(qty_avail, qty_needed)
                if score > best_score:
                    best_score = score
                    best_a = a
            
            if best_a == -1:
                return None
            
            A_prime.add(best_a)
            candidate_aisles.remove(best_a)
            
            for item, qty_avail in aisles[best_a].items():
                if item in remaining:
                    satisfied = min(qty_avail, remaining[item])
                    remaining[item] -= satisfied
                    if remaining[item] <= 0:
                        del remaining[item]
                        
        return A_prime

    best_wave = None
    best_aisles = None
    best_obj = -1.0

    seeds = select_seeds(orders, order_units)

    for seed in seeds:
        O_prime = {seed}
        curr_units = order_units[seed]
        
        A_prime = greedy_aisles(O_prime)
        if A_prime is None:
            continue
        
        allocated_demand = {}
        for item, qty in orders[seed].items():
            allocated_demand[item] = qty
            
        active_aisle_stock = {}
        for a in A_prime:
            for item, qty in aisles[a].items():
                active_aisle_stock[item] = active_aisle_stock.get(item, 0) + qty

        candidates_need_update = True
        candidates = []
        candidate_idx = 0

        # We keep track of the best wave candidates found during the search
        seed_best_wave = O_prime.copy()
        seed_best_units = curr_units
        seed_best_aisles = A_prime.copy()
        seed_best_greedy_obj = curr_units / len(A_prime) if len(A_prime) > 0 else 0

        while curr_units < UB:
            if candidates_need_update:
                candidates = []
                for o in range(len(orders)):
                    if o in O_prime:
                        continue
                    if curr_units + order_units[o] > UB:
                        continue
                    
                    # Compute affinity metric
                    common_len = len(order_aisles[o].intersection(A_prime))
                    new_req_len = len(order_aisles[o]) - common_len
                    if new_req_len == 0:
                        affinity = 1e9 + common_len
                    else:
                        affinity = common_len / new_req_len
                    
                    candidates.append((affinity, o))
                candidates.sort(reverse=True, key=lambda x: x[0])
                candidate_idx = 0
                candidates_need_update = False
            
            if candidate_idx >= len(candidates):
                break
                
            _, o_candidate = candidates[candidate_idx]
            candidate_idx += 1
            
            if o_candidate in O_prime:
                continue
            if curr_units + order_units[o_candidate] > UB:
                continue
                
            # OPTIMIZATION: Check if this candidate can be satisfied by already active aisles
            needs_new_aisles = False
            for item, qty in orders[o_candidate].items():
                avail = active_aisle_stock.get(item, 0) - allocated_demand.get(item, 0)
                if avail < qty:
                    needs_new_aisles = True
                    break
            
            if not needs_new_aisles:
                # Satisfied without new aisles! Skip MCMF solver call entirely
                O_prime.add(o_candidate)
                curr_units += order_units[o_candidate]
                for item, qty in orders[o_candidate].items():
                    allocated_demand[item] = allocated_demand.get(item, 0) + qty
                
                if LB <= curr_units <= UB:
                    greedy_obj = curr_units / len(A_prime) if len(A_prime) > 0 else 0
                    if greedy_obj > seed_best_greedy_obj:
                        seed_best_greedy_obj = greedy_obj
                        seed_best_wave = O_prime.copy()
                        seed_best_units = curr_units
                        seed_best_aisles = A_prime.copy()
            else:
                # OPTIMIZATION: Check global feasibility before calling greedy_aisles
                is_globally_feasible = True
                for item, qty in orders[o_candidate].items():
                    if allocated_demand.get(item, 0) + qty > warehouse_stock.get(item, 0):
                        is_globally_feasible = False
                        break
                
                if not is_globally_feasible:
                    continue # Skip this candidate: physically impossible to satisfy
                
                # Needs new aisles: run greedy_aisles to find the new set of aisles
                O_prime_test = O_prime.copy()
                O_prime_test.add(o_candidate)
                
                A_prime_test = greedy_aisles(O_prime_test)
                if A_prime_test is not None:
                    O_prime = O_prime_test
                    A_prime = A_prime_test
                    curr_units += order_units[o_candidate]
                    
                    # Re-initialize incremental tracking dictionaries
                    allocated_demand = {}
                    for o_idx in O_prime:
                        for item, qty in orders[o_idx].items():
                            allocated_demand[item] = allocated_demand.get(item, 0) + qty
                            
                    active_aisle_stock = {}
                    for a in A_prime:
                        for item, qty in aisles[a].items():
                            active_aisle_stock[item] = active_aisle_stock.get(item, 0) + qty
                    
                    if LB <= curr_units <= UB:
                        greedy_obj = curr_units / len(A_prime) if len(A_prime) > 0 else 0
                        if greedy_obj > seed_best_greedy_obj:
                            seed_best_greedy_obj = greedy_obj
                            seed_best_wave = O_prime.copy()
                            seed_best_units = curr_units
                            seed_best_aisles = A_prime.copy()
                            
                    # A_prime changed! Candidates must be re-sorted based on new A_prime
                    candidates_need_update = True

        # Now, evaluate the best wave found for this seed using MCMF!
        if LB <= seed_best_units <= UB:
            A_prime_mcmf = solve_mcmf_for_wave(seed_best_wave, orders, aisles, aisles_by_item)
            if A_prime_mcmf is not None:
                obj = seed_best_units / len(A_prime_mcmf) if len(A_prime_mcmf) > 0 else 0
                if obj > best_obj:
                    best_obj = obj
                    best_wave = seed_best_wave.copy()
                    best_aisles = A_prime_mcmf

    return (list(best_wave), list(best_aisles)) if best_wave is not None else ([], [])
