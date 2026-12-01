
from collections import deque
from dataclasses import dataclass
import json
from pathlib import Path
import random
import re


@dataclass(frozen=True)
class Exercicio:
    a: int
    b: int
    c: int

    @property
    def enunciado(self):
        sinal = "+" if self.b >= 0 else "-"
        return f"{self.a}x {sinal} {abs(self.b)} = {self.c}"

    @property
    def solucao(self):
        return (self.c - self.b) // self.a


EXERCICIOS = [
    Exercicio(2, 3, 11),
    Exercicio(3, -5, 10),
    Exercicio(4, 8, 20),
]


@dataclass
class Resultado:
    tipo: str
    mensagem: str
    progresso: bool = False
    concluido: bool = False


@dataclass
class Mensagem:
    id: int
    remetente: str
    destinatario: str
    performativa: str
    conteudo: str
    conversa: int

    def resumir(self):
        return (f"[{self.conversa}] {self.remetente} -> {self.destinatario} "
                f"({self.performativa}): {self.conteudo}")


class Comunicacao:
    """Protocolo didático inspirado em FIPA-ACL: REQUEST, AGREE e INFORM."""

    def __init__(self):
        self.historico = []
        self.sequencia = 0

    def enviar(self, remetente, destinatario, performativa, conteudo, conversa):
        self.sequencia += 1
        msg = Mensagem(self.sequencia, remetente, destinatario,
                       performativa, conteudo, conversa)
        self.historico.append(msg)
        return msg


class AgenteVerificador:
    """Verifica a solução final ou um passo intermédio do tipo '2x = 8'."""

    def perceber(self, texto):
        return (texto.strip().lower().replace(" ", "")
                .replace("−", "-").replace("×", "*").replace("X", "x"))

    def numero(self, texto):
        """Avalia apenas somas/subtrações de inteiros. Nunca usa eval()."""
        if not re.fullmatch(r"[+-]?\d+(?:[+-]\d+)*", texto):
            return None
        parcelas = re.findall(r"[+-]?\d+", texto)
        return sum(int(n) for n in parcelas)

    def pensar(self, texto, exercicio, etapa):
        if not texto:
            return Resultado("vazio", "Escreve uma tentativa para eu a analisar.")

        if len(texto) > 40:  # evita ValueError do int() com números gigantes
            return Resultado("formato", "Essa resposta é demasiado longa. "
                                        "Usa, por exemplo, '2x = 8' ou 'x = 4'.")

        if re.fullmatch(r"[+-]?\d+", texto):
            valor = int(texto)
            return self.verificar_solucao(valor, exercicio)

        if texto.count("=") != 1:
            return Resultado("formato", "Tenta escrever uma igualdade com um só sinal =.")

        esquerda, direita = texto.split("=")
        valor = self.numero(direita)
        if esquerda == "x" and valor is not None:
            return self.verificar_solucao(valor, exercicio)

        coeficiente = re.fullmatch(r"([+-]?\d*)\*?x", esquerda)
        if coeficiente and valor is not None:
            parte = coeficiente.group(1)
            a = 1 if parte in ("", "+") else -1 if parte == "-" else int(parte)
            if a == exercicio.a:
                esperado = exercicio.c - exercicio.b
                if valor == esperado:
                    if etapa >= 1:
                        return Resultado("repetido", "Esse passo já está correto. Tenta avançar.")
                    return Resultado("passo_certo", "Boa! Isolaste corretamente o termo com x.", True)
                if valor == exercicio.c + exercicio.b:
                    return Resultado("sinal", "A operação com o termo independente tem o sinal trocado.")
                return Resultado("conta", "O valor do outro membro não está correto.")

        origem = self.perceber(exercicio.enunciado)
        if texto == origem:
            return Resultado("repetido", "Reescreveste a equação inicial. Falta transformá-la.")
        return Resultado("formato", "Não reconheci esse passo. Usa, por exemplo, '2x = 8' ou 'x = 4'.")

    def verificar_solucao(self, valor, exercicio):
        if exercicio.a * valor + exercicio.b == exercicio.c:
            return Resultado("certo", "Correto! A tua solução verifica a equação.", True, True)
        return Resultado("solucao_errada", "Esse valor de x ainda não verifica a equação.")

    def agir(self, texto, exercicio, etapa):
        return self.pensar(self.perceber(texto), exercicio, etapa)


