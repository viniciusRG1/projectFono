

import flet as ft
from src.telas.telaLogin import TelaLogin
from src.telas.telaMenu import TelaMenu
from src.telas.TelaPacienteGeral import telaPacienteGeral


async def main(page: ft.Page):
    page.vertical_alignment = ft.MainAxisAlignment.CENTER
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.window_maximized = True
    page.vertical_alignment = ft.MainAxisAlignment.CENTER
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.scroll = None
    page.title = "FonoProject"
    page.theme_mode = ft.ThemeMode.LIGHT
    def TelaMostrada(e):
        page.clean()
        print("tratamento de erro main 1")
        if page.route == "/" or page.route == "":
            print("tratamento de erro main 2")
            controle = TelaLogin(page)
            page.add(ft.Column(controle, horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=20))
        elif page.route == "/menu":
            print("tratamento de erro main 3")
            controle = TelaMenu(page)
            page.add(ft.Column(controle, horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=20))
        elif page.route == "/pacientes":
            controle = telaPacienteGeral(page)
            page.add(ft.Column(controle, horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=20, expand = True))
        page.update()

    page.on_route_change = TelaMostrada

    async def viewPop(view):
        page.views.pop()
        topView = page.views[-1]
        await page.push_route(topView.route)

    page.on_route_change = TelaMostrada
    page.on_view_pop = viewPop

    await page.push_route("/")
    TelaMostrada(page)

if __name__ == "__main__":
    ft.run(main)