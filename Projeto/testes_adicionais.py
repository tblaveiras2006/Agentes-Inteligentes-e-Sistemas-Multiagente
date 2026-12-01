
import random
import tempfile
import unittest
from pathlib import Path
from motor import EXERCICIOS, AgenteVerificador, Motor, Aprendizagem, bfs


class TestesAdicionais(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / 'q.json'

    def test_three_equations_require_only_valid_solutions(self):
        check = AgenteVerificador()
        for ex in EXERCICIOS:
            with self.subTest(ex=ex.enunciado):
                self.assertTrue(check.agir(f'x={ex.solucao}', ex, 0).concluido)
                self.assertFalse(check.agir(f'x={ex.solucao+1}', ex, 0).concluido)

    def test_wrong_sign_explanations(self):
        check = AgenteVerificador()
        for ex in EXERCICIOS:
            mistake = f'{ex.a}x = {ex.c + ex.b}'
            with self.subTest(ex=ex.enunciado):
                self.assertEqual('sinal', check.agir(mistake, ex, 0).tipo)

    def test_empty_unsafe_and_malformed_input(self):
        check = AgenteVerificador()
        for answer, expected in [('', 'vazio'), ('abc', 'formato'),
                                 ('x===4', 'formato'), ('__import__("os")', 'formato')]:
            with self.subTest(answer=answer):
                self.assertEqual(expected, check.agir(answer, EXERCICIOS[0], 0).tipo)

    def test_dialogue_after_error_does_not_reveal_solution(self):
        m = Motor(self.path, random.Random(1))
        m.responder('2x = 11 + 3')
        self.assertFalse(m.resolvido)
        self.assertNotIn('x = 4', m.tutor_texto)
        self.assertNotIn('x=4', m.tutor_texto)
        self.assertTrue(m.tutor_texto.endswith('?'))

    def test_three_turns_pass_fifteen_messages(self):
        m = Motor(self.path, random.Random(1))
        for answer in ('2x = 11 + 3', '2x = 8', 'x = 4'):
            m.responder(answer)
        self.assertEqual(15, len(m.comunicacao.historico))
        self.assertEqual(list(range(1, 16)), [s.id for s in m.comunicacao.historico])
        self.assertEqual({'REQUEST', 'INFORM', 'AGREE'}, {s.performativa for s in m.comunicacao.historico})

    def test_learning_is_persistent_and_reversible(self):
        a = Aprendizagem(self.path, random.Random(0))
        a.atualizar('0:sinal', 'pista', 5, '1:certo')
        self.assertEqual(2.5, a.q['0:sinal']['pista'])
        b = Aprendizagem(self.path)
        self.assertEqual(2.5, b.q['0:sinal']['pista'])
        b.limpar()
        c = Aprendizagem(self.path)
        self.assertEqual({}, c.q)

    def test_bfs_routing_supports_goal(self):
        self.assertEqual(['dividir pelo coeficiente', 'verificar resultado'],
                         bfs('dividir pelo coeficiente'))
        self.assertEqual([], bfs('unknown concept'))

    def test_switch_does_not_delete_learned_values(self):
        m = Motor(self.path, random.Random(3))
        m.responder('2x = 100')
        m.responder('x = 4')
        before = {key: val.copy() for key, val in m.aprendizagem.q.items()}
        m.selecionar(2)
        self.assertEqual(before, m.aprendizagem.q)
        self.assertFalse(m.resolvido)
        self.assertEqual(0, m.etapa)


if __name__ == '__main__':
    unittest.main()
