# src/lexer_generator.py
from src.automata import State, NFA, DFA, EPSILON
from src.regex_utils import regex_to_postfix

class LexerGenerator:
    def __init__(self):
        self.definitions = {}
        self.priority_list = [] # Armazena nomes na ordem de definição

    def parse_definitions(self, filepath):
        self.definitions = {}
        self.priority_list = []
        with open(filepath, 'r') as f:
            for line in f:
                line = line.strip()
                if not line: continue
                if ':' in line:
                    name, regex = line.split(':', 1)
                    name = name.strip()
                    self.definitions[name] = regex.strip()
                    self.priority_list.append(name) # Salva a prioridade (0 = mais alta)
        return self.definitions

    def generate_lexer_table(self):
        if not self.definitions: return None
        
        individual_dfas = []
        
        for name, regex in self.definitions.items():
            postfix = regex_to_postfix(regex)
            nfa = self.regex_to_nfa(postfix)
            # NFA -> DFA -> MinDFA
            dfa = self.determinize(nfa)
            min_dfa = self.minimize(dfa)
            
            # Marca o token nos estados finais
            for s in min_dfa.final_states:
                s.final_token_type = name
            
            individual_dfas.append(min_dfa)

        combined_nfa = self.union_automata(individual_dfas)
        final_dfa = self.determinize(combined_nfa) # Determinização resolve conflitos de prioridade
        
        return final_dfa

    # --- ALGORITMOS ---
    
    # (Mantenha regex_to_nfa IDÊNTICO ao seu arquivo original)
    
    def regex_to_nfa(self, postfix):
        stack = []
        i = 0
        n = len(postfix)

        while i < n:
            char = postfix[i]

            if char == '.':
                n2 = stack.pop(); n1 = stack.pop()
                f1 = n1.final_states.pop()
                f1.add_transition(EPSILON, n2.start_state)
                f1.is_final = False
                n1.final_states = n2.final_states
                n1.states.update(n2.states)
                stack.append(n1)

            elif char == '|':
                n2 = stack.pop(); n1 = stack.pop()
                start = State(); end = State(is_final=True)
                start.add_transition(EPSILON, n1.start_state)
                start.add_transition(EPSILON, n2.start_state)
                f1 = n1.final_states.pop(); f1.add_transition(EPSILON, end); f1.is_final = False
                f2 = n2.final_states.pop(); f2.add_transition(EPSILON, end); f2.is_final = False
                n_new = NFA(start, end)
                n_new.states.update(n1.states); n_new.states.update(n2.states)
                stack.append(n_new)

            elif char in '*+?':
                n1 = stack.pop()
                start = State(); end = State(is_final=True)
                start.add_transition(EPSILON, n1.start_state)
                if char == '*':
                    start.add_transition(EPSILON, end)
                old = n1.final_states.pop()
                old.add_transition(EPSILON, n1.start_state)
                old.add_transition(EPSILON, end)
                old.is_final = False
                n1.start_state = start
                n1.final_states = { end }
                n1.states.add(start); n1.states.add(end)
                stack.append(n1)

            else:
                # LITERAL (com escape)
                if char == '\\':
                    literal = postfix[i+1]
                    i += 1
                else:
                    literal = char

                start = State()
                end = State(is_final=True)
                start.add_transition(literal, end)
                stack.append(NFA(start, end))

            i += 1

        return stack.pop() if stack else None


    def determinize(self, nfa):
        def epsilon_closure(states):
            stack = list(states); closure = set(states)
            while stack:
                s = stack.pop()
                if EPSILON in s.transitions:
                    for next_s in s.transitions[EPSILON]:
                        if next_s not in closure:
                            closure.add(next_s); stack.append(next_s)
            return closure

        alphabet = nfa.get_alphabet()
        start_closure = epsilon_closure({nfa.start_state})
        states_map = {}; worklist = [start_closure]
        dfa = DFA(); dfa_start = State()
        dfa.start_state = dfa_start; states_map[frozenset(start_closure)] = dfa_start; dfa.states.add(dfa_start)
        
        self._check_final(start_closure, dfa_start)

        while worklist:
            current_set = worklist.pop(0)
            current_dfa_state = states_map[frozenset(current_set)]
            
            for char in alphabet:
                next_set = set()
                for s in current_set:
                    if char in s.transitions:
                        next_set.update(s.transitions[char])
                if not next_set: continue
                next_closure = epsilon_closure(next_set)
                frozen_closure = frozenset(next_closure)
                if frozen_closure not in states_map:
                    new_state = State()
                    states_map[frozen_closure] = new_state
                    dfa.states.add(new_state)
                    self._check_final(next_closure, new_state)
                    worklist.append(next_closure)
                current_dfa_state.add_transition(char, states_map[frozen_closure])
        
        dfa.final_states = {s for s in dfa.states if s.is_final}
        return dfa

    def _check_final(self, nfa_states, dfa_state):
        # LÓGICA DE PRIORIDADE CORRIGIDA
        potential_tokens = []
        for s in nfa_states:
            if s.is_final:
                dfa_state.is_final = True
                if s.final_token_type:
                    potential_tokens.append(s.final_token_type)
        
        if potential_tokens:
            # Ordena com base no self.priority_list (índice menor = prioridade maior)
            try:
                potential_tokens.sort(key=lambda t: self.priority_list.index(t))
                dfa_state.final_token_type = potential_tokens[0]
            except ValueError:
                dfa_state.final_token_type = potential_tokens[0]

    # (Mantenha minimize IDÊNTICO ao original)
    def minimize(self, dfa):
        alphabet = dfa.get_alphabet()
        partitions = []
        finals_by_type = {}; non_finals = set()
        for s in dfa.states:
            if s.is_final:
                t = s.final_token_type
                if t not in finals_by_type: finals_by_type[t] = set()
                finals_by_type[t].add(s)
            else: non_finals.add(s)
        if non_finals: partitions.append(non_finals)
        for t in finals_by_type: partitions.append(finals_by_type[t])
            
        while True:
            new_partitions = []
            for group in partitions:
                if len(group) <= 1: new_partitions.append(group); continue
                subgroups = {} 
                for state in group:
                    signature = []
                    for char in sorted(list(alphabet)):
                        target = None
                        if char in state.transitions:
                            target_state = list(state.transitions[char])[0]
                            for i, p in enumerate(partitions):
                                if target_state in p: target = i; break
                        signature.append((char, target))
                    signature = tuple(signature)
                    if signature not in subgroups: subgroups[signature] = set()
                    subgroups[signature].add(state)
                for sub in subgroups.values(): new_partitions.append(sub)
            if len(new_partitions) == len(partitions): break
            partitions = new_partitions
            
        new_dfa = DFA(); old_to_new = {}
        for group in partitions:
            rep = list(group)[0]
            new_s = State(rep.is_final, rep.final_token_type)
            new_dfa.states.add(new_s)
            for old in group: old_to_new[old] = new_s
        new_dfa.start_state = old_to_new[dfa.start_state]
        new_dfa.final_states = {s for s in new_dfa.states if s.is_final}
        for old_s, new_s in old_to_new.items():
            for char, targets in old_s.transitions.items():
                if not targets: continue
                target = list(targets)[0]
                new_target = old_to_new[target]
                new_s.add_transition(char, new_target)
        return new_dfa

    # (Mantenha union_automata IDÊNTICO)
    def union_automata(self, automata_list):
        if not automata_list: return NFA(State(), State(True))
        new_start = State()
        combined = NFA(new_start, State())
        combined.states = {new_start}
        combined.final_states = set()
        for aut in automata_list:
            new_start.add_transition(EPSILON, aut.start_state)
            combined.states.update(aut.states)
            combined.final_states.update(aut.final_states)
        return combined