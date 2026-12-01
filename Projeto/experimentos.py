
import csv
from pathlib import Path
from motor import EXERCICIOS, AgenteVerificador

CASOS = [
    (1, 'x = 4', 'certo'),
    (2, 'x = 5', 'certo'),
    (3, 'x = 3', 'certo'),
    (1, '2x = 14', 'sinal'),
    (2, '3x = 5', 'sinal'),
    (3, '4x = 28', 'sinal'),
    (1, '2x = 8', 'passo_certo'),
    (2, '3x = 15', 'passo_certo'),
    (3, '4x = 12', 'passo_certo'),
    (1, '', 'vazio'),
    (1, '__import__("os")', 'formato'),
    (1, 'x = 123', 'solucao_errada'),
    (1, '2x + 3 = 11', 'repetido'),
    (1, 'x===4', 'formato'),
]


def main():
    v = AgenteVerificador()
    destino = Path(__file__).with_name('resultados') / 'avaliacao_funcional.csv'
    destino.parent.mkdir(exist_ok=True)
    linhas = []
    for i, (indice, entrada, esperado) in enumerate(CASOS, 1):
        ex = EXERCICIOS[indice - 1]
        obtido = v.agir(entrada, ex, 0).tipo
        linhas.append({'caso': i, 'equacao': ex.enunciado, 'entrada': entrada,
                       'esperado': esperado, 'obtido': obtido,
                       'correto': 'SIM' if esperado == obtido else 'NAO'})
    with destino.open('w', newline='', encoding='utf-8') as f:
        escritor = csv.DictWriter(f, fieldnames=linhas[0].keys())
        escritor.writeheader()
        escritor.writerows(linhas)
    total = len(linhas)
    aprovados = sum(linha['correto'] == 'SIM' for linha in linhas)
    print(f'Avaliacao funcional: {aprovados}/{total} casos corretos')
    print(f'CSV: {destino}')
    if aprovados != total:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
