OBSERVATÓRIO DO ABANDONO ESCOLAR — ITAPIPOCA

COMO EXECUTAR NO VS CODE (WINDOWS)

1. Extraia o arquivo ZIP.
2. Abra a pasta observatorio_abandono_itapipoca no VS Code.
3. Abra o terminal do VS Code.
4. (Opcional, recomendado) Crie um ambiente virtual:
   python -m venv .venv
5. Ative o ambiente virtual:
   .venv\Scripts\Activate.ps1
6. Instale as bibliotecas:
   pip install -r requirements.txt
7. Execute:
   python app.py
8. Abra no navegador:
   http://127.0.0.1:5000

DADOS

O arquivo dados_dashboard.csv já está incluído nesta pasta.

A base reúne os anos de 2019, 2021 e 2023. Para 2021, a taxa total de abandono
no Ensino Fundamental foi corrigida usando a coluna de total dessa etapa no
arquivo original do Inep. O arquivo de 2021 não apresenta a taxa total de
abandono do Ensino Médio; por isso, esse campo permanece vazio e o dashboard
mostra um aviso quando essa opção é selecionada.

COLUNAS DA BASE

Ano, ID_ESCOLA, NO_ESCOLA, NO_ENTIDADE, INSE_MEDIA, INSE_CLASSIFICACAO,
LOCALIZACAO, DEPENDENCIA, ABANDONO_FUN, ABANDONO_MED.

ATENÇÃO À INTERPRETAÇÃO

As taxas exibidas são médias simples das escolas com dados disponíveis, ou
seja, cada escola tem o mesmo peso. Elas não devem ser apresentadas como uma
taxa municipal oficial ponderada pelo número de matrículas. O INSE é um
indicador agregado da escola; os resultados mostram associação, não provam
causalidade nem descrevem individualmente cada estudante.
