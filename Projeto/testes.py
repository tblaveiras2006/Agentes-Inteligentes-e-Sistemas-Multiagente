
import random
import tempfile
import unittest
from pathlib import Path
from motor import EXERCICIOS, AgenteVerificador, Aprendizagem, Motor, bfs


class TestesTutor(unittest.TestCase):
    def setUp(self):
        self.verificador = AgenteVerificador()

    def test_solucoes_dos_tres_exercicios(self):
        for exercicio in EXERCICIOS:
            texto = f"x = {exercicio.solucao}"
            self.assertTrue(self.verificador.agir(texto, exercicio, 0).concluido)

    def test_passo_intermedio(self):
        ex = EXERCICIOS[0]
        self.assertEqual(self.verificador.agir("2x = 11 - 3", ex, 0).tipo, "passo_certo")
        self.assertEqual(self.verificador.agir("2x = 8", ex, 1).tipo, "repetido")

    def test_erro_sinal(self):
        self.assertEqual(self.verificador.agir("2x = 11 + 3", EXERCICIOS[0], 0).tipo, "sinal")
        self.assertEqual(self.verificador.agir("3x = 10 - 5", EXERCICIOS[1], 0).tipo, "sinal")

    def test_formato_nao_executa_codigo(self):
        texto = "__import__('os').system('echo erro')"
        self.assertEqual(self.verificador.agir(texto, EXERCICIOS[0], 0).tipo, "formato")

    def test_entrada_gigante_nao_rebenta(self):
        for texto in ("9" * 5000, "x = " + "9" * 5000):
            self.assertEqual(self.verificador.agir(texto, EXERCICIOS[0], 0).tipo, "formato")

    def test_bfs_encontra_plano(self):
        plano = bfs("identificar operação")
        self.assertEqual(plano[0], "identificar operação")
        self.assertEqual(plano[-1], "verificar resultado")
        self.assertEqual(len(bfs("início")), 4)

    def test_comunicacao_e_progressao(self):
        with tempfile.TemporaryDirectory() as pasta:
            motor = Motor(Path(pasta) / "q.json", random.Random(1))
            self.assertEqual(motor.responder("2x = 11 + 3").tipo, "sinal")
            self.assertEqual(motor.responder("2x = 8").tipo, "passo_certo")
            self.assertEqual(motor.etapa, 1)
            self.assertTrue(motor.responder("x = 4").concluido)
            self.assertTrue(motor.resolvido)
            self.assertEqual(len(motor.comunicacao.historico), 15)
            self.assertTrue(any(m.performativa == "REQUEST"
                                for m in motor.comunicacao.historico))
            self.assertTrue((Path(pasta) / "q.json").exists())

    def test_mudar_exercicio_preserva_aprendizagem(self):
        with tempfile.TemporaryDirectory() as pasta:
            motor = Motor(Path(pasta) / "q.json", random.Random(2))
            motor.responder("x = 100")
            motor.responder("x = 4")
            self.assertTrue(motor.aprendizagem.q)
            motor.selecionar(1)
            self.assertEqual(motor.etapa, 0)
            self.assertFalse(motor.resolvido)
            self.assertTrue(motor.aprendizagem.q)

    def test_q_learning_atualiza_valor(self):
        with tempfile.TemporaryDirectory() as pasta:
            agente = Aprendizagem(Path(pasta) / "q.json", random.Random(5))
            agente.atualizar("0:sinal", "pista", 5, "1:passo_certo")
            self.assertEqual(agente.q["0:sinal"]["pista"], 2.5)
            copia = Aprendizagem(Path(pasta) / "q.json")
            self.assertEqual(copia.q["0:sinal"]["pista"], 2.5)


if __name__ == "__main__":
    unittest.main()
