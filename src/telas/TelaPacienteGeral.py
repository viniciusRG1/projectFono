import flet as ft
from src.backend.cliente.backendTelaCliente import carregarPaciente, filtrarPaciente

def telaPacienteGeral(page: ft.Page):
    listaPacientes = ft.ListView(
        expand = True,
        spacing=10,
        padding=10,
    )

    page.run_thread(carregarPaciente, page, listaPacientes)

    campoBusca  =ft.ResponsiveRow(
        controls = [ft.TextField(
            label="Buscar Paciente",
            prefix_icon=ft.Icons.SEARCH,
            col={"xs":12, "md":6, "xl":4},
            on_change=lambda e: filtrarPaciente(e, page, listaPacientes)
        )],
        alignment=ft.MainAxisAlignment.END
    )
    containerBusca = ft.Container(
        content=campoBusca,
        padding=10,
    )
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
    )

    botaoVoltar = ft.IconButton(
        icon=ft.Icons.ARROW_BACK_IOS,
        tooltip="Voltar ao Menu",
        on_click=lambda e: page.go("/menu"),
    )

    page.appbar = ft.AppBar(title=ft.Text("Meus Pacientes"), leading=botaoVoltar)

    layout = ft.Column(controls=[containerBusca, listaPacientes, containerBotao],
        expand=True,
        spacing=0,
    )
    print("tratamento de erro Tela paciente Geral 1")
    return [layout]