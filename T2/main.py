import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import sys
import os
import io
from contextlib import redirect_stdout

# Importações dos módulos lógicos
from src.grammar import Grammar
from src.slr_generator import SLRGenerator
from src.parser import SLRParser
from src.lexer import Lexer, SymbolTable

class SLRApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Gerador de Analisadores Sintáticos SLR (INE5421)")
        self.root.geometry("1000x700")
        
        # Estilos
        style = ttk.Style()
        style.theme_use('clam') # Tema mais limpo que o padrão

        # Variáveis de Controle
        self.slr_gen = None
        self.grammar = None

        # --- Layout Principal (Abas) ---
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(expand=True, fill='both', padx=10, pady=10)

        # Aba 1: Projeto (Gramática e Tabela)
        self.tab_design = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_design, text='1. Projeto da Gramática')
        self.setup_design_tab()

        # Aba 2: Execução (Parser)
        self.tab_exec = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_exec, text='2. Execução (Parser)')
        self.setup_exec_tab()

    def setup_design_tab(self):
        # Frame Esquerdo: Entrada da Gramática
        frame_left = ttk.LabelFrame(self.tab_design, text="Gramática (Formato: <S> ::= <A> b)")
        frame_left.pack(side='left', fill='both', expand=True, padx=5, pady=5)

        self.txt_grammar = scrolledtext.ScrolledText(frame_left, width=30, height=20)
        self.txt_grammar.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Gramática Padrão para facilitar
        default_grammar = "<E> ::= <E> + <T>\n<E> ::= <T>\n<T> ::= <T> * <F>\n<T> ::= <F>\n<F> ::= ( <E> )\n<F> ::= id"
        self.txt_grammar.insert(tk.END, default_grammar)

        btn_generate = ttk.Button(frame_left, text="Gerar Tabela SLR", command=self.generate_table)
        btn_generate.pack(fill='x', padx=5, pady=5)

        # Frame Direito: Visualização da Tabela SLR
        frame_right = ttk.LabelFrame(self.tab_design, text="Tabela de Análise SLR (Action & Goto)")
        frame_right.pack(side='right', fill='both', expand=True, padx=5, pady=5)

        # Treeview com Scrollbars
        self.tree_frame = ttk.Frame(frame_right)
        self.tree_frame.pack(fill='both', expand=True)
        
        self.tree = ttk.Treeview(self.tree_frame, show='headings')
        vsb = ttk.Scrollbar(self.tree_frame, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(self.tree_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        
        self.tree.grid(column=0, row=0, sticky='nsew')
        vsb.grid(column=1, row=0, sticky='ns')
        hsb.grid(column=0, row=1, sticky='ew')
        
        self.tree_frame.grid_columnconfigure(0, weight=1)
        self.tree_frame.grid_rowconfigure(0, weight=1)

    def setup_exec_tab(self):
        # Topo: Entrada de Código
        frame_top = ttk.Frame(self.tab_exec)
        frame_top.pack(fill='x', padx=5, pady=5)
        
        ttk.Label(frame_top, text="Sentença de Entrada:").pack(side='left')
        self.entry_input = ttk.Entry(frame_top, width=50)
        self.entry_input.pack(side='left', padx=5)
        self.entry_input.insert(0, "id * ( id + id )") # Exemplo padrão
        
        btn_run = ttk.Button(frame_top, text="Executar Análise", command=self.run_parser)
        btn_run.pack(side='left', padx=5)

        # Centro: Dividido entre Tokens e Log
        paned = ttk.PanedWindow(self.tab_exec, orient='horizontal')
        paned.pack(fill='both', expand=True, padx=5, pady=5)

        # Área de Tokens
        frame_tokens = ttk.LabelFrame(paned, text="Tokens Identificados (Léxico)")
        self.txt_tokens = scrolledtext.ScrolledText(frame_tokens, width=30, height=15)
        self.txt_tokens.pack(fill='both', expand=True)
        paned.add(frame_tokens)

        # Área de Log (Pilha)
        frame_log = ttk.LabelFrame(paned, text="Log de Execução (Pilha e Ações)")
        self.txt_log = scrolledtext.ScrolledText(frame_log, width=60, height=15, bg="#f0f0f0")
        self.txt_log.pack(fill='both', expand=True)
        paned.add(frame_log)

    def generate_table(self):
        grammar_text = self.txt_grammar.get("1.0", tk.END).strip()
        if not grammar_text:
            messagebox.showwarning("Aviso", "A gramática está vazia!")
            return

        # Salva gramática temporária
        with open("temp_grammar.txt", "w") as f:
            f.write(grammar_text)

        try:
            # Lógica de Negócio
            self.grammar = Grammar("temp_grammar.txt")
            self.slr_gen = SLRGenerator(self.grammar)
            self.slr_gen.build_table()
            
            # Atualiza Treeview
            self.update_table_view()
            
            messagebox.showinfo("Sucesso", "Tabela SLR gerada com sucesso! Você pode ir para a aba de Execução.")
            # Remove arquivo temp
            if os.path.exists("temp_grammar.txt"):
                os.remove("temp_grammar.txt")
                
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao processar gramática:\n{str(e)}")

    def update_table_view(self):
        # Limpa tabela anterior
        for col in self.tree['columns']:
            self.tree.heading(col, text='') 
        self.tree.delete(*self.tree.get_children())

        # Define colunas: Estado | Terminais | $ | Não-Terminais
        terminals = sorted(list(self.grammar.terminals)) + ['$']
        non_terminals = sorted(list(self.grammar.non_terminals))
        # Removemos o S' (aumentado) da visualização se desejar, mas ele é útil no Goto
        
        columns = ['Estado'] + terminals + non_terminals
        self.tree['columns'] = columns
        
        # Configura cabeçalhos
        self.tree.heading('Estado', text='Estado')
        self.tree.column('Estado', width=60, anchor='center')
        
        for col in terminals:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=60, anchor='center')
            
        for col in non_terminals:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=60, anchor='center')

        # Preenche Linhas (Estados)
        num_states = len(self.slr_gen.canonical_collection)
        
        for i in range(num_states):
            row_data = [str(i)]
            
            # Preenche Actions
            for term in terminals:
                key = (i, term)
                if key in self.slr_gen.action_table:
                    action, val = self.slr_gen.action_table[key]
                    if action == 's':
                        cell = f"s{val}"
                    elif action == 'r':
                        cell = f"r{val}"
                    elif action == 'acc':
                        cell = "ACC"
                    else:
                        cell = ""
                else:
                    cell = ""
                row_data.append(cell)
            
            # Preenche Gotos
            for nt in non_terminals:
                key = (i, nt)
                if key in self.slr_gen.goto_table:
                    cell = str(self.slr_gen.goto_table[key])
                else:
                    cell = ""
                row_data.append(cell)
            
            self.tree.insert('', tk.END, values=row_data)

    def run_parser(self):
        if not self.slr_gen:
            messagebox.showwarning("Aviso", "Gere a tabela SLR na aba 1 primeiro.")
            return

        input_text = self.entry_input.get()
        
        # 1. Análise Léxica
        st = SymbolTable()
        lexer = Lexer(input_text, st)
        try:
            tokens = lexer.tokenize()
        except Exception as e:
            messagebox.showerror("Erro Léxico", str(e))
            return

        # Exibir Tokens
        self.txt_tokens.delete("1.0", tk.END)
        for t in tokens:
            self.txt_tokens.insert(tk.END, str(t) + "\n")

        # 2. Análise Sintática (Capturando output para o Log)
        parser = SLRParser(self.slr_gen)
        
        # Truque para redirecionar o print do parser.py para a GUI
        f = io.StringIO()
        success = False
        error_msg = ""
        
        with redirect_stdout(f):
            try:
                success = parser.parse(tokens)
            except Exception as e:
                print(f"\nEXCEÇÃO: {e}")
                error_msg = str(e)

        log_content = f.getvalue()
        
        # Exibir Log
        self.txt_log.delete("1.0", tk.END)
        self.txt_log.insert(tk.END, log_content)
        
        if success:
            self.txt_log.insert(tk.END, "\nRESULTADO: CADEIA ACEITA!")
            self.txt_log.configure(fg="black") # Reset cor
        else:
            self.txt_log.insert(tk.END, f"\nRESULTADO: ERRO SINTÁTICO.\n{error_msg}")
            self.txt_log.configure(fg="red") # Texto vermelho se errar

if __name__ == "__main__":
    root = tk.Tk()
    app = SLRApp(root)
    root.mainloop()