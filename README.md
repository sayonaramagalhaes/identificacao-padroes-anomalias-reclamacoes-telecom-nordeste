# Identificação de padrões e anomalias em reclamações de telecomunicações no Nordeste brasileiro usando K-Means e DBSCAN

Projeto de análise das solicitações de consumidores relacionadas a serviços de telecomunicações nos nove estados do Nordeste.

## Objetivo

Identificar a distribuição das reclamações por estado, município, mês e serviço, além de medir a ocorrência de problemas relacionados a lentidão, quedas e interrupções.

## Dados

- `reclamacoes_contexto.csv`: base original usada no processamento.
- `reclamacoes.csv`: arquivo de dados adicional disponível no projeto.
- `data/processed/reclamacoes_ne_mensal.csv`: base filtrada e agregada por estado, município, mês e serviço.

As bases brutas não são versionadas neste repositório porque excedem o limite de tamanho do GitHub. Para reproduzir o processamento desde a origem, coloque localmente o arquivo `reclamacoes_contexto.csv` na raiz do projeto. A base processada e os resultados analíticos já versionados permitem consultar os resultados sem baixar as fontes brutas.

Período analisado: janeiro de 2020 a agosto de 2026.

## Como executar

No PowerShell, a partir da pasta do projeto:

```powershell
& .\.venv\Scripts\Activate.ps1
& .\.venv\Scripts\python.exe .\src\preparar_base_mensal.py
& .\.venv\Scripts\python.exe .\src\validar_base_mensal.py
& .\.venv\Scripts\python.exe .\src\analisar_base_mensal.py
& .\.venv\Scripts\python.exe .\src\calcular_indicadores.py
& .\.venv\Scripts\python.exe .\src\gerar_graficos_indicadores.py
& .\.venv\Scripts\python.exe .\src\gerar_relatorio_final.py
& .\.venv\Scripts\python.exe .\src\modelar_clusters.py
& .\.venv\Scripts\python.exe .\src\interpretar_clusters.py
```

## Etapas do pipeline

1. `preparar_base_mensal.py` filtra os estados do Nordeste, classifica problemas e agrega os dados.
2. `validar_base_mensal.py` verifica colunas, duplicidades, períodos, estados, nulos e valores negativos.
3. `analisar_base_mensal.py` cria resumos e gráficos exploratórios.
4. `calcular_indicadores.py` calcula participações, variações mensais e rankings.
5. `gerar_graficos_indicadores.py` cria gráficos interpretativos.
6. `gerar_relatorio_final.py` produz o relatório com conclusões, recomendações e limitações.
7. `modelar_clusters.py` compara K-Means e DBSCAN usando atributos municipais padronizados.
8. `interpretar_clusters.py` cria perfis relativos dos grupos e ranking de municípios atípicos.

## Resultados

Os resultados ficam em `data/processed/analises/`:

- Arquivos CSV com resumos e indicadores;
- Gráficos em `data/processed/analises/figuras/`;
- Relatório final em `data/processed/analises/relatorio_final.md`.
- Resultados dos modelos em `data/processed/analises/modelos/`;
- Rascunho do artigo em `docs/rascunho_artigo.md`.

## Interpretação dos serviços

- `SMP_Pré`: telefonia móvel pré-paga;
- `SMP_Pós`: telefonia móvel pós-paga;
- `SCM`: internet fixa ou banda larga;
- `STFC`: telefonia fixa;
- `SeAC`: TV por assinatura;
- `Outros`: serviços não detalhados na base.

## Limitações

Os tipos de problema são identificados por palavras-chave no campo `Problema`. Os volumes são absolutos e não estão normalizados por população, quantidade de usuários ou participação de mercado. A categoria `Outros` também depende de documentação adicional da fonte dos dados para ser detalhada.