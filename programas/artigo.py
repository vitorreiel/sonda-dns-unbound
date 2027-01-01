"""Resultados descritivos adicionais das tabelas e figuras do artigo."""
import hashlib
import json
import sys
from collections import Counter
from fractions import Fraction
from math import comb
from pathlib import Path
from statistics import median

raiz = Path(__file__).resolve().parent
sys.path.insert(0, str(raiz))
from dns import inferior
from reproduzir import carregar, classe, contatos, exigir, principal


def previsto_observado(am, erros, rto_correto):
    """Tabela 4. Previsões registradas em c8b45b4 e observações de AM."""
    sonda_perdida, sonda_respondida = [], []
    for r in am:
        entrega = classe('AM', r['b']) == 'no_prazo'
        (sonda_respondida if r['sonda'] else sonda_perdida).append(entrega)

    linhas = (
        ('erro_sonda', 0.75, sum(erros['sonda']), len(am)),
        ('erro_regra', 0.25, sum(erros['semantica']), len(am)),
        ('sonda_comeca_pelo_silencioso', 0.50,
         sum(contatos(r, 'a')[0][2] == 2 for r in am), len(am)),
        ('entrega_apos_sonda_perdida', 1.0, sum(sonda_perdida), len(sonda_perdida)),
        ('perda_apos_sonda_respondida', 0.50,
         sonda_respondida.count(False), len(sonda_respondida)),
    )
    tabela = {}
    for nome, previsto, k, n in linhas:
        tabela[nome] = dict(previsto=previsto, observados=k, total=n,
                            ic95=[inferior(k, n, 0.025), 1 - inferior(n-k, n, 0.025)])
    tabela['tempo_limite_destino_correto_ms'] = dict(
        previsto=284, observado=[min(rto_correto), max(rto_correto)])
    return tabela


def teste_binomial_bilateral(linha):
    """Soma as massas sob H0 que não excedem a massa observada."""
    k, n = linha['observados'], linha['total']
    p = Fraction(str(linha['previsto']))
    # O denominador é comum. Usar inteiros inclui empates sem tolerância.
    pesos = [comb(n, i) * p.numerator**i * (p.denominator - p.numerator)**(n-i)
             for i in range(n + 1)]
    valor_p = sum(peso for peso in pesos if peso <= pesos[k]) / p.denominator**n
    return dict(observados=k, total=n, previsto=linha['previsto'],
                alternativa='bilateral', p=valor_p)


def relatorio():
    painel = carregar()
    data = (raiz.parent / 'dados' / 'complemento.jsonl').read_bytes()
    exigir(hashlib.sha256(data).hexdigest() == '81c63ec721ce030c416cac117bfe1353085123d5464918276eff6cddbe4b49ca', 'complemento alterado')
    obs = {x['id']: x for x in map(json.loads, data.splitlines())}
    exigir(set(obs) == {r['id'] for grupo in painel.values() for r in grupo}, 'cobertura')
    am = painel['AM']
    saida = {'tabela3': principal(painel), 'tabela5': {}, 'tabela6': {}}
    saida['mediana_regra_us'] = median(obs[r['id']]['custo_ns'] for r in am) / 1000
    saida['mediana_sonda_atendida_ms'] = median(r['a'][1] for r in am if r['sonda']) / 1e6
    faixa, rto_correto = Counter(), []
    for r in am:
        rt = {v[2]: v[-1] for v in r['memoria'] if v[1] == 'antes_b'}
        faixa[str(rt.get(2, 376) - rt[3])] += 1
        rto_correto.append(rt[3])
    saida['tabela4'] = previsto_observado(am, saida['tabela3']['erros'], rto_correto)
    saida['teste_binomial_erro_sonda'] = teste_binomial_bilateral(saida['tabela4']['erro_sonda'])
    saida['figura2_distancia_ms'] = faixa
    perdas, avisos = Counter(), 0
    for c in ('AM', 'AR'):
        casos, tempos, reuso = Counter(), [], 0
        for r in painel[c]:
            d = obs[r['id']]
            a, b = contatos(r, 'a'), contatos(r, 'b')
            casos[f"sonda{r['sonda']}_destino{b[0][2]}"] += 1
            exigir((r['b'][2] == 'A3') == (b[0][2] == 3), r['id'])
            if r['b'][2] == 'A3':
                tempos.append((r['b'][1]-r['b'][0])/1e6)
                reuso += any(q[2:] == b[0][2:] for q in a)
            ausentes = [q for q in 'ab' if r[q][2] is None]
            exigir(len(ausentes) == d['descartes'] and ausentes == [q for q, _ in d['respostas']], r['id'])
            avisos += d['descartes']
            for q, t in d['respostas']:
                contatos_q = contatos(r, q)
                exigir(contatos_q[-1][2] == 3 and contatos_q[-1][0] <= r[q][0]+t, r['id'])
                perdas[f'{q}_{round(t/1e9)}s'] += 1
                if r['id'] == 'AM02' and q == 'a':
                    saida['figura3_ms'] = {'chegadas': [w[0]/1e6 for w in a], 'resposta': t/1e6}
        saida['tabela5'][c] = dict(casos=casos, atendidas=len(tempos), reuso_atendidas=reuso, mediana_ms=median(tempos))
    saida['avisos_de_descarte'] = avisos
    saida['perdas_por_papel_e_segundo'] = perdas
    for c in 'DEFGH':
        grupo = painel[c]
        acertos = [classe(c, r['b']) in ('no_prazo', 'negativa_legitima') for r in grupo]
        saida['tabela6'][c] = dict(corretas=sum(acertos), erros_sonda=sum(r['sonda'] != y for r,y in zip(grupo,acertos)),
                                   erros_regra=sum(r['fixas'][2] != y for r,y in zip(grupo,acertos)),
                                   mediana_a_ms=median(r['a'][1] for r in grupo)/1e6,
                                   mediana_b_ms=median(r['b'][1]-r['b'][0] for r in grupo)/1e6,
                                   mediana_intervalo_ms=median(r['b'][0] for r in grupo)/1e6)
    saida['maior_sonda_D_ms'] = max(r['a'][1] for r in painel['D'])/1e6
    saida['negativas_E_por_contatos'] = Counter(f'{q}_{len(contatos(r,q))}' for r in painel['E'] for q in 'ab' if r[q][2]=='NX')
    return saida


if __name__ == '__main__':
    print(json.dumps(relatorio(), sort_keys=True, indent=2))