GRAFO = {
    "início": ["identificar operação", "isolar termo com x"],
    "identificar operação": ["operação inversa"],
    "operação inversa": ["isolar termo com x"],
    "isolar termo com x": ["dividir pelo coeficiente"],
    "dividir pelo coeficiente": ["verificar resultado"],
    "verificar resultado": [],
}


def bfs(inicio, destino="verificar resultado"):
    """Pesquisa em largura do plano de resolução (sem bibliotecas externas)."""
    fila = deque([(inicio, [inicio])])
    visitados = {inicio}
    while fila:
        atual, caminho = fila.popleft()
        if atual == destino:
            return caminho
        for seguinte in GRAFO.get(atual, []):
            if seguinte not in visitados:
                visitados.add(seguinte)
                fila.append((seguinte, caminho + [seguinte]))
    return []


class Aprendizagem:
    """Q-learning tabular: escolhe entre pergunta aberta e pista guiada."""

    ACOES = ("pergunta", "pista")

    def __init__(self, caminho=None, sorte=None):
        self.caminho = Path(caminho) if caminho else Path(__file__).with_name("aprendizagem.json")
        self.q = {}
        self.sorte = sorte if sorte is not None else random.Random()
        self.alpha = 0.5
        self.gamma = 0.95
        self.epsilon = 0.15
        self.carregar()

    def carregar(self):
        try:
            dados = json.loads(self.caminho.read_text(encoding="utf-8"))
            if isinstance(dados, dict):
                for estado, valores in dados.items():
                    if isinstance(valores, dict):
                        self.q[estado] = {acao: float(valores.get(acao, 0))
                                          for acao in self.ACOES}
        except (FileNotFoundError, OSError, ValueError, TypeError):
            self.q = {}

    def guardar(self):
        try:
            self.caminho.write_text(json.dumps(self.q, indent=2, ensure_ascii=False),
                                    encoding="utf-8")
        except OSError:
            pass  # A aplicação continua mesmo se a pasta não permitir escrita.

    def valores(self, estado):
        return self.q.setdefault(estado, {acao: 0.0 for acao in self.ACOES})

    def escolher(self, estado):
        valores = self.valores(estado)
        if self.sorte.random() < self.epsilon:
            return self.sorte.choice(self.ACOES)
        melhor = max(valores.values())
        empatadas = [a for a in self.ACOES if valores[a] == melhor]
        return self.sorte.choice(empatadas)

    def atualizar(self, estado, acao, recompensa, novo_estado, terminal=False):
        atual = self.valores(estado)[acao]
        futuro = 0 if terminal else max(self.valores(novo_estado).values())
        self.q[estado][acao] = atual + self.alpha * (
            recompensa + self.gamma * futuro - atual
        )
        self.guardar()

    def limpar(self):
        self.q = {}
        self.guardar()


class AgenteTutor:
    def __init__(self, aprendizagem):
        self.aprendizagem = aprendizagem

    def planear(self, etapa, tipo):
        if etapa == 1:
            origem = "dividir pelo coeficiente"
        elif tipo == "sinal":
            origem = "identificar operação"
        else:
            origem = "início"
        return bfs(origem)

    def ajudar(self, exercicio, etapa, resultado):
        if resultado.concluido:
            return ("Terminaste o exercício. Muito bem!", None, None)
        tipo = resultado.tipo
        estado = f"{etapa}:{tipo}"
        estilo = self.aprendizagem.escolher(estado)
        b = exercicio.b
        if etapa == 1:
            pergunta = "O que precisas de fazer para deixar apenas o x num dos membros?"
            pista = (f"O x está multiplicado por {exercicio.a}. "
                     "Que operação inversa podes aplicar aos dois membros?")
        elif tipo == "sinal":
            pergunta = "Ao mudar um termo de membro, deves manter ou inverter a operação?"
            pista = (f"Na equação há um termo {'+' if b > 0 else '-'}{abs(b)}. "
                     "Que operação o anula nos dois membros?")
        elif tipo == "conta":
            pergunta = "Consegues confirmar a conta feita do lado direito da igualdade?"
            pista = "Repete a adição ou subtração dos termos com atenção aos sinais."
        elif tipo == "solucao_errada":
            pergunta = "Se substituíres x pelo teu número, os dois membros ficam iguais?"
            pista = "Confere primeiro o termo com x e depois a operação com a constante."
        elif tipo == "formato" or tipo == "vazio":
            pergunta = "Qual é o primeiro passo para isolar o termo que contém x?"
            pista = "Experimenta escrever um passo intermédio do tipo 'ax = número'."
        else:
            pergunta = "Qual é a operação inversa que te permite isolar o termo com x?"
            pista = (f"Começa por anular o termo {'+' if b > 0 else '-'}{abs(b)} "
                     "em ambos os membros.")
        return (pergunta if estilo == "pergunta" else pista, estado, estilo)


