# Explorador de Energia

Um painel interativo em Streamlit para explorar a geração de energia no Brasil
entre 2015 e 2025, usando dados mensais abertos do Operador Nacional do
Sistema Elétrico (ONS).

## O que é

O **Explorador de Energia** apresenta geração mensal por fonte e por região,
em GWh. O painel permite filtrar por região e intervalo de anos, comparar
hidráulica, térmica, eólica e solar, e acompanhar a participação das fontes
renováveis na geração.

Os principais recursos são:

- Geração total no período filtrado
- Participação da geração renovável
- Aumento absoluto da geração solar no intervalo selecionado
- Evolução mensal de cada fonte
- Percentual de cada fonte no último ano do intervalo
- Filtros por região e período

## Pergunta que o app responde

**Como mudou a geração de energia no Brasil entre 2015 e 2025?**

O painel também permite observar diferenças regionais e verificar quais fontes
tiveram maior participação em cada período.

## Principal conclusão

Entre 2015 e 2025, a geração eólica apresentou crescimento praticamente
contínuo. A geração solar saiu de uma base muito pequena e teve forte aumento
em termos absolutos. Em 2025, quase cinco sextos da geração registrada eram
hidráulica, eólica ou solar.

Essas conclusões descrevem os dados do período analisado e não indicam,
isoladamente, uma tendência futura.

## Fonte dos dados

Os dados foram obtidos no portal de Dados Abertos do ONS:

- [ONS - Dados Abertos](https://dados.ons.org.br/)
- Arquivo utilizado: `energia_ons_mensal.csv`
- Universo: Brasil, por região e mês, de 2015 a 2025

Os dados são utilizados sob licença **CC-BY**.

## Como rodar localmente

Requisitos: Python 3.10 ou superior.

1. Clone o projeto:

```bash
git clone https://github.com/TulaniSouza/Explorador_de_energia.git
cd Explorador_de_energia
```

2. Instale as dependências:

```bash
python -m pip install -r requirements.txt
```

3. Execute o aplicativo:

```bash
streamlit run app.py
```

4. Abra o endereço mostrado pelo Streamlit no terminal, normalmente
   `http://localhost:8501`.

## Captura de tela

![Visão geral do painel](painel-geracao.png)

## Evolução das fontes

![Geração por fonte ao longo do tempo](evolucao-fontes.png)

## Participação das fontes

![Percentual de cada fonte em 2025](percentual-fontes-2025.png)

## Filtros e dados

![Filtros e primeiras linhas da base](filtros-dados.png)