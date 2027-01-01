# O que a sonda prevê no Unbound com dois destinos TLS locais?

Uma consulta de sondagem ajuda a prever se outra consulta receberá a resposta correta em até um segundo? Comparamos a sonda à regra que verifica se resta um destino elegível. Em 30 instalações com estado mantido e um destino que descarta consultas, a sonda errou 19 vezes e a regra errou 7. Seis condições adicionais ajudam a examinar o papel do estado, das respostas divergentes, das negativas e da validade do cache.

O pacote reproduz a análise dos 210 pares de Unbound usando medições preservadas. A execução não cria novas máquinas nem repete a coleta.

# Estrutura do readme.md

O roteiro vai dos requisitos ao teste mínimo e à reprodução por resultado.

- [DADOS.md](DADOS.md) descreve a bancada, a seleção, os campos e a interpretação.
- [pares.jsonl](pares.jsonl) contém as observações por instalação.
- [reproduzir.py](reproduzir.py) verifica a entrada, classifica os eventos e produz as tabelas em JSON.
- [dns.py](dns.py) define a ordem dos pares, o teste e o intervalo de confiança.
- [esperado.json](esperado.json) registra a saída de referência. O cálculo independe desse arquivo.
- [SHA256SUMS](SHA256SUMS) permite conferir os arquivos. [CITATION.cff](CITATION.cff) identifica a versão para citação.

# Selos Considerados

Disponíveis, Funcionais, Sustentáveis e Experimentos Reprodutíveis. Os critérios de referência estão na [Trilha Principal do SBRC 2027](https://sbrc.sbc.org.br/2027/index.php/trilha-principal/). A organização segue o [guia de submissão do CTA de 2026](https://doc-artefatos.github.io/sbrc2026/subinstrucoes.html).

# Informações básicas

Para a reanálise, reserve um núcleo de CPU, 256 MiB de memória e 10 MiB de disco livre além do sistema e do Python. Ambiente de referência em Linux. O procedimento completo leva menos de um minuto em uma máquina de uso geral.

# Dependências

Python 3.11 ou posterior da série 3 com biblioteca padrão. Os comandos de conferência usam o shell, sha256sum e cmp do Linux. Não há pacotes adicionais, serviços externos ou requisitos de GPU.

# Preocupações com segurança

Use uma conta comum. Após baixar o pacote, pode desconectar a rede. A reanálise dispensa credenciais e privilégios administrativos. O comando de comparação grava apenas o arquivo de saída indicado.

# Instalação

Baixe o ZIP da versão indicada em CITATION.cff ou use a cópia fornecida para avaliação. Extraia em uma pasta vazia. Abra o terminal na pasta que contém este README e execute os comandos abaixo.

```sh
python3 --version
sha256sum -c SHA256SUMS
```

Verifique a versão do Python e a confirmação de cada arquivo. Interrompa se algum resumo divergir.

# Teste mínimo

```sh
python3 -IB reproduzir.py minimo
python3 -IB dns.py
```

O primeiro comando verifica a grade, os prazos, o registro das previsões e casos de fronteira. Espere 30 em cada uma das sete condições. O segundo exercita o cálculo com exemplos artificiais e imprime “DNS OK, apenas dados artificiais”.

# Experimentos

Os comandos abaixo leem o mesmo arquivo pares.jsonl, sem parâmetros de configuração. Cada comando usa os recursos indicados acima e deve concluir em menos de um minuto. Para verificar tudo de uma vez, escolha um nome de saída ainda livre.

```sh
python3 -IB reproduzir.py tudo > obtido.json
cmp esperado.json obtido.json
```

O silêncio de cmp com código de saída zero confirma igualdade byte a byte. A saída omite categorias de contagem zero nos agrupamentos por condição.

## Reivindicação #1 — Composição da amostra

`python3 -IB reproduzir.py amostra` mostra a distribuição das instalações por condição e zona. Cada condição soma 30. A coleta abrange cinco zonas de us-east-1.

## Reivindicação #2 — Previsão, custo e erro pareado

`python3 -IB reproduzir.py principal` reconstrói a matriz de AM. As linhas representam previsão de entrega e de falha. As colunas separam entrega correta no prazo e os demais desfechos. Espere linhas [11, 7] e [12, 0]. Os erros de cada regra seguem a ordem de previsão indevida de entrega e previsão indevida de falha.

A sonda requer uma consulta adicional por par. O programa distingue tempo de retorno ou censura, tempo até o registro da previsão e intervalo entre envios. A diferença de erro da sonda menos a regra de alternativa é 0,4, com 12 discordâncias contra a sonda, nenhuma a favor e p bilateral de 0,00048828125. O campo ic95 contém os limites em proporção.

## Reivindicação #3 — Destinos e estado do resolvedor

`python3 -IB reproduzir.py mecanismo` cruza o primeiro destino da sonda com o da validação. Em AM, os 12 pares que começaram pelo destino 2 passaram ao 3 na validação. Em AR, 8 seguiram no 2 e 7 passaram ao 3. Confira também as entradas de memória antes de b e o uso de um canal comum em qualquer tentativa.

## Reivindicação #4 — Conteúdo e prazo

`python3 -IB reproduzir.py conteudo` classifica as validações. Espere 7 silêncios em AM e 17 em AR. Em D houve 15 respostas de outra visão. Em E houve 16 negativas falsas e em F as 30 negativas eram legítimas.

## Reivindicação #5 — Atualização e validade

`python3 -IB reproduzir.py validade` usa o tempo desde o aquecimento e conta os contatos da validação. Em G, os 30 pares devolveram o endereço anterior dentro da validade, sem novo contato. Em H, os 30 devolveram o endereço atualizado depois do vencimento, com um contato por validação.

# LICENSE

[Licenças](LICENSE) dos programas sob MIT e dos dados e da documentação sob CC BY 4.0. Para citar a versão usada, consulte [CITATION.cff](CITATION.cff).
