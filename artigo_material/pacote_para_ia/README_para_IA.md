# Pacote para elaboração do artigo

Use estes arquivos para revisar e completar o artigo sobre reclamações de telecomunicações no Nordeste.

## Arquivos

- `rascunho_artigo.md`: versão atual do artigo.
- `municipios_com_grupos.csv`: municípios e rótulos dos grupos K-Means e DBSCAN.
- `metricas_modelos.csv`: métricas dos modelos avaliados.
- `municipios_anomalos_dbscan.csv`: municípios classificados como ruído pelo DBSCAN.

## Informação confirmada da PCA

A PCA usada antes do DBSCAN explicou:

- Componente 1: 25,48%
- Componente 2: 13,23%
- Componente 3: 11,99%
- Componente 4: 11,22%
- Componente 5: 9,64%
- Variância acumulada: 71,56%

## Grupo menor do DBSCAN

O grupo menor possui 17 municípios. Eles podem ser obtidos em `municipios_com_grupos.csv` filtrando `grupo_dbscan == 1`.

## Informações ainda necessárias

- Nomes dos autores;
- Departamentos e instituições;
- E-mails dos autores;
- URL ou identificação formal da fonte dos dados;
- Descrição da consolidação das datas de extração: 2025-01-10, 2025-01-31, 2026-01-31 e 2026-09-09.

A classe LaTeX `modelosas3.cls` e o arquivo `exemplo.tex` não fazem parte deste pacote porque não estão disponíveis no workspace.
