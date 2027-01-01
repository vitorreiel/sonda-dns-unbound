# Limites da Sondagem Ativa para Prever a Próxima Resposta de um Encaminhador DNS com Destino Silencioso

## Resumo do artigo

Em muitas redes, um aparelho pergunta o endereço de um site a um encaminhador DNS, programa que repassa a pergunta a outros servidores. Ele pode ter mais de um destino, para seguir respondendo quando um silencia. Uma consulta de teste, a sonda, parece mostrar se o serviço funciona, e este artigo avalia se ela antecipa o resultado da consulta seguinte, feita 8 s depois. Em 30 pares, cada um em máquina nova e com um de dois destinos silencioso desde o início, a sonda errou em 19, enquanto prever sempre uma resposta a tempo errou em sete. Nenhuma sonda perdida foi seguida de outra perda, e registros indicam que o encaminhador Unbound passou a evitar o destino silencioso. Com o Unbound reiniciado entre as consultas, houve perda após sonda perdida.

## Alcance da reprodução

A reanálise usa 210 pares de Unbound. Só a condição com um destino silencioso e estado mantido decide a comparação estatística. A regra recebe a configuração já carregada e a indicação de falha. Na condição principal ela equivale a prever sempre a entrega. O reinício muda em conjunto o processo, as conexões e a memória. Sem grupo sem sonda, a comparação não estima o efeito isolado de enviar uma sonda.

A versão contém dados reduzidos e programas de análise. Não cria máquinas, executa a coleta nem desenha as figuras. A Figura 1 esquematiza a bancada descrita em DADOS.md. Os cálculos abaixo permitem conferir os valores das Figuras 2 e 3. Os registros de administração, capturas e arquivos integrais da coleta ficam fora do pacote.

# Estrutura do readme.md

A pasta `dados/` reúne as observações e descreve a coleta. A pasta `programas/` contém os comandos da reanálise. A pasta `referencia/` guarda as saídas com que os resultados são comparados.

- [DADOS.md](dados/DADOS.md) descreve a bancada, a seleção, os campos e a interpretação.
- [pares.jsonl](dados/pares.jsonl) contém as observações por instalação.
- [reproduzir.py](programas/reproduzir.py) verifica a entrada, classifica os eventos e produz as tabelas em JSON.
- [dns.py](programas/dns.py) define a ordem dos pares, o teste e o intervalo de confiança.
- [esperado.json](referencia/esperado.json) registra a saída de referência. O cálculo independe desse arquivo.
- [complemento.jsonl](dados/complemento.jsonl) reúne custos, avisos de descarte e tempos de resposta dos destinos.
- [artigo.py](programas/artigo.py) reconstitui os resultados adicionais, com saída de referência em [artigo.json](referencia/artigo.json).
- [rejulgar.py](programas/rejulgar.py) confere os trajetos de [encaminhador.csv](dados/encaminhador.csv) e gera a classificação de referência em [julgamentos.csv](referencia/julgamentos.csv).
- [sensibilidade.py](programas/sensibilidade.py) refaz os cálculos descritivos de prazo, previsão e escolha do destino em [sensibilidade.json](referencia/sensibilidade.json).
- [SHA256SUMS](SHA256SUMS) permite conferir os arquivos. [CITATION.cff](CITATION.cff) identifica a versão para citação.

# Selos Considerados

