# Identificação de padrões e anomalias em reclamações de telecomunicações no Nordeste brasileiro usando aprendizado não supervisionado

## Resumo

Este trabalho apresenta uma abordagem de análise de dados e aprendizado não supervisionado aplicada a reclamações de consumidores de serviços de telecomunicações nos nove estados do Nordeste brasileiro. A base foi organizada mensalmente por estado, município e serviço, resultando em 212.626 registros agregados no período de janeiro de 2020 a agosto de 2026. Foram criados indicadores relacionados a lentidão, quedas e interrupções, além de atributos de volume, variabilidade e participação dos serviços. Em seguida, foram comparados os algoritmos K-Means e DBSCAN para identificar perfis municipais e comportamentos atípicos. Os resultados preliminares mostram a existência de grupos associados a diferentes níveis de volume e perfil de reclamações, enquanto o DBSCAN identifica municípios com comportamento distinto do padrão dominante. A abordagem pode apoiar a priorização de investigações e ações corretivas em sistemas de monitoramento de serviços.

**Palavras-chave:** aprendizado não supervisionado; K-Means; DBSCAN; telecomunicações; detecção de anomalias.

## 1. Introdução

Os serviços de telecomunicações constituem uma infraestrutura essencial para a comunicação, o acesso à informação e a atividade econômica. Nesse contexto, os registros de reclamações representam uma fonte relevante para monitorar a qualidade percebida pelos consumidores e identificar localidades que demandam investigação.

Entretanto, o volume e a variedade dos registros dificultam a análise manual. Técnicas de aprendizado não supervisionado podem auxiliar nesse processo ao identificar grupos de municípios com características semelhantes e observações que se afastam do comportamento predominante, sem exigir rótulos previamente definidos.

Este trabalho tem como objetivo identificar padrões municipais e comportamentos atípicos nas reclamações de telecomunicações do Nordeste brasileiro. A contribuição consiste em uma abordagem reproduzível que combina preparação de dados, análise exploratória, K-Means, DBSCAN e redução de dimensionalidade por PCA.

## 2. Dados e metodologia

### 2.1 Preparação dos dados

Foi utilizada uma base contendo período, estado, município, código municipal, serviço, problema e quantidade de solicitações. Foram mantidos os estados AL, BA, CE, MA, PB, PE, PI, RN e SE. Os dados foram agregados por estado, município, mês e serviço.

A fonte foi obtida em quatro extrações sucessivas, realizadas em 10 de janeiro de 2025, 31 de janeiro de 2025, 31 de janeiro de 2026 e 9 de setembro de 2026. Essas datas correspondem aos momentos de coleta ou atualização dos arquivos disponibilizados pela fonte, e não a quatro períodos distintos de análise. Os arquivos foram consolidados em uma única base de análise e agregados por estado, município, mês e serviço, preservando o período de referência informado em cada registro. Após essa consolidação, foram considerados os registros mensais de janeiro de 2020 a agosto de 2026. Portanto, a data da extração indica quando o dado foi obtido, enquanto o campo de período indica o mês ao qual a solicitação se refere.

O campo de problema foi utilizado para criar indicadores de reclamações relacionadas a lentidão, queda de conexão e interrupção do serviço. Como uma mesma descrição pode atender a mais de um padrão textual, esses indicadores são analisados separadamente e não devem ser interpretados como categorias mutuamente exclusivas.

### 2.2 Atributos municipais

Para cada município foram calculados o total de solicitações, a média mensal, o coeficiente de variação, as taxas dos três tipos de problema e a participação dos serviços. O volume total foi transformado por logaritmo para reduzir a influência de municípios muito grandes. As variáveis foram padronizadas antes da aplicação dos algoritmos.

### 2.3 Agrupamento e detecção de anomalias

O K-Means foi executado para valores de 2 a 8 grupos, sendo selecionada a configuração com maior Silhouette Score. O DBSCAN foi avaliado com diferentes combinações de `eps` e `min_samples`. Antes do DBSCAN, foi aplicada PCA com cinco componentes para reduzir a dimensionalidade do espaço de atributos.

