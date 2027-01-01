"""Resultados descritivos adicionais das tabelas e figuras do artigo."""
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path
from statistics import median

raiz = Path(__file__).resolve().parent
sys.path.insert(0, str(raiz))
from reproduzir import carregar, classe, contatos, exigir, principal


def relatorio():
    painel = carregar()
    data = (raiz / 'complemento.jsonl').read_bytes()
    exigir(hashlib.sha256(data).hexdigest() == '81c63ec721ce030c416cac117bfe1353085123d5464918276eff6cddbe4b49ca', 'complemento alterado')
    obs = {x['id']: x for x in map(json.loads, data.splitlines())}
    exigir(set(obs) == {r['id'] for grupo in painel.values() for r in grupo}, 'cobertura')
    am = painel['AM']
    saida = {'tabela3': principal(painel), 'tabela4': {}, 'tabela5': {}}
    saida['mediana_regra_us'] = median(obs[r['id']]['custo_ns'] for r in am) / 1000
    saida['mediana_sonda_atendida_ms'] = median(r['a'][1] for r in am if r['sonda']) / 1e6
    faixa = Counter()
    for r in am:
        rt = {v[2]:v[-1] for v in r['memoria'] if v[1] == 'antes_b'}
        faixa[str(rt.get(2, 376) - rt[3])] += 1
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
        saida['tabela4'][c] = dict(casos=casos, atendidas=len(tempos), reuso_atendidas=reuso, mediana_ms=median(tempos))
    saida['avisos_de_descarte'] = avisos
    saida['perdas_por_papel_e_segundo'] = perdas
    for c in 'DEFGH':
        grupo = painel[c]
        acertos = [classe(c, r['b']) in ('no_prazo', 'negativa_legitima') for r in grupo]
        saida['tabela5'][c] = dict(corretas=sum(acertos), erros_sonda=sum(r['sonda'] != y for r,y in zip(grupo,acertos)),
                                   erros_regra=sum(r['fixas'][2] != y for r,y in zip(grupo,acertos)),
                                   mediana_a_ms=median(r['a'][1] for r in grupo)/1e6,
                                   mediana_b_ms=median(r['b'][1]-r['b'][0] for r in grupo)/1e6,
                                   mediana_intervalo_ms=median(r['b'][0] for r in grupo)/1e6)
    saida['maior_sonda_D_ms'] = max(r['a'][1] for r in painel['D'])/1e6
    saida['negativas_E_por_contatos'] = Counter(f'{q}_{len(contatos(r,q))}' for r in painel['E'] for q in 'ab' if r[q][2]=='NX')
    return saida


if __name__ == '__main__':
    print(json.dumps(relatorio(), sort_keys=True, indent=2))
