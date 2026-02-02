import flet as ft
import matplotlib
import matplotlib.pyplot as plt
import base64
import io
import tkinter as tk
from tkinter import filedialog
from firebase_admin import firestore
from datetime import datetime

from src.backend.paciente.backendPaciente import listarDecksDoPaciente, pegarDadosPaciente, pegarHistoricoDeck

matplotlib.use('Agg')

def telaSessaoPaciente(page: ft.Page):
    idPaciente = None
    try:
        rotaAtual = page.route
        if "?id=" in rotaAtual:
            idPaciente = rotaAtual.split("?id=")[1]
            print(f"DEBUG: ID do Paciente capturado: {idPaciente}")
    except Exception as e:
        print(f"Erro ao capturar ID: {e}")

    if not idPaciente:
        return [
            ft.Column([
                ft.Text("Erro: ID do paciente não encontrado."),
                ft.ElevatedButton("Voltar", on_click=lambda _: page.go("/pacienteGeral"))
            ])
        ]

    colunaDecks = ft.Column(spacing=10, scroll=ft.ScrollMode.AUTO)
    tituloTela = ft.Text("Carregando...", size=24)
    bufferGraficoAtual = None

    conteudoPopupGrafico = ft.Container(
        padding=20, bgcolor=ft.Colors.WHITE, border_radius=10,
        shadow=ft.BoxShadow(spread_radius=1, blur_radius=15, color=ft.Colors.BLACK54)
    )

    fundoPopupGrafico = ft.Container(
        content=conteudoPopupGrafico, alignment=ft.Alignment(0, 0),
        bgcolor=ft.Colors.with_opacity(0.5, ft.Colors.BLACK),
        visible=False, expand=True,
        on_click=lambda e: fecharPopupGrafico(e)
    )

    conteudoPopupDecks = ft.Container(
        padding=20, bgcolor=ft.Colors.WHITE, border_radius=10, width=400, height=500,
        shadow=ft.BoxShadow(spread_radius=1, blur_radius=15, color=ft.Colors.BLACK54)
    )

    fundoPopupDecks = ft.Container(
        content=conteudoPopupDecks, alignment=ft.Alignment(0, 0),
        bgcolor=ft.Colors.with_opacity(0.5, ft.Colors.BLACK),
        visible=False, expand=True,
        on_click=lambda e: fecharPopupDecks(e)
    )

    def fecharPopupGrafico(e):
        fundoPopupGrafico.visible = False
        page.update()

    def fecharPopupDecks(e):
        fundoPopupDecks.visible = False
        page.update()

    def salvarDecksSelecionados(checkboxes):
        print("DEBUG: Iniciando salvamento de decks (Modo Subcoleção)...")

        idLimpo = idPaciente.strip() if idPaciente else None

        if not idLimpo:
            print("ERRO: ID do paciente inválido/vazio.")
            return

        try:
            db = firestore.client()
            batch = db.batch()
            algumSelecionado = False

            colecaoMeusDecksRef = db.collection('pacientes').document(idLimpo).collection('meusDecks')

            for chk in checkboxes:
                if chk.value:
                    algumSelecionado = True
                    novoDocumentoRef = colecaoMeusDecksRef.document()

                    dadosDeck = {
                        "idDeckOriginal": chk.data,
                        "tituloDeck": chk.label.replace(" (Já possui)", ""),
                        "status": "A Fazer",
                        "pontuacaoMaxima": 0,
                        "dataAtribuicao": datetime.now()
                    }

                    batch.set(novoDocumentoRef, dadosDeck)

            if not algumSelecionado:
                page.snack_bar = ft.SnackBar(ft.Text("Selecione ao menos um deck!"))
                page.snack_bar.open = True
                page.update()
                return

            batch.commit()

            print(f"DEBUG: Sucesso! Decks adicionados na coleção 'meusDecks' do paciente {idLimpo}.")

            fecharPopupDecks(None)
            page.snack_bar = ft.SnackBar(ft.Text("Decks vinculados com sucesso!"), bgcolor="green")
            page.snack_bar.open = True

            carregarDados()

        except Exception as e:
            print(f"ERRO CRÍTICO NO FIREBASE: {e}")
            import traceback
            traceback.print_exc()
            page.snack_bar = ft.SnackBar(ft.Text(f"Erro ao salvar: {e}"), bgcolor="red")
            page.snack_bar.open = True
            page.update()

    def abrirPopupAdicionarDecks(e):
        print("DEBUG: Tentando abrir popup e buscar dados...")
        try:
            conteudoPopupDecks.content = ft.Column(
                [ft.ProgressRing(), ft.Text("Conectando ao Firebase...")],
                alignment=ft.MainAxisAlignment.CENTER, horizontal_alignment=ft.CrossAxisAlignment.CENTER
            )
            fundoPopupDecks.visible = True
            page.update()

            db = firestore.client()

            print("DEBUG: Buscando coleção 'decks'...")
            decksRef = db.collection('decks').stream()

            todosDecks = []
            for doc in decksRef:
                dado = doc.to_dict()
                dado['id'] = doc.id
                todosDecks.append(dado)

            decksDoPaciente = listarDecksDoPaciente(idPaciente)
            idsJaPossuidos = []
            if decksDoPaciente:
                idsJaPossuidos = [d.get('idDeckOriginal') or d.get('id') for d in decksDoPaciente]

            listaCheckboxes = []
            colunaOpcoes = ft.Column(scroll=ft.ScrollMode.AUTO, expand=True)

            if not todosDecks:
                colunaOpcoes.controls.append(ft.Text("Nenhum deck encontrado no banco de dados 'decks'."))
            else:
                for deck in todosDecks:
                    idDeck = deck['id']
                    nomeDeck = deck.get('tituloDeck') or deck.get('titulo') or "Sem Título"

                    jaTem = idDeck in idsJaPossuidos

                    chk = ft.Checkbox(
                        label=nomeDeck,
                        value=False,
                        data=idDeck,
                        disabled=jaTem
                    )

                    if jaTem:
                        chk.label = f"{nomeDeck} (Já possui)"

                    listaCheckboxes.append(chk)
                    colunaOpcoes.controls.append(chk)

            botaoSalvar = ft.ElevatedButton(
                "Confirmar Adição",
                bgcolor=ft.Colors.GREEN_600, color="white",
                on_click=lambda _: salvarDecksSelecionados(listaCheckboxes)
            )

            botaoCancelar = ft.TextButton("Cancelar", on_click=fecharPopupDecks)

            conteudoPopupDecks.content = ft.Column([
                ft.Text("Selecionar Decks", size=20, weight="bold"),
                ft.Divider(),
                colunaOpcoes,
                ft.Divider(),
                ft.Row([botaoCancelar, botaoSalvar], alignment=ft.MainAxisAlignment.END)
            ])
            page.update()

        except Exception as ex:
            print(f"ERRO AO BUSCAR DECKS: {ex}")
            fundoPopupDecks.visible = False
            page.snack_bar = ft.SnackBar(ft.Text(f"Erro de conexão: {ex}"), bgcolor="red")
            page.snack_bar.open = True
            page.update()

    def acaoBaixarGrafico(e, nomeSugestao):
        if not bufferGraficoAtual: return
        try:
            root = tk.Tk()
            root.withdraw()
            root.attributes('-topmost', True)
            caminhoArquivo = filedialog.asksaveasfilename(
                defaultextension=".png",
                filetypes=[("Imagens PNG", "*.png"), ("Todos os arquivos", "*.*")],
                initialfile=f"grafico_{nomeSugestao}.png",
                title="Salvar Gráfico"
            )
            root.destroy()
            if caminhoArquivo:
                with open(caminhoArquivo, "wb") as f:
                    f.write(bufferGraficoAtual.getvalue())
                page.snack_bar = ft.SnackBar(ft.Text(f"Salvo: {caminhoArquivo}"), bgcolor="green")
                page.snack_bar.open = True
                page.update()
        except Exception as ex:
            print(f"Erro Tkinter: {ex}")

    def abrirGrafico(e, tituloDeck, idDeck):
        nonlocal bufferGraficoAtual
        print(f"Abrindo gráfico para Deck ID: {idDeck}")
        dias, pontos = pegarHistoricoDeck(idPaciente, idDeck)

        fig, ax = plt.subplots(figsize=(6, 4))
        if not dias:
            ax.text(0.5, 0.5, 'Sem dados', ha='center', va='center', transform=ax.transAxes)
            ax.set_title(f"Desempenho: {tituloDeck}")
        else:
            ax.plot(dias, pontos, marker='o', linestyle='-', color='blue')
            ax.set_title(f"{tituloDeck}")
            ax.grid(True)
            from matplotlib.ticker import MaxNLocator
            ax.yaxis.set_major_locator(MaxNLocator(integer=True))

        bufferGraficoAtual = io.BytesIO()
        fig.savefig(bufferGraficoAtual, format='png')
        bufferGraficoAtual.seek(0)
        imgB64 = base64.b64encode(bufferGraficoAtual.getvalue()).decode("utf-8")
        plt.close(fig)

        imgPopup = ft.Image(src=f"data:image/png;base64,{imgB64}", width=500, height=300, fit="contain")

        conteudoPopupGrafico.content = ft.Column([
            ft.Text("Gráfico de Desempenho", size=20, weight="bold"),
            imgPopup,
            ft.Row([
                ft.ElevatedButton("Baixar", icon=ft.Icons.DOWNLOAD,
                                  on_click=lambda _: acaoBaixarGrafico(None, tituloDeck)),
                ft.OutlinedButton("Fechar", on_click=fecharPopupGrafico)
            ], alignment=ft.MainAxisAlignment.END)
        ], tight=True, horizontal_alignment=ft.CrossAxisAlignment.CENTER)

        fundoPopupGrafico.visible = True
        page.update()

    def criarCardDeck(deck):
        titulo = deck.get('tituloDeck', 'Sem Título')
        idDeckReal = deck.get('idDeckOriginal') or deck.get('id')

        return ft.Container(
            content=ft.Column([
                ft.Row([
                    ft.Icon(ft.Icons.GAMES, color=ft.Colors.BLUE_600),
                    ft.Text(titulo, size=18, weight="bold", expand=True),
                ]),
                ft.Divider(),
                ft.Row([
                    ft.ElevatedButton("Iniciar", icon=ft.Icons.PLAY_ARROW, bgcolor="green", color="white",
                                      on_click=lambda _: page.go(
                                          f"/jogar?idPaciente={idPaciente}&idDeck={idDeckReal}")),
                    ft.ElevatedButton("Desempenho", icon=ft.Icons.INSERT_CHART, bgcolor="blue", color="white",
                                      on_click=lambda e: abrirGrafico(e, titulo, idDeckReal))
                ], alignment=ft.MainAxisAlignment.END)
            ]),
            padding=15, border=ft.border.all(1, ft.Colors.OUTLINE_VARIANT),
            border_radius=10, bgcolor=ft.Colors.WHITE, margin=ft.margin.only(bottom=10)
        )

    def carregarDados():
        print("DEBUG: Carregando dados do paciente...")
        dados = pegarDadosPaciente(idPaciente)
        if dados:
            tituloTela.value = f"Sessão: {dados.get('nome', 'Paciente')}"

        colunaDecks.controls.clear()

        btnAdicionar = ft.ElevatedButton(
            "Adicionar Decks", icon=ft.Icons.ADD_CIRCLE,
            bgcolor=ft.Colors.GREY_600, color="white",
            on_click=abrirPopupAdicionarDecks,
            style=ft.ButtonStyle(padding=15)
        )
        colunaDecks.controls.append(ft.Row([btnAdicionar], alignment=ft.MainAxisAlignment.CENTER))
        colunaDecks.controls.append(ft.Divider())

        decks = listarDecksDoPaciente(idPaciente)

        if not decks:
            colunaDecks.controls.append(ft.Container(
                content=ft.Column([
                    ft.Icon(ft.Icons.SENTIMENT_DISSATISFIED, size=50, color="grey"),
                    ft.Text("Nenhum deck atribuído.")
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                alignment=ft.Alignment(0, 0), padding=50
            ))
        else:
            for deck in decks:
                colunaDecks.controls.append(criarCardDeck(deck))

        page.update()

    botaoVoltar = ft.IconButton(icon=ft.Icons.ARROW_BACK_IOS, on_click=lambda e: page.go("/pacientes"))
    page.appbar = ft.AppBar(title=tituloTela, leading=botaoVoltar, bgcolor=ft.Colors.ON_SURFACE_VARIANT)

    carregarDados()

    return [
        ft.Stack(controls=[
            ft.Container(content=colunaDecks, padding=20),
            fundoPopupGrafico,
            fundoPopupDecks
        ], expand=True)
    ]