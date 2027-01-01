"""Reconstrói as tabelas do experimento a partir dos pares, sem rede."""
import argparse
import hashlib
import json
import statistics
import sys
from collections import Counter
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ))
from dns import avaliar, grade

SEG = 10**9
SHA = 'b8416b387c2173968ec65b3487cada132132ebc23eeccd842d85578a5c5c3861'
CONDICOES = ('AM', 'AR', 'D', 'E', 'F', 'G', 'H')


def exigir(ok, causa):
    if not ok:
        raise ValueError(causa)


def classe(cond, resposta):
    """Compara a validação com a visão atual. O TTL é avaliado à parte."""
    inicio, fim, rr = resposta[:3]
    if rr is None:
        return 'silencio'
    if rr == 'NX':
        return 'negativa_legitima' if cond == 'F' else 'negativa_falsa'
    if rr == 'A2' or cond == 'F':
        return 'divergente'
    exigir(rr == 'A3', 'conteúdo desconhecido')
    return 'no_prazo' if fim - inicio <= SEG else 'tardia'


def conferir(r):
    """A cobertura, a ordem e os prazos são condições de análise."""
    cid = r['id']
    cond = cid[:-2]
    a, b = r['a'], r['b']
    exigir(a[0] == 0 and r['selos'][0] < 0 <= a[1] <= r['selos'][1] < b[0], cid)
    exigir(r['fixas'] == [1, int(cond in ('G', 'H')), 1], cid)
    for papel in (a, b):
        ini, fim, rr = papel[:3]
        exigir(fim >= ini and rr in ('A2', 'A3', 'NX', None), cid)
        exigir(rr is not None or fim - ini >= 6 * SEG, cid)
        if cond in ('G', 'H'):
            base, anterior, troca = papel[3:]
            espera = 2 * SEG if cond == 'G' else 11200000000
            exigir(anterior == 'A2' and base < troca < ini and ini - base >= espera, cid)
    if cond in ('AM', 'AR'):
        exigir(abs(b[0] - 8 * SEG) <= SEG // 10, cid)
        exigir(r['diretos'] == [[2, None], [3, 'A3']], cid)
    if cond == 'AM':
        exigir(r['reinicio'] is None, cid)
    else:
        exigir(r['selos'][1] < r['reinicio'] < b[0], cid)
    previsto = int(a[2] in ('A2', 'A3') and a[1] <= SEG)
    exigir(r['sonda'] == previsto, cid)


def carregar():
    dados = (RAIZ.parent / 'dados' / 'pares.jsonl').read_bytes()
    exigir(hashlib.sha256(dados).hexdigest() == SHA, 'arquivo de dados alterado')
    linhas = list(map(json.loads, dados.splitlines()))
    exigir([r['id'] for r in linhas] == grade(), 'grade incompleta ou fora de ordem')
    for r in linhas:
        conferir(r)
    return {c: [r for r in linhas if r['id'][:-2] == c] for c in CONDICOES}


def principal(painel):
    """Os mesmos casos sustentam os seis preditores e o contraste pareado."""
    am = painel['AM']
    pares = {r['id']: (r['sonda'], r['fixas'][2], int(classe('AM', r['b']) == 'no_prazo'))
             for r in am}
    nomes = ['sonda', 'caminho', 'todos', 'semantica', 'sempre', 'nunca']
    erros = {k: [0, 0] for k in nomes}
    matriz = [[0, 0], [0, 0]]
    for r in am:
        s, _, y = pares[r['id']]
        matriz[1-s][1-y] += 1
        for k, p in zip(nomes, [s, *r['fixas'], 1, 0], strict=True):
            erros[k][0] += p > y
            erros[k][1] += p < y
    return dict(matriz=matriz, erros=erros, cobertura=len(am),
                contraste=avaliar(pares, [k for k in grade() if k.startswith('AM')]),
                consultas_extras_cliente=len(am),
                mediana_retorno_ou_censura_ns=statistics.median(r['a'][1] for r in am),
                mediana_selo_ns=statistics.median(r['selos'][1] for r in am),
                mediana_intervalo_ns=statistics.median(r['b'][0] for r in am))


def conteudo(painel):
    return {c: Counter(classe(c, r['b']) for r in linhas) for c, linhas in painel.items()}


def contatos(r, papel):
    """Exclui aquecimentos e controles diretos. Preserva tentativas repetidas."""
    return [q for q in r['consultas'] if q[1] == papel and q[0] >= r[papel][0]]


def mecanismo(painel):
    saida = {}
    for c in ('AM', 'AR'):
        destinos, canais, memoria = Counter(), Counter(), Counter()
        for r in painel[c]:
            a, b = contatos(r, 'a'), contatos(r, 'b')
            primeiro = lambda qs: str(qs[0][2]) if qs else 'nenhum'
            destinos[primeiro(a) + '-' + primeiro(b)] += 1
            comuns = {tuple(q[2:]) for q in a} & {tuple(q[2:]) for q in b}
            canais['reusou' if comuns else 'sem_reuso'] += 1
            memoria[sum(m[1] == 'antes_b' for m in r['memoria'])] += 1
        saida[c] = dict(primeiros=destinos, canais=canais, entradas_antes_b=memoria)
    return saida


def validade(painel):
    saida = {}
    for c in ('G', 'H'):
        casos = Counter()
        for r in painel[c]:
            inicio, _, rr, base, _, _ = r['b']
            idade = inicio - base
            janela = 'antes' if idade < 10 * SEG else 'depois' if idade > 10 * SEG else 'limiar'
            casos[f'{janela}/{rr}/contatos={len(contatos(r, "b"))}'] += 1
        saida[c] = casos
    return saida


def amostra(painel):
    return {c: Counter(r['zona'] for r in linhas) for c, linhas in painel.items()}


def minimo(painel):
    exigir(classe('AM', [0, SEG, 'A3']) == 'no_prazo', 'limite inclusivo')
    exigir(classe('AM', [0, SEG+1, 'A3']) == 'tardia', 'limite excedido')
    exigir(classe('D', [0, 1, 'A2']) == 'divergente', 'visão')
    exigir(classe('E', [0, 1, 'NX']) != classe('F', [0, 1, 'NX']), 'negativas')
    exigir(classe('AR', [0, 6*SEG, None]) == 'silencio', 'censura')
    return {c: len(v) for c, v in painel.items()}


if __name__ == '__main__':
    rotinas = (amostra, principal, mecanismo, conteudo, validade)
    opcoes = {f.__name__: f for f in (*rotinas, minimo)}
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('parte', choices=['tudo', *opcoes])
    parte = cli.parse_args().parte
    painel = carregar()
    funcoes = rotinas if parte == 'tudo' else (opcoes[parte],)
    print(json.dumps({f.__name__: f(painel) for f in funcoes}, indent=2, sort_keys=True))