As métricas utilizadas foram Silhouette Score e índice de Davies-Bouldin. No DBSCAN, os registros com rótulo -1 foram tratados como observações com comportamento atípico em relação aos agrupamentos encontrados, e não necessariamente como reclamações mais graves.

## 3. Resultados

### 3.1 Análise exploratória

Foram analisadas 2.003.561 solicitações no período de janeiro de 2020 a agosto de 2026. A Bahia apresentou o maior volume, com 733.882 solicitações, equivalente a 36,63% do total. O serviço SMP_Pós foi o mais frequente, com 682.663 solicitações, ou 34,07%.

Entre os problemas classificados, as interrupções representaram 47,71%, as quedas de conexão 37,28% e a lentidão 15,01%. O maior volume mensal ocorreu em maio de 2020, com 44.281 solicitações, enquanto novembro de 2024 apresentou o menor volume, com 16.583.

### 3.2 Resultados do agrupamento

O K-Means selecionou dois grupos como configuração de maior Silhouette Score. O primeiro grupo possui 718 municípios e média de 2.623,36 solicitações por município, enquanto o segundo possui 1.085 municípios e média de 110,59 solicitações. O grupo de maior volume também apresentou taxas médias superiores para lentidão, quedas e interrupções.

O melhor resultado do DBSCAN foi obtido com `eps=1,0` e `min_samples=10`, alcançando Silhouette Score de 0,4575 e índice de Davies-Bouldin de 0,5672. Foram identificados 1.310 municípios no grupo principal, 17 municípios em um grupo menor e 476 municípios como ruído, correspondendo a 26,40% dos municípios analisados.

Os municípios classificados como ruído devem ser interpretados como casos que possuem perfil diferente do padrão dominante. Entre os maiores volumes estão Salvador, Fortaleza e Recife. Essa classificação pode refletir o porte populacional, a concentração de usuários, a composição dos serviços ou taxas de problemas distintas.

## 4. Discussão

Os resultados indicam que o volume absoluto é uma dimensão importante para diferenciar municípios, mas não é suficiente para caracterizar a qualidade dos serviços. Por esse motivo, a inclusão de taxas de problemas, variabilidade mensal e participação dos serviços é necessária para produzir perfis mais informativos.

O K-Means oferece uma segmentação simples e fácil de comunicar, enquanto o DBSCAN acrescenta a possibilidade de detectar observações que não se encaixam nos grupos predominantes. Essa combinação pode apoiar sistemas de monitoramento que priorizem análises detalhadas sem assumir que todo município pertence ao mesmo padrão regional.

## 5. Limitações

Os tipos de problema foram identificados por palavras-chave, o que pode deixar de capturar descrições equivalentes. Os dados representam volumes absolutos e não foram normalizados por população, quantidade de usuários ou participação de mercado. Além disso, a escolha dos parâmetros do DBSCAN influencia diretamente o número de observações classificadas como ruído.

## 6. Conclusão

Este trabalho apresentou uma abordagem reproduzível para analisar reclamações de telecomunicações no Nordeste e identificar perfis municipais por meio de aprendizado não supervisionado. A análise exploratória mostrou concentração das solicitações em determinados estados, serviços e municípios. O K-Means identificou grupos associados a diferentes níveis de volume, enquanto o DBSCAN apontou municípios com comportamento distinto do padrão dominante.

Como trabalhos futuros, recomenda-se incorporar dados populacionais e número de usuários, testar outras técnicas de agrupamento, avaliar a estabilidade dos grupos ao longo do tempo e desenvolver um painel de apoio à priorização de investigações.

## Referências

Inserir aqui as referências sobre K-Means, DBSCAN, PCA, detecção de anomalias e qualidade de serviços de telecomunicações conforme o padrão exigido pelo evento.