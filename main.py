import tkinter as tk
from screeninfo import get_monitors


RESOLUCOES_COMUNS = [
    # 16:9 e semelhantes
    (7680, 4320, "8K UHD"),
    (5120, 2880, "5K"),
    (4096, 2160, "DCI 4K"),
    (3840, 2160, "4K UHD"),
    (3200, 1800, "QHD+"),
    (2880, 1620, "3K"),
    (2560, 1440, "QHD / 2K"),
    (2048, 1152, "QWXGA"),
    (1920, 1080, "Full HD"),
    (1600, 900, "HD+"),
    (1536, 864, "HD+"),
    (1366, 768, "WXGA"),
    (1360, 768, "WXGA"),
    (1280, 720, "HD"),
    (1024, 576, "WSVGA"),
    (960, 540, "qHD"),
    (854, 480, "FWVGA"),
    (640, 360, "nHD"),

    # 16:10
    (3840, 2400, "WQUXGA"),
    (2560, 1600, "WQXGA"),
    (1920, 1200, "WUXGA"),
    (1680, 1050, "WSXGA+"),
    (1440, 900, "WXGA+"),
    (1280, 800, "WXGA"),
    (1024, 640, "WSVGA"),

    # 4:3 e 5:4
    (2048, 1536, "QXGA"),
    (1600, 1200, "UXGA"),
    (1400, 1050, "SXGA+"),
    (1280, 1024, "SXGA"),
    (1152, 864, "XGA+"),
    (1024, 768, "XGA"),
    (800, 600, "SVGA"),
    (640, 480, "VGA"),

    # Ultrawide
    (7680, 2160, "Dual 4K Ultrawide"),
    (5120, 2160, "5K2K Ultrawide"),
    (5120, 1440, "Dual QHD"),
    (3840, 1600, "UWQHD+"),
    (3840, 1080, "Dual Full HD"),
    (3440, 1440, "UWQHD"),
    (2560, 1080, "Ultrawide Full HD"),

    # Resoluções de notebook e telas modernas
    (3456, 2234, "Notebook 3.5K"),
    (3024, 1964, "Notebook 3K"),
    (2880, 1800, "Notebook 2.8K"),
    (2560, 1664, "Notebook 2.5K"),
    (2560, 1440, "Notebook QHD"),
    (2256, 1504, "Notebook 3:2"),
    (2160, 1440, "Notebook 3:2"),
    (1920, 1280, "Notebook 3:2"),
]


