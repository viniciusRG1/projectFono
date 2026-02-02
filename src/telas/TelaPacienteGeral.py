import flet as ft
<<<<<<< HEAD
from src.backend.cliente.backendTelaCliente import carregarListaNaTela, filtrarPaciente


def telaPacienteGeral(page: ft.Page):
    listaPacientes = ft.ListView(
        expand=True,
=======
from src.backend.cliente.backendTelaCliente import carregarPaciente, filtrarPaciente

def telaPacienteGeral(page: ft.Page):
    listaPacientes = ft.ListView(
        expand = True,
>>>>>>> e80c19f1b05b110a5ac2ba4235271151778ba45c
        spacing=10,
        padding=10,
    )

<<<<<<< HEAD
    carregarListaNaTela(page, listaPacientes)

    campoBusca = ft.ResponsiveRow(
        controls=[ft.TextField(
            label="Buscar Paciente",
            prefix_icon=ft.Icons.SEARCH,
            col={"xs": 12, "md": 6, "xl": 4},
=======
    page.run_thread(carregarPaciente, page, listaPacientes)

    campoBusca  =ft.ResponsiveRow(
        controls = [ft.TextField(
            label="Buscar Paciente",
            prefix_icon=ft.Icons.SEARCH,
            col={"xs":12, "md":6, "xl":4},
>>>>>>> e80c19f1b05b110a5ac2ba4235271151778ba45c
            on_change=lambda e: filtrarPaciente(e, page, listaPacientes)
        )],
        alignment=ft.MainAxisAlignment.END
    )
<<<<<<< HEAD

=======
>>>>>>> e80c19f1b05b110a5ac2ba4235271151778ba45c
    containerBusca = ft.Container(
        content=campoBusca,
        padding=10,
    )
<<<<<<< HEAD

    botaoAddPaciente = ft.ElevatedButton(
        "Adicionar Paciente",
        icon=ft.Icons.ADD,
        on_click=lambda e: page.go("/criarPaciente"),
        height=50,
        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=10)),
        bgcolor=ft.Colors.BLUE_600,
        color="white"
    )

    containerBotao = ft.Container(
        content=botaoAddPaciente,
        alignment=ft.Alignment(0, 0),
        padding=ft.padding.only(top=10, bottom=20)
=======
    botaoAddPaciente = ft.ElevatedButton("Adicionar Paciente",
        icon=ft.Icons.ADD,
        on_click=lambda e: page.go("/addPaciente"),
        height=50,
        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=10))
    )
    containerBotao = ft.Container(
        content=botaoAddPaciente,
        alignment=ft.Alignment(0,0),
        padding=ft.padding.only(top=10,bottom=20)
>>>>>>> e80c19f1b05b110a5ac2ba4235271151778ba45c
    )

    botaoVoltar = ft.IconButton(
        icon=ft.Icons.ARROW_BACK_IOS,
        tooltip="Voltar ao Menu",
        on_click=lambda e: page.go("/menu"),
    )

<<<<<<< HEAD
    page.appbar = ft.AppBar(
        title=ft.Text("Meus Pacientes"),
        leading=botaoVoltar,
        bgcolor=ft.Colors.ON_SURFACE_VARIANT
    )

    layout = ft.Column(
        controls=[containerBusca, listaPacientes, containerBotao],
        expand=True,
        spacing=0,
    )

=======
    page.appbar = ft.AppBar(title=ft.Text("Meus Pacientes"), leading=botaoVoltar)

    layout = ft.Column(controls=[containerBusca, listaPacientes, containerBotao],
        expand=True,
        spacing=0,
    )
    print("tratamento de erro Tela paciente Geral 1")
>>>>>>> e80c19f1b05b110a5ac2ba4235271151778ba45c
    return [layout]