# Análise de reclamações de telecomunicações no Nordeste

## 1. Objetivo

Analisar a distribuição e a evolução mensal das solicitações de consumidores nos estados do Nordeste, considerando município, serviço e problemas relacionados à qualidade do atendimento ou da conexão.

## 2. Base e metodologia

- Período analisado: `2020-01` a `2026-08`.
- Estados: nove estados do Nordeste.
- Total analisado: **2.003.561 solicitações**.
- Unidade de agregação: estado, município, mês e serviço.
- Problemas identificados por palavras-chave no campo `Problema`.

A base processada foi validada antes da análise. Não foram encontradas duplicidades na chave de agregação, períodos inválidos, estados fora do Nordeste, valores nulos críticos ou valores negativos.

## 3. Principais resultados

- O estado com maior volume foi **BA**, com **733.882 solicitações** (36.63% do total).
- O serviço mais frequente foi **SMP_Pós**, com **682.663 solicitações** (34.07%).
- O problema mais identificado foi **interrupcao**, com **107.940 ocorrências** (47.71% dos problemas classificados).
- O município com maior volume foi **Salvador (BA)**, com **412.018 solicitações**.
- O pico mensal ocorreu em **2020-05**, com **44.281 solicitações**.
- O menor volume ocorreu em **2024-11**, com **16.583 solicitações**.
- No último mês disponível, **2026-08**, houve variação de **-7.50%** em relação ao mês anterior.

## 4. Conclusões

1. As reclamações estão concentradas em poucos estados, com a Bahia apresentando participação significativamente superior aos demais estados.
2. Os serviços móveis representam a maior parcela do volume total, especialmente o serviço pós-pago.
3. Interrupções e quedas de conexão predominam entre os problemas classificados, indicando maior relevância de falhas de continuidade do serviço do que de lentidão isolada.
4. Os municípios mais populosos concentram grande parte das solicitações, mas o volume absoluto não representa, sozinho, a taxa de reclamações por habitante ou por usuário.
5. A variação mensal mostra que o comportamento não é constante e deve ser acompanhado por período, estado e serviço.

## 5. Recomendações

- Priorizar a investigação de interrupções e quedas nos estados e municípios líderes.
- Acompanhar mensalmente os serviços `SMP_Pós`, `SMP_Pré` e `SCM`.
- Criar indicadores normalizados por população ou número de usuários quando essas bases estiverem disponíveis.
- Revisar a classificação de `Outros` para identificar quais serviços estão agrupados nessa categoria.
- Enriquecer a análise com marca, canal de entrada, tipo de atendimento e condição do consumidor.
- Investigar os picos mensais junto a eventos operacionais, mudanças regulatórias ou alterações na base de usuários.

## 6. Limitações

- Os problemas foram identificados por palavras-chave e podem não capturar todas as formas de descrição usadas na base.
- Uma solicitação pode ser classificada em mais de um tipo de problema, portanto os percentuais dos problemas não devem ser somados ao total geral de solicitações.
- Os dados representam volume absoluto, sem ajuste por população, quantidade de clientes ou participação de mercado.
- A categoria `Outros` não permite detalhar o serviço sem uma documentação adicional da fonte dos dados.

## 7. Arquivos de apoio

- Base mensal: `data/processed/reclamacoes_ne_mensal.csv`
- Indicadores: `data/processed/analises/`
- Gráficos: `data/processed/analises/figuras/`
