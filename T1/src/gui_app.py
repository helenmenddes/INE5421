# src/gui_app.py
import tkinter as tk
from tkinter import ttk, scrolledtext
import os
from src.lexer_generator import LexerGenerator
from src.lexer import Lexer

class LexerApp(tk.Tk):
    def __init__(self, test_battery):
        super().__init__()
        self.title("Gerador de Analisadores Léxicos (INE5421)")
        self.geometry("1100x750")
        
        style = ttk.Style()
        style.configure("Treeview", font=('Arial', 10), rowheight=25)
        style.configure("Treeview.Heading", font=('Arial', 10, 'bold'))
        
        self.test_battery = test_battery
        
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(expand=True, fill='both', padx=10, pady=10)
        
        for name, def_file, src_file, _ in self.test_battery:
            self.create_test_tab(name, def_file, src_file)

    def create_test_tab(self, title, def_file, src_file):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text=title)
        
        paned = ttk.PanedWindow(tab, orient=tk.HORIZONTAL)
        paned.pack(expand=True, fill='both', padx=5, pady=5)
        
        # --- Frame Esquerdo (Inputs) ---
        left_frame = ttk.Frame(paned)
        paned.add(left_frame, weight=1)
        
        ttk.Label(left_frame, text="Definições (ER):", font=('bold')).pack(anchor='w')
        txt_def = scrolledtext.ScrolledText(left_frame, height=8)
        txt_def.pack(fill='x', padx=5, pady=5)
        if os.path.exists(def_file):
            with open(def_file, 'r') as f: txt_def.insert('1.0', f.read())
            
        ttk.Label(left_frame, text="Código Fonte:", font=('bold')).pack(anchor='w')
        txt_src = scrolledtext.ScrolledText(left_frame, height=8)
        txt_src.pack(fill='x', padx=5, pady=5)
        if os.path.exists(src_file):
            with open(src_file, 'r') as f: txt_src.insert('1.0', f.read())

        # --- Frame Direito (Saídas) ---
        right_frame = ttk.Frame(paned)
        paned.add(right_frame, weight=3)
        
        ttk.Label(right_frame, text="Tabela Léxica (AFD Gerado):", font=('bold')).pack(anchor='w')
        
        table_frame = ttk.Frame(right_frame)
        table_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        columns = ("estado", "final", "tipo", "transicoes")
        tree = ttk.Treeview(table_frame, columns=columns, show='headings', selectmode='browse')
        
        tree.heading("estado", text="Estado")
        tree.heading("final", text="Final?")
        tree.heading("tipo", text="Token")
        tree.heading("transicoes", text="Transições (Agrupadas)")
        
        tree.column("estado", width=60, anchor='center')
        tree.column("final", width=50, anchor='center')
        tree.column("tipo", width=80, anchor='center')
        tree.column("transicoes", width=400, anchor='w')
        
        vsb = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=vsb.set)
        
        tree.pack(side='left', fill='both', expand=True)
        vsb.pack(side='right', fill='y')
        
        tree.tag_configure('odd', background='white')
        tree.tag_configure('even', background='#f0f0f0')
        
        ttk.Label(right_frame, text="Tokens Encontrados:", font=('bold')).pack(anchor='w')
        txt_tokens = scrolledtext.ScrolledText(right_frame, height=8)
        txt_tokens.pack(fill='both', expand=True, padx=5, pady=5)
        
        txt_log = ttk.Label(left_frame, text="Status: Aguardando...", foreground="blue")
        txt_log.pack(pady=5)
        
        # CORREÇÃO: Passamos o CONTEÚDO do texto de definição também
        btn = ttk.Button(left_frame, text="Salvar, Gerar e Executar", 
                         command=lambda: self.run_test(def_file, 
                                                       txt_def.get('1.0', tk.END), # Pega o texto da ER
                                                       txt_src.get('1.0', tk.END), # Pega o texto do fonte
                                                       txt_log, tree, txt_tokens))
        btn.pack(pady=10)

    def run_test(self, def_path, def_content, source_text, lbl_status, tree_widget, txt_tokens):
        # 1. Limpa a UI
        for item in tree_widget.get_children():
            tree_widget.delete(item)
        txt_tokens.delete('1.0', tk.END)
        
        lbl_status.config(text="Processando...", foreground="orange")
        self.update()
        
        try:
            # 2. SALVA O ARQUIVO DE DEFINIÇÃO COM O QUE ESTÁ NA TELA
            # Isso garante que a barra invertida (\) que você digitou seja usada!
            with open(def_path, 'w') as f:
                f.write(def_content)

            # 3. Gera o analisador
            gen = LexerGenerator()
            gen.parse_definitions(def_path)
            dfa = gen.generate_lexer_table()
            
            if not dfa:
                lbl_status.config(text="Erro: Falha ao gerar DFA.", foreground="red")
                return

            # 4. Preenche Tabela
            data_rows = dfa.get_table_data()
            for i, row in enumerate(data_rows):
                tag = 'even' if i % 2 == 0 else 'odd'
                tree_widget.insert("", "end", values=row, tags=(tag,))
            
            # 5. Executa Lexer (versão otimizada)
            lexer = Lexer(dfa)
            lexer.load_source_text(source_text)
            tokens = lexer.run()
            
            for lex, tipo in tokens:
                txt_tokens.insert(tk.END, f"<{lex}, {tipo}>\n")
                
            lbl_status.config(text=f"Sucesso! {len(tokens)} tokens.", foreground="green")
            
        except Exception as e:
            import traceback
            traceback.print_exc()
            lbl_status.config(text=f"Erro: {str(e)}", foreground="red")

def run_gui(battery):
    app = LexerApp(battery)
    app.mainloop()