class SLRParser:
    def __init__(self, generator):
        self.gen = generator
        self.action = generator.action_table
        self.goto = generator.goto_table
        self.productions = generator.grammar.productions

    def parse(self, tokens):
        stack = [0]
        cursor = 0
        
        print("\n[Parser] Iniciando Análise...")
        print(f"[Parser] Stack inicial: {stack}")
        
        while True:
            state = stack[-1]
            current_token = tokens[cursor]
            token_type = current_token['type']
            
            key = (state, token_type)
            
            if key in self.action:
                action_type, val = self.action[key]
                
                if action_type == 's': # SHIFT
                    print(f"[Parser] SHIFT -> estado {val} (Lendo: {current_token['value']})")
                    stack.append(val)
                    cursor += 1
                    
                elif action_type == 'r': # REDUCE
                    prod = self.productions[val]
                    print(f"[Parser] REDUCE -> regra {prod}")
                    
                    for _ in range(len(prod.body)):
                        stack.pop()
                        
                    top = stack[-1]
                    if (top, prod.head) in self.goto:
                        new_state = self.goto[(top, prod.head)]
                        stack.append(new_state)
                        print(f"[Parser] GOTO -> estado {new_state}")
                    else:
                        raise Exception("Erro de GOTO após reduce.")
                        
                elif action_type == 'acc':
                    print("[Parser] SUCESSO! Cadeia aceita.")
                    return True
            else:
                print(f"[Parser] ERRO! Estado {state}, esperava outra coisa, veio: {token_type}")
                return False
            
            print(f"[Parser] Stack: {stack}")