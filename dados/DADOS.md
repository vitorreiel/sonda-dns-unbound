# Como ler um par

Cada linha de `pares.jsonl` corresponde a uma instalação válida. A ordem vem de `grade()` em [`dns.py`](../programas/dns.py). Houve 232 inícios administrativos, cinco de preparo e 227 tentativas da campanha. Dez tentativas terminaram antes da alocação e sete depois. As 14 células afetadas foram refeitas integralmente em instâncias novas. O conjunto preserva os 210 pares admitidos na conferência de integridade, sem juntar trechos de tentativas. Os totais administrativos provêm do histórico de operação e não podem ser recontados com os pares admitidos. Uma falha de resposta do resolvedor permanece na amostra.

A extração confrontou os quatro pontos de cada instalação com os manifestos e recibos de armazenamento. Do último ponto, verificou o resumo SHA-256 do pacote, do manifesto, dos eventos e a identidade da versão do instrumento. A projeção abaixo conserva tempos relativos e classes dos registros DNS. Exclui endereços, identificadores de infraestrutura, capturas, certificados e registros de administração. O arquivo permite conferir o cálculo a partir dos eventos reduzidos. A transformação dos pacotes originais e a independência física das máquinas dependem da custódia da coleta.

## Cenários

| Código | Destinos 2 e 3 | Estado antes do segundo papel |
|---|---|---|
| AM | Descarte e resposta atual | Mantido |
| AR | Descarte e resposta atual | Restaurado |
| D | Outra visão e resposta atual | Restaurado |
| E | Negativa falsa e resposta atual | Restaurado |
| F | Ambos negam um nome inexistente | Restaurado |
| G | Ambos trocam a resposta após aquecimento | Restaurado e aquecido, espera de 2 s |
| H | Mesma troca de G | Restaurado e aquecido, espera de 11,2 s |

Cada instalação usou uma instância Spot m6i.large, Debian 13 e Unbound 1.26.3 em modo de encaminhamento exclusivo, dois destinos autenticados por TLS na mesma máquina e um cliente com uma consulta por papel. As consultas de tipo A usam nomes distintos, a e b, sob a zona de teste. AM e AR separam os envios em 8 s com tolerância de 100 ms. Em G e H cada nome é aquecido separadamente. Os dois destinos passam da resposta anterior à atual e o tempo de espera começa no retorno do aquecimento. O TTL é de 10 s.

## Dicionário

Os tempos dos eventos são nanossegundos do relógio monotônico relativos ao envio de a. Valores negativos antecedem esse envio. Os números 2 e 3 identificam destinos dentro do ensaio.

| Campo | Interpretação |
|---|---|
| id, zona | Condição e repetição de 01 a 30, sufixo da zona em us-east-1 |
| a, b | Sonda e validação. Vetor com envio, recepção ou fim da espera e resposta. Em G e H seguem o instante de retorno do aquecimento, a resposta dele e o instante da troca |
| fixas | Previsões binárias de caminho existente, todos disponíveis e alternativa elegível, nessa ordem |
| sonda | Previsão gravada antes de b. Vale 1 se a entregou um registro A em até 1 s |
| selos | Dois instantes por par, em nanossegundos relativos ao envio de `a`. O primeiro é comum às três previsões de `fixas`, registradas antes de enviar `a`. O segundo registra a previsão `sonda` após a resposta ou o fim da espera de `a` e antes de enviar `b`. |
| reinicio | Instante da restauração do processo ou nulo quando mantido |
| consultas | Uma linha por consulta recebida pelo destino, com instante, nome, destino e número local da conexão TLS. Inclui aquecimento e novas tentativas. O número de conexão só é comparável no mesmo par |
| memoria | Linhas da tabela de infraestrutura do Unbound com instante, fase, destino, ttl, ping, var, rtt e rto. Os cinco últimos valores são os contadores originais. Uma fase sem entradas não gera linha |
| diretos | Pares de destino e resposta em consultas de controle posteriores à observação |

A2 representa o endereço da outra visão em D e o anterior à troca em G e H. A3 é o endereço de referência atual. NX identifica NXDOMAIN com SOA, correto somente em F. O valor nulo indica ausência de resposta observada. Silêncio é censura após 6 s. A diferença para a visão atual antes do vencimento é compatível com o TTL. A observação de uma conexão em ambas as consultas inclui novas tentativas e não implica que a primeira tentativa da validação usou aquela conexão.

## Cálculo

`conferir` valida o painel e o registro temporal. `classe` distingue conteúdo, atraso e silêncio. `principal` usa o mesmo resultado de b para todas as previsões. `avaliar` em [`dns.py`](../programas/dns.py) aplica McNemar bilateral exato às discordâncias de erro de AM, com nível de 5%. O intervalo conservador de 95% subtrai extremos opostos de dois intervalos binomiais exatos de 97,5%. Os empates entram no denominador da diferença. A inferência pressupõe instalações independentes e cobertura completa. As outras condições são descritivas. A restauração afeta em conjunto processo, conexões e memória.

## Observações complementares

Em `complemento.jsonl`, `id` liga cada linha ao par. `custo_ns` mede a avaliação da regra de alternativa sobre os parâmetros em memória, sem o carregamento da configuração. `descartes` é o número de avisos de descarte por atraso no registro interno de cada instalação. `respostas` contém, para cada consulta sem resposta ao cliente, o papel e o tempo em nanossegundos do envio pelo destino correto, relativo ao envio inicial do cliente. Esses tempos vêm de eventos de saída do destino. O horário de chegada da consulta ao destino está em `consultas` no arquivo de pares. Os avisos são contagens extraídas, sem os registros internos originais.

## Rejulgamento e encaminhamento

[`julgamentos.csv`](../referencia/julgamentos.csv) projeta o resultado retrospectivo original (SHA-256 `699e3af57dd9c21508c0262e740263bef3b35e32981a01548d95e84d0a65b679`) em uma linha por par, ordenada por identificador. O código original preservado tem SHA-256 `c63bc369c8cbb033543e6e2186a971fa21d5c8e162c2f1f448eb0402d3507b23`. A projeção omite sessões, endereços, canais e outras informações de infraestrutura. Os prefixos a e b identificam a sonda e a validação.

| Campo | Significado |
|---|---|
| classe | correta ou errada, seguida de no_prazo ou tardia, ou silencio se não houve resposta |
| prazo_ok | 1 para resposta recebida em até 1 s, independentemente do conteúdo |
| conteudo_ok | 1 para NX com SOA em F ou A3 nas demais condições. Silêncio vale 0 |
| latencia_ns | Recepção menos envio em nanossegundos, em branco no silêncio |
| primeiro | Primeiro destino que recebeu a consulta, em branco se não houve contato |

Em `encaminhador.csv` há uma linha por par de AM e AR. O campo envios é a sequência de destinos lida das linhas de envio do Unbound, com uma casa por tentativa. O valor 223 indica duas tentativas no silencioso antes da alternativa. O campo resposta contém a classe do endereço recebido pelo Unbound. O campo descarte conta os avisos por atraso vinculados à finalização da consulta. Cada campo recebe o prefixo a ou b. Consultas diretas de controle ficam de fora. Os três campos são observações reduzidas do registro interno, distintas das recepções nos destinos e no cliente.
