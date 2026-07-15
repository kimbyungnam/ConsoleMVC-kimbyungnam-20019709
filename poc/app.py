from poc.controllers import SampleMenuController
from poc.menu_loop import MenuController, main_loop
from poc.services import SampleService
from poc.views import render_main_menu


def main() -> None:
    sample_service = SampleService()
    controllers: list[MenuController] = [
        SampleMenuController(sample_service),
    ]
    try:
        main_loop(controllers, render_main_menu=render_main_menu)
    except KeyboardInterrupt:
        print("\n종료합니다.")


if __name__ == "__main__":
    main()
