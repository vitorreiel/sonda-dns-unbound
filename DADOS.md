# Como ler um par

Cada linha de `pares.jsonl` corresponde a uma instalação válida. A ordem vem de `grade()` em `dns.py`. Houve 232 inícios registrados. O conjunto preserva os 210 pares admitidos na conferência de integridade, sem juntar trechos de tentativas. Os 22 inícios descartados ficam fora da análise. Uma falha de resposta do resolvedor permanece na amostra.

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
| selos | Instantes de registro das três previsões fixas e da previsão da sonda |
| reinicio | Instante da restauração do processo ou nulo quando mantido |
| consultas | Uma linha por consulta recebida pelo destino, com instante, nome, destino e número local da conexão TLS. Inclui aquecimento e novas tentativas. O número de conexão só é comparável no mesmo par |
| memoria | Linhas da tabela de infraestrutura do Unbound com instante, fase, destino, ttl, ping, var, rtt e rto. Os cinco últimos valores são os contadores originais. Uma fase sem entradas não gera linha |
| diretos | Pares de destino e resposta em consultas de controle posteriores à observação |

A2 representa o endereço da outra visão em D e o anterior à troca em G e H. A3 é o endereço de referência atual. NX identifica NXDOMAIN com SOA, correto somente em F. O valor nulo indica ausência de resposta observada. Silêncio é censura após 6 s. A diferença para a visão atual antes do vencimento é compatível com o TTL. A observação de uma conexão em ambas as consultas inclui novas tentativas e não implica que a primeira tentativa da validação usou aquela conexão.

## Cálculo

`conferir` valida o painel e o registro temporal. `classe` distingue conteúdo, atraso e silêncio. `principal` usa o mesmo resultado de b para todas as previsões. `avaliar` em `dns.py` aplica McNemar bilateral exato às discordâncias de erro de AM, com nível de 5%. O intervalo conservador de 95% subtrai extremos opostos de dois intervalos binomiais exatos de 97,5%. Os empates entram no denominador da diferença. A inferência pressupõe instalações independentes e cobertura completa. As outras condições são descritivas. A restauração afeta em conjunto processo, conexões e memória.
