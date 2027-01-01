"""Análise fixa bilateral da configuração Unbound. Sem acesso ao acervo."""
from fractions import Fraction
from math import comb, fsum


def cauda(k, n):
    if not (0 <= k <= n):
        raise ValueError('contagem inválida')
    return min(Fraction(1), Fraction(2 * sum(comb(n, j) for j in range(min(k, n-k)+1)), 2**n))


def inferior(k, n, cauda_unilateral=1/80):
    # A cauda padrão mantém o intervalo bilateral de 97,5% de avaliar().
    if not k:
        return 0.
    lo, hi = 0., 1.
    for _ in range(55):
        p = (lo + hi)/2
        if fsum(comb(n,j)*p**j*(1-p)**(n-j) for j in range(k,n+1)) < cauda_unilateral:
            lo = p
        else:
            hi = p
    return lo


def avaliar(pares, previstos):
    """Mapa id de instalação -> (sonda, semântica, validação) binárias de sucesso.
    previstos contém os IDs únicos admitidos após auditoria cega do manifesto.
    Ausência de previsão ou referência suspende a inferência.
    """
    if len(previstos) != 30 or len(set(previstos)) != 30 or set(pares) != set(previstos):
        raise ValueError('painel incompleto ou divergente')
    a = b = 0
    for s, m, v in pares.values():
        if not all(type(x) is int and x in (0,1) for x in (s,m,v)):
            raise ValueError('cobertura ou referência incompleta')
        a += s != v and m == v
        b += m != v and s == v
    n = len(pares)
    p = cauda(a,a+b)
    ic = (inferior(a,n) - (1-inferior(n-b,n)), (1-inferior(n-a,n)) - inferior(b,n))
    return dict(so_sonda_erra=a, so_semantica_erra=b, empates=n-a-b,
                diferenca=(a-b)/n, p=float(p), rejeita=p <= Fraction(1,20), ic95=ic)


if __name__ == '__main__':
    assert cauda(0,0) == 1 and cauda(0,5) > Fraction(1,20) > cauda(0,6)
    painel = {i:(1,1,1) for i in range(30)}
    assert avaliar(painel,range(30))['p'] == 1
    for s in (0,1):
        painel.update({i:(s,1-s,1) for i in range(6)})
        r = avaliar(painel,range(30))
        assert r['rejeita'] and r['empates'] == 24 and r['diferenca'] == (1-2*s)*6/30
    for ruim in ({}, {**painel,0:(None,1,0)}, {**painel,0:(0,1,None)}):
        try:
            avaliar(ruim,range(30))
        except ValueError:
            continue
        raise AssertionError('deveria suspender')
    print('DNS OK, apenas dados artificiais')

def grade():
    from hashlib import sha256
    filas=[]
    for i in range(1,31):
        nomes=['AM','AR','D','E','F','G','H']
        if i==1: filas.append('AM01'); nomes.remove('AM')
        filas.extend(sorted((f'{x}{i:02}' for x in nomes),key=lambda x:sha256(('DNS-1539-8s/'+x).encode()).digest()))
    return filas
if __name__=='__main__':
    assert len(set(grade()))==len(grade())==210 and grade()[0]=='AM01'