class Motor:
    """Coordena o turno: um pedido, uma verificação e uma resposta do tutor."""

    def __init__(self, caminho_aprendizagem=None, sorte=None):
        self.comunicacao = Comunicacao()
        self.verificador = AgenteVerificador()
        self.aprendizagem = Aprendizagem(caminho_aprendizagem, sorte)
        self.tutor = AgenteTutor(self.aprendizagem)
        self.indice = 0
        self.turno = 0
        self.etapa = 0
        self.tentativas = []
        self.pendente = None
        self.resolvido = False
        self.tutor_texto = "Por onde começarias? Escreve a primeira transformação da equação."
        self.ultima_avaliacao = "Aguardando a primeira tentativa."
        self.ultimo_plano = self.tutor.planear(0, "inicio")

    @property
    def exercicio(self):
        return EXERCICIOS[self.indice]

    def selecionar(self, indice):
        if indice not in range(len(EXERCICIOS)):
            raise ValueError("Exercício inexistente")
        self.indice = indice
        self.etapa = 0
        self.tentativas = []
        self.pendente = None
        self.resolvido = False
        self.tutor_texto = "Por onde começarias? Escreve a primeira transformação da equação."
        self.ultima_avaliacao = "Aguardando a primeira tentativa."
        self.ultimo_plano = self.tutor.planear(0, "inicio")

    def responder(self, tentativa):
        if self.resolvido:
            return Resultado("terminado", "Este exercício já está concluído. Escolhe outro.", False, True)
        self.turno += 1
        conversa = self.turno
        self.comunicacao.enviar("Aluno", "Verificador", "REQUEST",
                                f"Analisar tentativa do exercício {self.indice + 1}", conversa)
        self.comunicacao.enviar("Verificador", "Aluno", "AGREE",
                                "Pedido recebido", conversa)
        antes = self.etapa
        resultado = self.verificador.agir(tentativa, self.exercicio, self.etapa)
        self.ultima_avaliacao = resultado.mensagem
        self.comunicacao.enviar("Verificador", "Tutor", "INFORM",
                                f"Resultado: {resultado.tipo}", conversa)
        if resultado.progresso:
            self.etapa = 2 if resultado.concluido else 1
        if self.pendente is not None:
            estado, acao = self.pendente
            recompensa = (10 if resultado.concluido else 5 if self.etapa > antes
                          else -1 if resultado.tipo in ("repetido", "vazio") else -2)
            self.aprendizagem.atualizar(estado, acao, recompensa,
                                       f"{self.etapa}:{resultado.tipo}",
                                       terminal=resultado.concluido)
            self.pendente = None
        self.comunicacao.enviar("Tutor", "Verificador", "AGREE",
                                "Resultado recebido; vou preparar o feedback", conversa)
        ajuda, estado, acao = self.tutor.ajudar(self.exercicio, self.etapa, resultado)
        self.tutor_texto = ajuda
        self.ultimo_plano = self.tutor.planear(self.etapa, resultado.tipo)
        if not resultado.concluido:
            self.pendente = (estado, acao)
        self.comunicacao.enviar("Tutor", "Aluno", "INFORM", ajuda, conversa)
        self.tentativas.append((tentativa.strip(), resultado.tipo))
        self.resolvido = resultado.concluido
        return resultado
