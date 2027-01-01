"""Cálculos descritivos sobre os registros fixos, sem novas consultas."""
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from reproduzir import carregar, contatos, exigir


def entregue(evento, prazo_ms):
    inicio, fim, resposta = evento[:3]
    return resposta == 'A3' and fim - inicio <= prazo_ms * 1_000_000


def erros(grupo, prazo_ms):
    """Reclassifica os dois papéis na condição principal pelo mesmo prazo."""
    pares = [(entregue(r['a'], prazo_ms), entregue(r['b'], prazo_ms)) for r in grupo]
    return dict(sempre=sum(not b for a, b in pares),
                inverter=sum(a == b for a, b in pares),
                repetir=sum(a != b for a, b in pares),
                nunca=sum(b for a, b in pares))


def relatorio():
    painel = carregar()
    am = painel['AM']
    latencias = []
    margens = Counter()
    tempos = Counter()
    for r in am:
        for q in 'ab':
            ini, fim, rr = r[q][:3]
            exigir(rr in (None, 'A3'), r['id'])
            if rr is not None:
                latencias.append(fim - ini)
        if not r['sonda']:
            limites = {v[2]: v[-1] for v in r['memoria'] if v[1] == 'antes_b'}
            margens[str(limites[2] - limites[3] - 400)] += 1
            primeiro = next(t for t, _, destino, _ in contatos(r, 'a') if destino == 3)
            tempos[str(round((primeiro - r['a'][0]) / 1e9))] += 1
    ar = painel['AR']
    return {'erros_AM_por_prazo_ms': {str(ms): erros(am, ms) for ms in (50, 53, 1000)},
            'maior_latencia_AM_ms': max(latencias) / 1e6,
            'margem_AM_ms_apos_silencio': margens,
            'alternativa_AM_s_apos_envio': tempos,
            'erros_AR': {'sonda': sum(r['sonda'] != entregue(r['b'], 1000) for r in ar),
                         'regra': sum(r['fixas'][2] != entregue(r['b'], 1000) for r in ar)}}


if __name__ == '__main__':
    print(json.dumps(relatorio(), sort_keys=True, indent=2))
