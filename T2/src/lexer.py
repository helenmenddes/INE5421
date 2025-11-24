class SymbolTable:
    def __init__(self):
        self.table = {}
        self.next_address = 0
        self.reserved = {'if': 'PR', 'while': 'PR', 'int': 'PR'} 

    def get_or_add(self, lexeme):
        if lexeme in self.reserved:
            return lexeme, "PR"
        
        if lexeme in self.table:
            return "id", self.table[lexeme]
        
        self.table[lexeme] = self.next_address
        addr = self.next_address
        self.next_address += 10 
        return "id", addr

class Lexer:
    def __init__(self, input_text, symbol_table):
        # Pré-processamento simples para separar operadores
        clean_text = input_text.replace("(", " ( ").replace(")", " ) ")
        clean_text = clean_text.replace("+", " + ").replace("*", " * ")
        self.tokens = clean_text.split()
        self.tokens.append("$") 
        self.st = symbol_table

    def tokenize(self):
        result = []
        for t in self.tokens:
            if t in ['+', '*', '(', ')', '$']:
                result.append({'type': t, 'value': t})
            elif t.isdigit():
                 result.append({'type': 'num', 'value': t})
            else:
                tipo, valor = self.st.get_or_add(t)
                # Se for PR, o tipo é o próprio lexema. Se for variável, tipo é 'id'
                token_type = t if valor == "PR" else "id"
                result.append({'type': token_type, 'value': f"<{tipo}, {valor}>"})
        return result