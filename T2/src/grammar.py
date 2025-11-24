class Production:
    def __init__(self, head, body):
        self.head = head
        self.body = body  # Lista de símbolos

    def __repr__(self):
        return f"{self.head} -> {' '.join(self.body)}"

    def __eq__(self, other):
        return self.head == other.head and self.body == other.body

    def __hash__(self):
        return hash((self.head, tuple(self.body)))

class Grammar:
    def __init__(self, filepath):
        self.productions = []
        self.terminals = set()
        self.non_terminals = set()
        self.start_symbol = None
        self.load_grammar(filepath)

    def load_grammar(self, filepath):
        try:
            with open(filepath, 'r') as f:
                lines = f.readlines()
        except FileNotFoundError:
            raise Exception(f"Arquivo de gramática não encontrado: {filepath}")
            
        for line in lines:
            line = line.strip()
            if not line: continue
            
            if "::=" in line:
                head, body_str = line.split("::=")
                head = head.strip().replace("<", "").replace(">", "")
                
                if self.start_symbol is None:
                    self.start_symbol = head
                
                self.non_terminals.add(head)
                
                body_parts = body_str.strip().split()
                clean_body = []
                for part in body_parts:
                    if part.startswith("<") and part.endswith(">"):
                        nt = part.replace("<", "").replace(">", "")
                        self.non_terminals.add(nt)
                        clean_body.append(nt)
                    else:
                        self.terminals.add(part)
                        clean_body.append(part)
                
                self.productions.append(Production(head, clean_body))

    def get_productions_for(self, non_terminal):
        return [p for p in self.productions if p.head == non_terminal]