class VisualizadorResolucao:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Visualizador de resoluções")
        self.root.geometry("1000x700")
        self.root.minsize(700, 500)
        self.root.configure(background="#151515")

        self.tela_cheia = False
        self.geometria_anterior = None
        self.monitor_atual = None
        self.monitor_tela_cheia = None
        self.redesenho_agendado = None

        self.canvas = tk.Canvas(
            self.root,
            background="#151515",
            highlightthickness=0,
            borderwidth=0,
        )
        self.canvas.pack(fill="both", expand=True)

        # Atalhos
        self.root.bind("<F11>", self.alternar_tela_cheia)
        self.root.bind("<KeyPress-f>", self.alternar_tela_cheia)
        self.root.bind("<KeyPress-F>", self.alternar_tela_cheia)
        self.root.bind("<Escape>", self.sair_tela_cheia)
        self.root.bind("<KeyPress-q>", self.fechar)
        self.root.bind("<KeyPress-Q>", self.fechar)
        self.root.bind("<Configure>", self.ao_redimensionar)

        self.root.after(100, self.desenhar)
        self.verificar_monitor()

        self.root.mainloop()

    def obter_monitor_da_janela(self):
        self.root.update_idletasks()

        centro_x = self.root.winfo_rootx() + self.root.winfo_width() // 2
        centro_y = self.root.winfo_rooty() + self.root.winfo_height() // 2

        monitores = get_monitors()

        for monitor in monitores:
            dentro_x = monitor.x <= centro_x < monitor.x + monitor.width
            dentro_y = monitor.y <= centro_y < monitor.y + monitor.height

            if dentro_x and dentro_y:
                return monitor

        return monitores[0] if monitores else None

    def alternar_tela_cheia(self, event=None):
        if self.tela_cheia:
            return self.sair_tela_cheia()

        # Descobre o monitor antes de modificar a janela
        monitor = self.obter_monitor_da_janela()

        if monitor is None:
            return "break"

        self.monitor_tela_cheia = monitor
        self.geometria_anterior = self.root.geometry()
        self.tela_cheia = True

        # Remove bordas e barra de título
        self.root.overrideredirect(True)

        # Posiciona a janela exatamente no monitor escolhido
        geometria = (
            f"{monitor.width}x{monitor.height}"
            f"{monitor.x:+d}{monitor.y:+d}"
        )

        self.root.geometry(geometria)
        self.root.lift()
        self.root.focus_force()

        self.root.after(150, self.desenhar)
        return "break"

    def sair_tela_cheia(self, event=None):
        if not self.tela_cheia:
            return "break"

        self.tela_cheia = False
        self.monitor_tela_cheia = None

        # Devolve a barra de título e as bordas
        self.root.overrideredirect(False)

        if self.geometria_anterior:
            self.root.geometry(self.geometria_anterior)

        self.root.lift()
        self.root.focus_force()

        self.root.after(150, self.desenhar)
        return "break"

    def fechar(self, event=None):
        self.root.destroy()

    def verificar_monitor(self):
        if not self.tela_cheia:
            monitor = self.obter_monitor_da_janela()

            if monitor:
                identificacao = (
                    monitor.x,
                    monitor.y,
                    monitor.width,
                    monitor.height,
                )

                if identificacao != self.monitor_atual:
                    self.monitor_atual = identificacao
                    self.desenhar()

        self.root.after(300, self.verificar_monitor)

    def ao_redimensionar(self, event):
        if event.widget != self.root:
            return

        if self.redesenho_agendado:
            self.root.after_cancel(self.redesenho_agendado)

        self.redesenho_agendado = self.root.after(
            50,
            self.desenhar,
        )

    def desenhar(self):
        self.redesenho_agendado = None

        if self.tela_cheia and self.monitor_tela_cheia:
            monitor = self.monitor_tela_cheia
        else:
            monitor = self.obter_monitor_da_janela()

        if not monitor:
            return

        self.canvas.delete("all")
        self.canvas.update_idletasks()

        largura_canvas = self.canvas.winfo_width()
        altura_canvas = self.canvas.winfo_height()

        if largura_canvas <= 1 or altura_canvas <= 1:
            return

        largura_monitor = monitor.width
        altura_monitor = monitor.height

        escala = min(
            largura_canvas / largura_monitor,
            altura_canvas / altura_monitor,
        )

        largura_desenho = largura_monitor * escala
        altura_desenho = altura_monitor * escala

        centro_x = largura_canvas / 2
        centro_y = altura_canvas / 2

        x1_monitor = centro_x - largura_desenho / 2
        y1_monitor = centro_y - altura_desenho / 2
        x2_monitor = centro_x + largura_desenho / 2
        y2_monitor = centro_y + altura_desenho / 2

        # Borda azul na extremidade do monitor
        margem_borda = 2

        self.canvas.create_rectangle(
            x1_monitor + margem_borda,
            y1_monitor + margem_borda,
            x2_monitor - margem_borda,
            y2_monitor - margem_borda,
            outline="#00e5ff",
            width=4,
        )

        self.canvas.create_text(
            x1_monitor + 15,
            y1_monitor + 15,
            anchor="nw",
            fill="#00e5ff",
            font=("Arial", 16, "bold"),
            text=f"RESOLUÇÃO ATUAL: {largura_monitor} × {altura_monitor}",
        )

        self.canvas.create_text(
            x1_monitor + 15,
            y1_monitor + 45,
            anchor="nw",
            fill="#cccccc",
            font=("Arial", 11),
            text="F11: tela cheia | Esc: voltar | Q: fechar",
        )

        cores = [
            "#ffca28",
            "#ab47bc",
            "#66bb6a",
            "#ef5350",
            "#42a5f5",
            "#ff7043",
            "#ec407a",
            "#9ccc65",
        ]

        indice_cor = 0

        for largura, altura, nome in RESOLUCOES_COMUNS:
            # Mostra somente resoluções menores
            # Ignora somente resoluções maiores que o monitor
            if largura > largura_monitor or altura > altura_monitor:
                continue

            # Ignora apenas a resolução exatamente igual à atual
            if largura == largura_monitor and altura == altura_monitor:
                continue

            largura_retangulo = largura * escala
            altura_retangulo = altura * escala

            x1 = centro_x - largura_retangulo / 2
            y1 = centro_y - altura_retangulo / 2
            x2 = centro_x + largura_retangulo / 2
            y2 = centro_y + altura_retangulo / 2

            cor = cores[indice_cor % len(cores)]
            indice_cor += 1

            self.canvas.create_rectangle(
                x1,
                y1,
                x2,
                y2,
                outline=cor,
                width=2,
            )

            self.canvas.create_text(
                x2 - 8,
                y1 + 8,
                anchor="ne",
                fill=cor,
                font=("Arial", 10, "bold"),
                text=f"{nome} — {largura} × {altura}",
            )


if __name__ == "__main__":
    VisualizadorResolucao()