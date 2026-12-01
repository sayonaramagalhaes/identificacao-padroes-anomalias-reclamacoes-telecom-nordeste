from pathlib import Path

import pandas as pd


ANALYSIS_DIR = Path("data/processed/analises")
REPORT_FILE = ANALYSIS_DIR / "relatorio_final.md"


def format_number(value: float) -> str:
    return f"{value:,.0f}".replace(",", ".")


def main() -> None:
    state = pd.read_csv(ANALYSIS_DIR / "indicadores_por_estado.csv")
    service = pd.read_csv(ANALYSIS_DIR / "indicadores_por_servico.csv")
    problem = pd.read_csv(ANALYSIS_DIR / "indicadores_por_problema.csv")
    monthly = pd.read_csv(ANALYSIS_DIR / "indicadores_mensais.csv")
    cities = pd.read_csv(ANALYSIS_DIR / "indicadores_top_100_municipios.csv")

    total = int(state["SOLICITAÇÕES"].sum())
    top_state = state.iloc[0]
    top_service = service.iloc[0]
    top_problem = problem.iloc[0]
    top_city = cities.iloc[0]
    peak_month = monthly.loc[monthly["SOLICITAÇÕES"].idxmax()]
    lowest_month = monthly.loc[monthly["SOLICITAÇÕES"].idxmin()]
    latest = monthly.iloc[-1]
    previous = monthly.iloc[-2]
    latest_change = (latest["SOLICITAÇÕES"] / previous["SOLICITAÇÕES"] - 1) * 100

    report = f"""# Análise de reclamações de telecomunicações no Nordeste

## 1. Objetivo

Analisar a distribuição e a evolução mensal das solicitações de consumidores nos estados do Nordeste, considerando município, serviço e problemas relacionados à qualidade do atendimento ou da conexão.

## 2. Base e metodologia

- Período analisado: `2020-01` a `2026-08`.
- Estados: nove estados do Nordeste.
- Total analisado: **{format_number(total)} solicitações**.
- Unidade de agregação: estado, município, mês e serviço.
- Problemas identificados por palavras-chave no campo `Problema`.

A base processada foi validada antes da análise. Não foram encontradas duplicidades na chave de agregação, períodos inválidos, estados fora do Nordeste, valores nulos críticos ou valores negativos.

## 3. Principais resultados

- O estado com maior volume foi **{top_state['UF']}**, com **{format_number(top_state['SOLICITAÇÕES'])} solicitações** ({top_state['participacao_percentual']:.2f}% do total).
- O serviço mais frequente foi **{top_service['Serviço']}**, com **{format_number(top_service['SOLICITAÇÕES'])} solicitações** ({top_service['participacao_percentual']:.2f}%).
- O problema mais identificado foi **{top_problem['tipo_problema'].replace('reclamacoes_', '').replace('_', ' ')}**, com **{format_number(top_problem['quantidade'])} ocorrências** ({top_problem['participacao_percentual']:.2f}% dos problemas classificados).
- O município com maior volume foi **{top_city['Cidade']} ({top_city['UF']})**, com **{format_number(top_city['SOLICITAÇÕES'])} solicitações**.
- O pico mensal ocorreu em **{peak_month['AnoMês']}**, com **{format_number(peak_month['SOLICITAÇÕES'])} solicitações**.
- O menor volume ocorreu em **{lowest_month['AnoMês']}**, com **{format_number(lowest_month['SOLICITAÇÕES'])} solicitações**.
- No último mês disponível, **{latest['AnoMês']}**, houve variação de **{latest_change:.2f}%** em relação ao mês anterior.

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
"""

    REPORT_FILE.write_text(report, encoding="utf-8")
    print(f"Relatório salvo em: {REPORT_FILE}")


if __name__ == "__main__":
    main()