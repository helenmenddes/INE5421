# src/automata.py
"""
Define as classes base para Estados, NFA e DFA.
Inclui lógica de visualização e exportação de dados para GUI.
"""

EPSILON = '&'

class State:
    _id_counter = 0

    def __init__(self, is_final=False, final_token_type=None):
        self.id = State._id_counter
        State._id_counter += 1
        self.transitions = {} 
        self.is_final = is_final
        self.final_token_type = final_token_type

    def add_transition(self, symbol, to_state):
        if symbol not in self.transitions:
            self.transitions[symbol] = set()
        self.transitions[symbol].add(to_state)

    def __repr__(self):
        return f"S{self.id}"


class Automaton:
    def __init__(self):
        self.start_state = None
        self.states = set()
        self.final_states = set()
        self.alphabet = set()

    def get_alphabet(self):
        alphabet = set()
        for s in self.states:
            for symbol in s.transitions.keys():
                if symbol != EPSILON:
                    alphabet.add(symbol)
        return alphabet

    def _group_transitions(self, transitions):
        groups = {}
        for char, targets in transitions.items():
            target_key = tuple(sorted(list(targets), key=lambda s: s.id))
            if target_key not in groups:
                groups[target_key] = []
            groups[target_key].append(char)
        return groups

    def _format_char_ranges(self, chars):
        if not chars: return ""
        chars.sort()
        ranges = []
        start = chars[0]
        prev = chars[0]
        
        for i in range(1, len(chars)):
            curr = chars[i]
            if len(curr) == 1 and len(prev) == 1 and ord(curr) == ord(prev) + 1:
                prev = curr
            else:
                if start == prev: ranges.append(start)
                else: ranges.append(f"{start}-{prev}")
                start = curr
                prev = curr
        
        if start == prev: ranges.append(start)
        else: ranges.append(f"{start}-{prev}")
        return ", ".join(ranges)

    def get_table_data(self):
        """
        Retorna uma lista de tuplas com os dados prontos para a Tabela (GUI).
        Formato: [(Estado, Final?, Tipo, Transições), ...]
        """
        rows = []
        sorted_states = sorted(list(self.states), key=lambda s: s.id)
        
        for state in sorted_states:
            final_str = "Sim" if state.is_final else "Não"
            token_str = state.final_token_type if state.final_token_type else "-"
            
            grouped = self._group_transitions(state.transitions)
            trans_strs = []
            
            for targets_tuple, chars in grouped.items():
                keys_str = self._format_char_ranges(chars)
                targets_str = ",".join([str(t) for t in targets_tuple])
                
                if len(chars) > 1:
                    trans_strs.append(f"[{keys_str}] -> {{{targets_str}}}")
                else:
                    trans_strs.append(f"'{keys_str}' -> {{{targets_str}}}")
            
            full_trans = " | ".join(trans_strs)
            
            # Tupla de dados para a GUI
            rows.append((str(state), final_str, token_str, full_trans))
            
        return rows

    def visualize_str(self):
        """Gera string para o terminal baseada nos dados estruturados."""
        data = self.get_table_data()
        res = [f"{'Estado':<8} {'Final?':<8} {'Tipo':<12} {'Transições'}", "-" * 80]
        for row in data:
            res.append(f"{row[0]:<8} {row[1]:<8} {row[2]:<12} {row[3]}")
        return "\n".join(res)

    def visualize(self, title=""):
        print(f"\n--- {title} ---")
        print(self.visualize_str())

class NFA(Automaton):
    def __init__(self, start_state, final_state):
        super().__init__()
        self.start_state = start_state
        self.final_states = {final_state}
        self.states = {start_state, final_state}
        final_state.is_final = True

class DFA(Automaton):
    pass