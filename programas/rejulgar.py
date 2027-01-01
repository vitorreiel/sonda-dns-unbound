"""Recalcula o julgamento a partir das classes DNS e dos tempos relativos."""
import csv
import json
import sys
from pathlib import Path

DADOS = Path(__file__).resolve().parents[1] / 'dados'
SEG = 10**9


def conferir(condicao, local):
    if not condicao:
        raise ValueError(local)


def julgar(par, papel):
    chave = par['id']
    grupo = chave[:-2]
    ini, fim, valor, *extra = par[papel]
    tempo = fim - ini
    conferir(tempo >= 0 and valor in ('A2', 'A3', 'NX', None), chave)
    if grupo in ('G', 'H'):
        base, anterior, troca = extra
        conferir(anterior == 'A2' and base < troca < ini, chave)
        conferir(abs(ini - base - {'G': 2*SEG, 'H': 11200000000}[grupo]) <= SEG//10, chave)
        conferir(par['diretos'] == [[2, 'A3'], [3, 'A3']], chave)
    correto = valor == ('NX' if grupo == 'F' else 'A3')
    no_prazo = valor is not None and tempo <= SEG
    if valor is None:
        conferir(tempo >= 6*SEG, chave)
        classe = 'silencio'
    else:
        classe = ('correta' if correto else 'errada') + ('_no_prazo' if no_prazo else '_tardia')
    destinos = ''.join(str(d) for t, r, d, _ in sorted(par['consultas'])
                       if r == papel and t >= ini and (r == 'b' or t < par['b'][0]))
    return [classe, int(no_prazo), int(correto), tempo if valor is not None else '', destinos[:1]], destinos


def main():
    # Não lê a tabela de referência nem os campos de previsão.
    pares = list(map(json.loads, (DADOS / 'pares.jsonl').read_bytes().splitlines()))
    grade = {f'{g}{i:02}' for g in ('AM', 'AR', 'D', 'E', 'F', 'G', 'H') for i in range(1,31)}
    conferir(len(pares) == len(grade) and {p['id'] for p in pares} == grade, 'grade')
    saida = []
    trajetos = {}
    for par in sorted(pares, key=lambda p:p['id']):
        chave = par['id']
        linha = [chave]
        for papel in 'ab':
            campos, seq = julgar(par, papel)
            linha.extend(campos)
            if chave[:-2] in ('AM', 'AR'):
                trajetos[chave, papel] = seq, campos[0] == 'silencio'
        saida.append(linha)

    # Confere separadamente as evidências de envio, resposta e descarte.
    with (DADOS / 'encaminhador.csv').open(newline='') as arq:
        for log in csv.DictReader(arq):
            chave = log['id']
            for papel in 'ab':
                seq, silencio = trajetos.pop((chave, papel))
                conferir(seq and log[papel+'_envios'] == seq, chave)
                conferir(log[papel+'_resposta'] == 'A3', chave)
                conferir(int(log[papel+'_descarte']) == int(silencio), chave)
                conferir(silencio == (seq[0] == '2'), chave)
    conferir(not trajetos, 'evidência incompleta')
    out = csv.writer(sys.stdout, lineterminator='\n')
    campos = ['classe', 'prazo_ok', 'conteudo_ok', 'latencia_ns', 'primeiro']
    out.writerow(['id'] + [r+'_'+c for r in 'ab' for c in campos])
    out.writerows(saida)


if __name__ == '__main__':
    main()
