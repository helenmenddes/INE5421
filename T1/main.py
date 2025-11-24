# main.py
from src.gui_app import run_gui

def main():
    # Configuração da Bateria de Testes
    # (Titulo, Definição, Fonte, Saida ignorada na GUI)
    test_battery = [
        ("Ex 1: ID e Números", "tests/def_ex1.txt", "tests/source_ex1.txt", ""),
        ("Ex 2: Padrões a/b", "tests/def_ex2.txt", "tests/source_ex2.txt", ""),
        ("Ex 3: Matemática", "tests/def_ex3.txt", "tests/source_ex3.txt", ""),
        ("Ex 4: Bases", "tests/def_ex4.txt", "tests/source_ex4.txt", ""),
        ("Ex 5: Keywords", "tests/def_ex5.txt", "tests/source_ex5.txt", ""),
    ]

    print("Iniciando Interface Gráfica...")
    run_gui(test_battery)

if __name__ == "__main__":
    main()