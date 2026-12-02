from services.livro_service import LivroService
from ui.main_window import MainWindow


def main() -> None:
    service = LivroService()
    app = MainWindow(service)
    app.mainloop()


if __name__ == "__main__":
    main()
