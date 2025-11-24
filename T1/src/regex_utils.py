# src/regex_utils.py
def expand_ranges(regex):
    """
    Expande [a-z] para (a|b|...|z).
    Trata escapes dentro e fora dos colchetes.
    """
    res = ""
    i = 0
    n = len(regex)
    
    while i < n:
        # Se for escape (\), copia literalmente para não confundir colchetes
        if regex[i] == '\\':
            if i + 1 < n:
                res += regex[i] + regex[i+1]
                i += 2
                continue
            else:
                res += regex[i]
                i += 1
                continue

        if regex[i] == '[':
            j = i + 1
            # Busca o fecha colchetes ']' (ignorando escapes)
            while j < n:
                if regex[j] == ']' and regex[j-1] != '\\':
                    break
                j += 1
            
            if j < n:
                content = regex[i+1:j]
                expanded = []
                k = 0
                while k < len(content):
                    # Checa range X-Y
                    if k+2 < len(content) and content[k+1] == '-':
                        start_char = content[k]
                        end_char = content[k+2]
                        
                        # Range Numérico
                        if start_char.isdigit() and end_char.isdigit():
                            for val in range(int(start_char), int(end_char)+1):
                                expanded.append(str(val))
                        # Range Alfabético
                        elif start_char.isalpha() and end_char.isalpha():
                            for val in range(ord(start_char), ord(end_char)+1):
                                expanded.append(chr(val))
                        else:
                            # Caso falhe (ex: 0-z), trata como literais
                            expanded.append(start_char)
                            expanded.append('-')
                            expanded.append(end_char)
                        k += 3
                    else:
                        # Caractere literal simples (com tratamento de escape simples)
                        if content[k] == '\\' and k+1 < len(content):
                            expanded.append(content[k+1]) # Pega o char real
                            k += 2
                        else:
                            expanded.append(content[k])
                            k += 1
                
                # Reconstrói como (a|b|c|...)
                if expanded:
                    res += "(" + "|".join(expanded) + ")"
                else:
                    res += "" # Colchete vazio
                    
                i = j + 1
                continue
        
        res += regex[i]
        i += 1
    return res

def add_concat_symbols(regex):
    """
    Adiciona '.' (concatenação) explicitamente.
    Ex: (a|b)c -> (a|b).c
    """
    res = ""
    i = 0
    n = len(regex)
    
    # Operadores que NÃO causam concatenação DEPOIS deles
    ops_after = set(['(', '|'])
    # Operadores que NÃO aceitam concatenação ANTES deles
    ops_before = set(['*', '+', '?', ')', '|'])

    while i < n:
        c = regex[i]
        
        # Copia escape
        if c == '\\':
            if i + 1 < n:
                res += c + regex[i+1]
                # Verifica concat após o literal escapado
                if i + 2 < n:
                    if regex[i+2] not in ops_before:
                        res += '.'
                i += 2
                continue
        
        res += c
        
        # Lógica de concatenação padrão
        if i + 1 < n:
            next_c = regex[i+1]
            curr_c = c
            
            if curr_c not in ops_after and next_c not in ops_before:
                res += '.'
                
        i += 1
    return res

def regex_to_postfix(regex):
    regex = expand_ranges(regex)
    regex = add_concat_symbols(regex)
    
    postfix = ""
    stack = []
    # Precedencia: Closure > Concat > Union
    prec = {'*': 3, '+': 3, '?': 3, '.': 2, '|': 1, '(': 0}
    
    i = 0
    n = len(regex)
    
    while i < n:
        c = regex[i]
        
        # TRATAMENTO DE ESCAPE
        if c == '\\':
            if i + 1 < n:
                # Mantém o escape no postfix para o NFA saber que é literal
                postfix += '\\' + regex[i+1]
                i += 2
                continue
        
        if c == '(':
            stack.append(c)
        elif c == ')':
            while stack and stack[-1] != '(':
                postfix += stack.pop()
            stack.pop() # Remove '('
        elif c in prec:
            while stack and stack[-1] in prec and prec[c] <= prec[stack[-1]]:
                postfix += stack.pop()
            stack.append(c)
        else:
            # Qualquer outro char é literal
            postfix += c
            
        i += 1
            
    while stack:
        postfix += stack.pop()
        
    return postfix