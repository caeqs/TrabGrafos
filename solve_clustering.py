import random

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

def solve_clustering(orders, aisles, LB, UB):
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
        """
        Greedy aisle selection subroutine for a fixed set of orders O_prime.
        Selects a minimal set of aisles to cover the demand of the orders.
        """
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
                return None # Infeasible (insufficient warehouse stock)
            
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
        
        # Initialize tracking for incremental bypass
        allocated_demand = {}
        for item, qty in orders[seed].items():
            allocated_demand[item] = qty
            
        active_aisle_stock = {}
        for a in A_prime:
            for item, qty in aisles[a].items():
                active_aisle_stock[item] = active_aisle_stock.get(item, 0) + qty
        
        # If the seed order alone satisfies the LB, it is a candidate
        if LB <= curr_units <= UB:
            obj = curr_units / len(A_prime) if len(A_prime) > 0 else 0
            if obj > best_obj:
                best_obj = obj
                best_wave = O_prime.copy()
                best_aisles = A_prime.copy()

        candidates_need_update = True
        candidates = []
        candidate_idx = 0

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
                # Satisfied without new aisles! Skip greedy_aisles call entirely
                O_prime.add(o_candidate)
                curr_units += order_units[o_candidate]
                for item, qty in orders[o_candidate].items():
                    allocated_demand[item] = allocated_demand.get(item, 0) + qty
                
                if LB <= curr_units <= UB:
                    obj = curr_units / len(A_prime) if len(A_prime) > 0 else 0
                    if obj > best_obj:
                        best_obj = obj
                        best_wave = O_prime.copy()
                        best_aisles = A_prime.copy()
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
                        obj = curr_units / len(A_prime) if len(A_prime) > 0 else 0
                        if obj > best_obj:
                            best_obj = obj
                            best_wave = O_prime.copy()
                            best_aisles = A_prime.copy()
                            
                    # A_prime changed! Candidates must be re-sorted based on new A_prime
                    candidates_need_update = True

    return (list(best_wave), list(best_aisles)) if best_wave is not None else ([], [])
