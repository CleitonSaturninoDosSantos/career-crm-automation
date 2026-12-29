# Job Intelligence MCP · Meu protótipo de triagem de vagas

[Meu CRM de Carreira](../README.md) · [Demonstração local](demo.py) · [Código do servidor](src/job_intelligence_mcp/server.py) · [Testes](tests)

Quando vejo “candidate-se agora” no resumo de uma busca, ainda preciso abrir a página oficial para saber se a oportunidade continua disponível. Essa diferença orientou meu projeto. Quis organizar a pesquisa para meu próprio uso sem tratar um trecho do anúncio como confirmação.

Defini como comparar uma vaga com dois perfis, Tecnologia e Administrativo/Comercial. Para publicar esta versão do protótipo 0.1.2, troquei os dados dos currículos por exemplos fictícios e mantive o histórico pessoal fora do código.

## Como experimentar em menos de um minuto

Com Python 3.11 ou superior, abro o terminal nesta pasta e executo o exemplo. No Windows, posso usar `py` no lugar de `python`.

~~~sh
python demo.py
~~~

Uso apenas a biblioteca padrão, uma vaga fictícia e um banco temporário. Ao final, o banco é descartado.

~~~text
Vagas após duas leituras: 1
Disponibilidade: unverified
Correspondências: ['AWS']
Lacunas: ['Kubernetes avançado']
Registro de envio sem confirmação bloqueado.
Candidaturas registradas: 0
~~~

Incluí Kubernetes avançado de propósito. Nesse perfil de teste, eu tenho evidência de AWS. Se o anúncio também pedir uma competência que falta, quero enxergar essa lacuna antes de escolher o currículo.

## Como organizei o código

- Em [search.py](src/job_intelligence_mcp/search.py), separei as consultas a anúncios de emprego das consultas a publicações de recrutamento. Uso a URL para identificar repetições. Uma chamada para candidatura no resumo mantém a vaga como `unverified`.
- Em [profiles.py](src/job_intelligence_mcp/profiles.py) e [scoring.py](src/job_intelligence_mcp/scoring.py), defini pesos por perfil e comparei termos do anúncio com as experiências e habilidades de exemplo. Trato a nota como um critério de triagem sujeito a revisão.
- Em [storage.py](src/job_intelligence_mcp/storage.py), separei vagas, registros de candidatura e eventos em SQLite. Exijo confirmação para marcar uma candidatura como enviada. O protótipo registra o estado localmente, sem enviar currículos.
- Em [server.py](src/job_intelligence_mcp/server.py), organizei 13 ferramentas do Model Context Protocol. Uso chamadas distintas para consultar resultados, registrar a verificação de uma vaga e acompanhar o processo.

## Como testo e inicio o servidor

Em um ambiente virtual Python ativo, na pasta deste projeto, instalo o pacote para testar o servidor via entrada e saída padrão (`stdio`).

~~~sh
python -m pip install -e .
python -m unittest discover -s tests -v
job-intelligence-mcp
~~~

O último comando aguarda um cliente MCP local. Para conferir a instalação, consulto `list_candidate_profiles` e `get_career_dashboard`. Também testei `get_search_policy` e `list_saved_jobs`. No exemplo local e nos 19 testes automatizados, uso dados simulados.

## Limites que encontrei

Um anúncio com duas URLs diferentes ainda pode exigir revisão manual. Os pesos dependem das palavras do anúncio. A contagem do painel local inclui registros em preparação. Para demonstrar o controle por comprovante do meu CRM, uso [outro exemplo](https://cleitonsaturninodossantos.github.io/#crm).

Mantive a busca externa opcional. Ela depende da variável de ambiente `BRAVE_SEARCH_API_KEY` e pode consumir a cota da conta. Não usei a API real nos testes desta publicação. Não hospedei um servidor remoto nem conectei o protótipo ao meu Airtable. Para proteger a base local, deixei arquivos de ambiente e bancos SQLite fora do Git.
