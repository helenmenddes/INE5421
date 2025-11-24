from src.grammar import Production

class SLRGenerator:
    def __init__(self, grammar):
        self.grammar = grammar
        self.augmented_start = f"{grammar.start_symbol}'"
        # Adiciona S' -> S no início
        self.grammar.productions.insert(0, Production(self.augmented_start, [grammar.start_symbol]))
        self.grammar.non_terminals.add(self.augmented_start)
        
        self.first = {}
        self.follow = {}
        self.canonical_collection = []
        self.action_table = {}
        self.goto_table = {}

    def compute_first(self):
        for t in self.grammar.terminals:
            self.first[t] = {t}
        for nt in self.grammar.non_terminals:
            self.first[nt] = set()
        
        change = True
        while change:
            change = False
            for prod in self.grammar.productions:
                head = prod.head
                if not prod.body: continue
                
                symbol = prod.body[0]
                if symbol in self.grammar.terminals:
                    if symbol not in self.first[head]:
                        self.first[head].add(symbol)
                        change = True
                elif symbol in self.grammar.non_terminals:
                    for f in self.first[symbol]:
                        if f not in self.first[head]:
                            self.first[head].add(f)
                            change = True

    def compute_follow(self):
        for nt in self.grammar.non_terminals:
            self.follow[nt] = set()
        self.follow[self.augmented_start].add('$') 
        
        change = True
        while change:
            change = False
            for prod in self.grammar.productions:
                for i, symbol in enumerate(prod.body):
                    if symbol in self.grammar.non_terminals:
                        if i + 1 < len(prod.body):
                            beta = prod.body[i+1]
                            if beta in self.grammar.terminals:
                                to_add = {beta}
                            else:
                                to_add = self.first[beta]
                            
                            for x in to_add:
                                if x not in self.follow[symbol]:
                                    self.follow[symbol].add(x)
                                    change = True
                        if i + 1 == len(prod.body):
                             for x in self.follow[prod.head]:
                                if x not in self.follow[symbol]:
                                    self.follow[symbol].add(x)
                                    change = True

    def closure(self, items):
        current_items = set(items)
        while True:
            new_items = set()
            for (prod, dot_pos) in current_items:
                if dot_pos < len(prod.body):
                    symbol = prod.body[dot_pos]
                    if symbol in self.grammar.non_terminals:
                        for derived_prod in self.grammar.get_productions_for(symbol):
                            item = (derived_prod, 0)
                            if item not in current_items:
                                new_items.add(item)
            if not new_items:
                break
            current_items.update(new_items)
        return frozenset(current_items)

    def goto(self, items, symbol):
        next_items = set()
        for (prod, dot_pos) in items:
            if dot_pos < len(prod.body) and prod.body[dot_pos] == symbol:
                next_items.add((prod, dot_pos + 1))
        return self.closure(next_items)

    def build_canonical_collection(self):
        start_prod = self.grammar.get_productions_for(self.augmented_start)[0]
        initial_item = (start_prod, 0)
        initial_set = self.closure({initial_item})
        
        self.canonical_collection = [initial_set]
        
        while True:
            new_sets_added = False
            for i, item_set in enumerate(self.canonical_collection):
                symbols = set()
                for (prod, dot) in item_set:
                    if dot < len(prod.body):
                        symbols.add(prod.body[dot])
                
                for sym in symbols:
                    goto_set = self.goto(item_set, sym)
                    if goto_set and goto_set not in self.canonical_collection:
                        self.canonical_collection.append(goto_set)
                        new_sets_added = True
            if not new_sets_added:
                break

    def build_table(self):
        self.compute_first()
        self.compute_follow()
        self.build_canonical_collection()
        states = self.canonical_collection
        
        for i, state in enumerate(states):
            for (prod, dot) in state:
                if dot < len(prod.body):
                    a = prod.body[dot]
                    if a in self.grammar.terminals:
                        j_set = self.goto(state, a)
                        if j_set in states:
                            j = states.index(j_set)
                            self.action_table[(i, a)] = ('s', j)
                elif dot == len(prod.body):
                    if prod.head == self.augmented_start:
                        self.action_table[(i, '$')] = ('acc', 0)
                    else:
                        prod_idx = self.grammar.productions.index(prod)
                        for a in self.follow[prod.head]:
                            self.action_table[(i, a)] = ('r', prod_idx)

            for nt in self.grammar.non_terminals:
                j_set = self.goto(state, nt)
                if j_set in states:
                    j = states.index(j_set)
                    self.goto_table[(i, nt)] = j