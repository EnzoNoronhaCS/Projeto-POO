import sys
from pathlib import Path

PASTA_SRC = Path(__file__).resolve().parent
sys.path.insert(0, str(PASTA_SRC))

from services.gerenciador import GerenciadorContratos
from services.repositorio import RepositorioCSV

PASTA_DADOS = PASTA_SRC.parent / "data"


def iniciar_interface_grafica(gerenciador, repositorio):
    try:
        from gui.janela_principal import JanelaPrincipal
    except ImportError:
        print("A interface gráfica precisa do tkinter, que não está instalado neste Python.")
        print("No Linux: sudo apt install python3-tk")
        print("Para usar o modo terminal: python3 src/main.py --terminal")
        return
    JanelaPrincipal(gerenciador, repositorio).mainloop()


def main():
    repositorio = RepositorioCSV(PASTA_DADOS)
    gerenciador = GerenciadorContratos(repositorio.carregar())

    if "--terminal" in sys.argv:
        from cli import executar
        executar(gerenciador, repositorio)
    else:
        iniciar_interface_grafica(gerenciador, repositorio)


if __name__ == "__main__":
    main()
