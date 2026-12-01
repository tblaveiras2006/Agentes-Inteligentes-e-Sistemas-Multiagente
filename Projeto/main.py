

import tkinter as tk
from tkinter import ttk
from motor import EXERCICIOS, Motor


class Aplicacao:
    def __init__(self, janela):
        self.janela = janela
        self.janela.title("Socratic Study Buddy | Tutor de Matemática")
        self.janela.geometry("1030x690")
        self.janela.minsize(880, 620)
        self.janela.configure(bg="#f1f5fb")
        self.motor = Motor()
        self.criar_interface()
        self.atualizar()

    def texto(self, parent, conteudo, tamanho=11, cor="#273449", negrito=False, **extra):
        extra.setdefault("anchor", "w")
        return tk.Label(parent, text=conteudo, font=("Segoe UI", tamanho,
                        "bold" if negrito else "normal"), fg=cor, bg=parent["bg"], **extra)

    def criar_interface(self):
        topo = tk.Frame(self.janela, bg="#1a2850", padx=25, pady=10)
        topo.pack(fill="x")
        self.texto(topo, "SOCRATIC STUDY BUDDY", 19, "white", True).pack(anchor="w")
        self.texto(topo, "Tutor de equações do 1.º grau  •  Agentes inteligentes e sistemas multiagente",
                   10, "#c6d5f1").pack(anchor="w")

        corpo = tk.Frame(self.janela, bg="#f1f5fb", padx=22, pady=12)
        corpo.pack(fill="both", expand=True)
        corpo.grid_columnconfigure(0, weight=3)
        corpo.grid_columnconfigure(1, weight=2)
        corpo.grid_rowconfigure(0, weight=1)

        esquerda = tk.Frame(corpo, bg="white", padx=22, pady=12,
                            highlightbackground="#dde5f0", highlightthickness=1)
        esquerda.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        direita = tk.Frame(corpo, bg="white", padx=14, pady=14,
                           highlightbackground="#dde5f0", highlightthickness=1)
        direita.grid(row=0, column=1, sticky="nsew")

        self.texto(esquerda, "1. Escolhe um exercício", 11, negrito=True).pack(anchor="w")
        self.escolha = ttk.Combobox(esquerda, state="readonly", font=("Segoe UI", 11),
                                    values=[f"Exercício {i + 1}: {ex.enunciado}"
                                            for i, ex in enumerate(EXERCICIOS)])
        self.escolha.current(0)
        self.escolha.pack(fill="x", pady=(5, 10))
        self.escolha.bind("<<ComboboxSelected>>", self.mudar_exercicio)

        self.texto(esquerda, "2. Resolve a equação", 11, negrito=True).pack(anchor="w")
        self.equacao = self.texto(esquerda, "", 22, "#1e3673", True)
        self.equacao.pack(anchor="w", pady=(3, 3))
        self.progresso = self.texto(esquerda, "", 9, "#53647a")
        self.progresso.pack(anchor="w", pady=(0, 10))

        self.texto(esquerda, "Escreve um passo ou o valor de x:", 11, negrito=True).pack(anchor="w")
        resposta = tk.Frame(esquerda, bg="white")
        resposta.pack(fill="x", pady=(6, 8))
        self.entrada = ttk.Entry(resposta, font=("Segoe UI", 13))
        self.entrada.pack(side="left", fill="x", expand=True, ipady=5)
        self.entrada.bind("<Return>", self.responder)
        self.botao = tk.Button(resposta, text="Responder", font=("Segoe UI", 10, "bold"),
                               bg="#355ad6", fg="white", activebackground="#2444ac",
                               relief="flat", padx=15, pady=8, command=self.responder)
        self.botao.pack(side="left", padx=(10, 0))

        self.avaliacao = self.texto(esquerda, "", 10, "#456070",
                                   wraplength=350, justify="left")
        self.avaliacao.pack(anchor="w", fill="x", pady=(0, 6))

        painel = tk.Frame(esquerda, bg="#eef3ff", padx=14, pady=9)
        painel.pack(fill="x", pady=(2, 10))
        self.texto(painel, "AGENTE TUTOR  •  Pergunta socrática", 10,
                   "#294b99", True).pack(anchor="w")
        self.dica = self.texto(painel, "", 12, "#1e345d", wraplength=340,
                               justify="left")
        self.dica.pack(anchor="w", fill="x", pady=(8, 2))

        self.texto(esquerda, "Tentativas neste exercício", 10, negrito=True).pack(anchor="w")
        self.historico = tk.Text(esquerda, height=4, font=("Consolas", 10),
                                 bg="#fafcff", fg="#263b54", relief="flat", padx=9,
                                 pady=6, wrap="word", state="disabled")
        self.historico.pack(fill="both", expand=True, pady=(7, 0))

        tabs = ttk.Notebook(direita)
        tabs.pack(fill="both", expand=True)
        info = tk.Frame(tabs, bg="white", padx=12, pady=12)
        mensagens = tk.Frame(tabs, bg="white", padx=9, pady=9)
        treino = tk.Frame(tabs, bg="white", padx=12, pady=12)
        tabs.add(info, text="Plano BFS")
        tabs.add(mensagens, text="Mensagens")
        tabs.add(treino, text="Q-learning")

        self.texto(info, "Plano de resolução (pesquisa em largura)",
                   11, negrito=True, wraplength=310, justify="left").pack(anchor="w")
        self.texto(info, "O agente procura os próximos conceitos necessários, sem "
                   "revelar o resultado da equação.", 10, "#55677e",
                   wraplength=310, justify="left").pack(anchor="w", pady=(7, 20))
        self.plano = self.texto(info, "", 11, "#234286", wraplength=330,
                                 justify="left")
        self.plano.pack(anchor="w", fill="x")
        ttk.Separator(info).pack(fill="x", pady=20)
        self.texto(info, "Agente 1: verifica a tentativa.\n\nAgente 2: cria a pergunta.\n\n"
                   "O coordenador garante um único feedback por tentativa.",
                   10, "#506075", wraplength=300, justify="left").pack(anchor="w")

        self.log = tk.Text(mensagens, font=("Consolas", 9), bg="#f8faff",
                           fg="#233650", wrap="word", padx=8, pady=9,
                           state="disabled")
        self.log.pack(fill="both", expand=True)

        self.texto(treino, "Aprendizagem por reforço", 12, negrito=True).pack(anchor="w")
        self.texto(treino, "O tutor testa dois estilos (pergunta/pista) e "
                   "atualiza a tabela Q consoante o progresso na tentativa seguinte.",
                   10, "#55677e", wraplength=330,
                   justify="left").pack(anchor="w", pady=(9, 14))
        self.qtext = tk.Text(treino, font=("Consolas", 9), bg="#f8faff",
                             fg="#233650", relief="flat", height=12,
                             state="disabled", wrap="word")
        self.qtext.pack(fill="both", expand=True)
        self.texto(treino, "α = 0,5  •  γ = 0,95  •  ε = 0,15",
                   10, "#526988").pack(anchor="w", pady=10)
        tk.Button(treino, text="Reiniciar aprendizagem", bg="#e5ebfa",
                  fg="#23395c", relief="flat", padx=10, pady=7,
                  command=self.reiniciar_aprendizagem).pack(anchor="w")

        self.entrada.focus_set()

    def editar_texto(self, widget, conteudo, fim=False):
        widget.config(state="normal")
        widget.delete("1.0", "end")
        widget.insert("end", conteudo)
        widget.config(state="disabled")
        if fim:
            widget.see("end")  # mostra a entrada mais recente

    def atualizar(self):
        m = self.motor
        self.equacao.config(text=m.exercicio.enunciado)
        estado = "Resolvido" if m.resolvido else "Termo isolado" if m.etapa == 1 else "A começar"
        self.progresso.config(text=f"Estado: {estado}  •  Tentativas: {len(m.tentativas)}")
        self.dica.config(text=m.tutor_texto)
        self.avaliacao.config(text="Verificador: " + m.ultima_avaliacao)
        self.botao.config(state="disabled" if m.resolvido else "normal")
        tentativas = []
        for i, (resposta, tipo) in enumerate(m.tentativas, 1):
            tentativas.append(f"{i}. {resposta or '(vazio)'}  [{tipo}]")
        self.editar_texto(self.historico, "\n".join(tentativas) or "Ainda não há tentativas.",
                          fim=True)
        plano = "\n\n↓\n\n".join(m.ultimo_plano) if m.ultimo_plano else "Objetivo alcançado."
        self.plano.config(text=plano)
        ultimas = m.comunicacao.historico[-32:]
        self.editar_texto(self.log, "\n\n".join(msg.resumir() for msg in ultimas)
                           or "As mensagens aparecem quando responderes.", fim=True)
        valores = []
        for estado, acoes in sorted(m.aprendizagem.q.items()):
            valores.append(f"Estado: {estado}\n  Pergunta: {acoes['pergunta']:.2f}\n"
                           f"  Pista:    {acoes['pista']:.2f}")
        self.editar_texto(self.qtext, "\n\n".join(valores)
                           or "A tabela Q está vazia.\n\nFaz algumas tentativas para o tutor começar a aprender.")

    def mudar_exercicio(self, _evento=None):
        self.motor.selecionar(self.escolha.current())
        self.entrada.delete(0, "end")
        self.atualizar()
        self.entrada.focus_set()

    def responder(self, _evento=None):
        if self.motor.resolvido:
            return
        resultado = self.motor.responder(self.entrada.get())
        if resultado.tipo not in ("vazio", "terminado"):
            self.entrada.delete(0, "end")
        self.atualizar()
        self.entrada.focus_set()

    def reiniciar_aprendizagem(self):
        self.motor.aprendizagem.limpar()
        self.motor.pendente = None
        self.atualizar()


def main():
    janela = tk.Tk()
    Aplicacao(janela)
    janela.mainloop()


if __name__ == "__main__":
    main()
