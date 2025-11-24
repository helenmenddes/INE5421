# src/lexer.py
from src.automata import DFA

class Lexer:
    def __init__(self, dfa_table: DFA):
        self.dfa_table = dfa_table
        self.source_text = ""
        self.current_pos = 0

    def load_source_text(self, source_text):
        self.source_text = source_text
        self.current_pos = 0

    def run(self):
        """
        Executa a análise léxica retornando lista de tuplas (lexema, tipo).
        Versão Otimizada: Remove loops desnecessários de busca de estado.
        """
        tokens = []
        text = self.source_text
        
        while self.current_pos < len(text):
            char = text[self.current_pos]

            # Ignora espaços em branco se o automato NÃO tiver transição para eles
            # (Se tiver regra 'ws: [ ]+', o automato vai consumir, então não pulamos aqui)
            if char.isspace():
                if char not in self.dfa_table.start_state.transitions:
                    self.current_pos += 1
                    continue

            # --- ALGORITMO MAXIMAL MUNCH ---
            # Tenta consumir o maior número possível de caracteres
            current_state = self.dfa_table.start_state
            last_accept_state = None
            last_match_pos = -1
            
            temp_pos = self.current_pos
            
            while temp_pos < len(text):
                c = text[temp_pos]
                
                # Busca O(1) - Instantânea
                if c in current_state.transitions:
                    # Pega o próximo estado (como é determinístico, só tem 1 destino)
                    next_state = list(current_state.transitions[c])[0]
                    current_state = next_state
                    
                    # Se for estado final, salvamos como candidato a token
                    if current_state.is_final:
                        last_accept_state = current_state
                        last_match_pos = temp_pos
                    
                    temp_pos += 1
                else:
                    # Sem transição para o caractere 'c', o token acabou aqui.
                    break 
            
            # --- ANÁLISE DO RESULTADO ---
            if last_accept_state:
                # Sucesso: Encontramos um token válido
                lexeme = text[self.current_pos : last_match_pos + 1]
                token_type = last_accept_state.final_token_type
                tokens.append((lexeme, token_type))
                
                # Avança a posição principal para depois do token encontrado
                self.current_pos = last_match_pos + 1
            
            else:
                # Erro: O automato não aceitou nada a partir daqui
                invalid_char = text[self.current_pos]
                tokens.append((invalid_char, "erro!")) # Formato pedido no PDF
                self.current_pos += 1

        return tokens