Disponíveis, Funcionais, Sustentáveis e Experimentos Reprodutíveis. Os critérios de referência estão na [Trilha Principal do SBRC 2027](https://sbrc.sbc.org.br/2027/index.php/trilha-principal/). A organização segue o [guia de submissão do CTA de 2026](https://doc-artefatos.github.io/sbrc2026/subinstrucoes.html).

# Informações básicas

Para a reanálise, reserve um núcleo de CPU, 256 MiB de memória e 10 MiB de disco livre além do sistema e do Python. Ambiente de referência em Linux. O procedimento completo leva menos de um minuto em uma máquina de uso geral.

# Dependências

Python 3.11 ou posterior da série 3 com biblioteca padrão. Os comandos de conferência usam o shell, sha256sum e cmp do Linux. Não há pacotes adicionais, serviços externos ou requisitos de GPU.

# Preocupações com segurança

Use uma conta comum. Após baixar o pacote, pode desconectar a rede. A reanálise dispensa credenciais e privilégios administrativos. O comando de comparação grava apenas os arquivos de saída indicados.

# Instalação

Baixe e extraia o ZIP da versão indicada em [CITATION.cff](CITATION.cff) ou clone a tag com Git. Abra o terminal na pasta que contém este README e execute as duas últimas linhas para verificar a instalação.

```sh
git clone --branch v0.1.5 https://github.com/vitorreiel/sonda-dns-unbound.git
cd sonda-dns-unbound
python3 --version
sha256sum -c SHA256SUMS
```

Verifique a versão do Python e a confirmação de cada arquivo. Interrompa se algum resumo divergir.

# Teste mínimo

```sh
python3 -IB programas/reproduzir.py minimo
python3 -IB programas/dns.py
```

O primeiro comando verifica a grade, os prazos, o registro das previsões e casos de fronteira. Espere 30 em cada uma das sete condições. O segundo exercita o cálculo com exemplos artificiais e imprime “DNS OK, apenas dados artificiais”.

# Experimentos

Os comandos abaixo leem o mesmo arquivo dados/pares.jsonl, sem parâmetros de configuração. Cada comando usa os recursos indicados acima e deve concluir em menos de um minuto. Para verificar tudo de uma vez, escolha um nome de saída ainda livre.

```sh
python3 -IB programas/reproduzir.py tudo > obtido.json
cmp referencia/esperado.json obtido.json
python3 -IB programas/artigo.py > resultados.json
cmp referencia/artigo.json resultados.json
python3 -IB programas/rejulgar.py > obtido.csv
cmp referencia/julgamentos.csv obtido.csv
python3 -IB programas/sensibilidade.py > prazos.json
cmp referencia/sensibilidade.json prazos.json
```

O silêncio de cmp com código de saída zero confirma igualdade byte a byte. A saída omite categorias de contagem zero nos agrupamentos por condição.

## Reivindicação #1 — Composição da amostra

`python3 -IB programas/reproduzir.py amostra` mostra a distribuição das instalações por condição e zona. Cada condição soma 30. A coleta abrange cinco zonas de us-east-1.

## Reivindicação #2 — Previsão, custo e erro pareado

`python3 -IB programas/reproduzir.py principal` reconstrói a matriz de AM. As linhas representam previsão de entrega e de falha. As colunas separam entrega correta no prazo e os demais desfechos. Espere linhas [11, 7] e [12, 0]. Os erros de cada regra seguem a ordem de previsão indevida de entrega e previsão indevida de falha.

A sonda requer uma consulta adicional por par. O programa distingue tempo de retorno ou censura, tempo até o registro da previsão e intervalo entre envios. A diferença de erro da sonda menos a regra de alternativa é 0,4, com 12 discordâncias contra a sonda, nenhuma a favor e p bilateral de 0,00048828125. O campo ic95 contém os limites em proporção. Na Tabela 3, a sonda erra em 19 pares, a regra da configuração em sete e a exigência de todos os destinos em 23. O intervalo de confiança de 95% vai de 7,1 a 61,8 pontos percentuais para a diferença de 40 pontos. Em `python3 -IB programas/artigo.py`, confira a mediana do cálculo da regra em memória (5,38 µs) e a do tempo de resposta das 18 sondas atendidas (49,98 ms).

## Reivindicação #3 — Destinos e estado do resolvedor

`python3 -IB programas/reproduzir.py mecanismo` cruza o primeiro destino da sonda com o da validação. Em AM, os 12 pares que começaram pelo destino 2 passaram ao 3 na validação. Em AR, 8 seguiram no 2 e 7 passaram ao 3. Confira também as entradas de memória antes de b e o uso de um canal comum em qualquer tentativa.

## Reivindicação #4 — Conteúdo e prazo

`python3 -IB programas/reproduzir.py conteudo` classifica as validações. Espere 7 silêncios em AM e 17 em AR. Em D houve 15 respostas de outra visão. Em E houve 16 negativas falsas e em F as 30 negativas eram legítimas.

## Reivindicação #5 — Atualização e validade

`python3 -IB programas/reproduzir.py validade` usa o tempo desde o aquecimento e conta os contatos da validação. Em G, os 30 pares devolveram o endereço anterior dentro da validade, sem novo contato. Em H, os 30 devolveram o endereço atualizado depois do vencimento, com um contato por validação.

## Reivindicação #6 — Tabelas e figuras da análise

Execute `python3 -IB programas/artigo.py`. A saída usa os seguintes campos.

| Local no artigo | Campo | Resultado esperado |
|---|---|---|
| Tabela 3 | `tabela3` | Erros por previsão, matriz, diferença, intervalo e teste da condição principal |
| Tabela 4 | `tabela4` | Previsões registradas antes da coleta (revisão `c8b45b4`, 28/12/2026 às 15h01 de Fortaleza) e observações em AM. Erros da sonda e da regra: 19/30 e 7/30. A sonda começou pelo silencioso em 12/30. Houve entrega em 12/12 após sonda perdida e perda em 7/18 após sonda respondida. O tempo limite do destino correto antes da validação foi de 333 a 342 ms, ante 284 ms previstos. |
| Seção 5.1, após a Tabela 4 | `teste_binomial_erro_sonda` | Teste binomial exato bilateral de 19 erros em 30 pares AM sob proporção prevista de 0,75. Soma as probabilidades dos resultados tão ou menos prováveis que o observado sob essa hipótese. O valor de p é 0,1431774484, arredondado no artigo para 0,14. |
| Tabela 5 | `tabela5` | Após uma sonda perdida, a validação foi ao destino que responde em 12 de 12 pares com estado mantido e em 7 de 15 após reinício. As validações atendidas foram 23 e 13, com medianas de 0,5 e 43,6 ms. As 23 primeiras reutilizaram um canal da sonda. |
| Figura 2 | `figura2_distancia_ms` | Distância de 34 a 43 ms em 18 pares, 419 ms em oito e 1.171 ms em quatro. Para o destino desconhecido, usa-se 376 ms. |
| Figura 3 | `figura3_ms` | Em AM02, o destino silencioso recebeu a sonda aos 8,9 ms. A alternativa a recebeu aos 3.001,7 ms e respondeu cerca de 0,034 ms depois. |
| Perdas em AM e AR | `avisos_de_descarte`, `perdas_por_papel_e_segundo` | 27 sondas e 24 validações sem resposta ao cliente. Os destinos corretos responderam perto de 3 s em 35 casos e de 6 s em 16. Houve 51 avisos de descarte. |
| Tabela 6 | `tabela6` | Erros da sonda e da regra, nessa ordem, em D (15, 15), E (18, 16), F (30, 0), G (30, 30) e H (0, 0). |

Na Tabela 4, `previsto` e `ic95` são proporções nas cinco linhas de contagem. Os limites de `ic95` são de Clopper–Pearson bilateral de 95%. Os percentuais do artigo são `observados / total` vezes 100. Para o tempo limite, a saída traz o mínimo e o máximo observados em milissegundos. Os campos `tabela4` e `tabela5` da versão 0.1.3 passaram a `tabela5` e `tabela6` nesta versão.

O tempo do destino é medido desde o envio do cliente, mesmo quando a resolução continua depois do fim da observação no cliente. A entrega é avaliada em até um segundo. Os cerca de 0,1 ms em G dizem respeito à resposta guardada, válida pelo TTL, mas diferente da referência atual.

## Reivindicação #7 — Rejulgamento retrospectivo e localização das perdas

Execute `python3 -IB programas/rejulgar.py > obtido.csv` e `cmp referencia/julgamentos.csv obtido.csv` em uma pasta limpa. O programa `programas/rejulgar.py` aplica a regra de conteúdo e o prazo de 1 s às duas consultas de cada par de `dados/pares.jsonl`. O cálculo dispensa previsões e resultados anteriores. A comparação com `referencia/julgamentos.csv` só acontece depois e deve confirmar os 210 pares, inclusive as negativas e as respostas anteriores à troca. Só a segunda consulta julga as previsões.

O programa também compara as sequências de envio de `dados/encaminhador.csv` com as recepções nos destinos. Em AM e AR, o primeiro envio coincidiu com a primeira recepção nas 60 validações. Cada silêncio observado no cliente correspondeu a uma resposta correta recebida pelo Unbound e a um descarte por atraso. O arquivo mantém esses indicadores por consulta.

O código original do rejulgamento está em `referencia/rejulgar_original.py.txt` para inspeção. Sua execução depende dos arquivos integrais sob custódia. Esta distribuição permite repetir a classificação a partir de dados reduzidos. A decodificação dos pacotes, a verificação da origem das negativas, a extração dos registros internos e a autenticação das cópias de coleta ficam fora da reprodução.

## Reivindicação #8 — Previsões, prazo e seleção de destino

Execute `python3 -IB programas/sensibilidade.py` e compare com `referencia/sensibilidade.json`. Valem os mesmos requisitos das demais análises. Os cálculos descritivos mantêm os envios registrados e não simulam novas tentativas.

- Seção 5.1. Na condição principal, com prazo de 1 s, sempre prever entrega, inverter a sonda, repetir a sonda e nunca prever entrega produzem, nessa ordem, 7, 11, 19 e 23 erros. A inversão foi avaliada depois da coleta.
- Seção 5.2. Com reinício, a sonda erra 16 vezes e a regra erra 17. Na Figura 2, depois de uma sonda perdida com estado mantido, a diferença entre os tempos limites supera a faixa de 400 ms por 19 ms em oito pares e 771 ms em quatro.
- Seção 6. Nos mesmos pares, o destino que responde recebeu a consulta da sonda perto de 3 s em oito casos e de 6 s nos outros quatro. O campo `alternativa_AM_s_apos_envio` arredonda o instante relativo da primeira recepção nesse destino ao segundo mais próximo.
- Seção 7. A maior latência recebida entre as duas consultas da condição principal é 52,995351 ms. Entre 53 ms e 1 s a classificação não muda. A 50 ms, ao aplicar o prazo a ambas as consultas, repetir a sonda produz 22 erros e sempre prever entrega produz sete.

As leituras internas das respostas guardadas depois do descarte, descritas na Seção 5.3, dependem dos registros integrais. Os dados reduzidos permitem localizar o descarte e medir o tempo da alternativa, mas não recontar essas leituras.

# LICENSE

[Licenças](LICENSE) dos programas sob MIT e dos dados e da documentação sob CC BY 4.0. Para citar a versão usada, consulte [CITATION.cff](CITATION.cff).
