# CRM de Carreira

**Projeto autoral · Automação e gestão de dados**

[Cleiton Saturnino dos Santos](https://github.com/CleitonSaturninoDosSantos) · [Simulação interativa](https://cleitonsaturninodossantos.github.io/#crm) · [English](#english)

## Como sei se já me candidatei a uma vaga?

Criei este projeto em 2026 para a minha própria busca de emprego. Uma mesma vaga aparecia em mais de um canal. Além de evitar duplicidades, eu precisava saber qual currículo usar e em que ponto retomar cada processo.

Aproveitei uma ideia que já conhecia de vendas. No CRM comercial, acompanho o próximo contato com cada cliente. No meu CRM de Carreira, acompanho a próxima ação de cada candidatura.

### Como organizei o trabalho

1. **Pesquisa e triagem.** Configurei buscas automatizadas e estruturei uma análise em 12 etapas com apoio de inteligência artificial. Separei as vagas em Tecnologia, Administrativo e MarTech para comparar os requisitos com o currículo correspondente.
2. **Decisão.** Defini critérios de prioridade considerando experiência, formação, requisitos obrigatórios, localização e modalidade. Uso essa avaliação para ordenar minha busca. Ela não representa uma nota do recrutador.
3. **Registro.** Organizei os dados no Airtable e no Google Sheets. No Airtable, separei o banco de vagas das candidaturas. Assim consigo guardar uma oportunidade antes de decidir se vou me candidatar.
4. **Acompanhamento.** Reservei espaços para empresas, recrutadores, entrevistas, testes, propostas e retornos negativos. Incluí o Outlook no fluxo de comunicação e organizei um painel de acompanhamento.

### Como evito contar duas vezes o mesmo envio

```mermaid
flowchart TD
 A[Oportunidade] --> B{Portal e ID conhecidos?}
 B -->|Sim| C[Atualizar histórico]
 B -->|Não| D[Revisar e classificar]
 D --> E[Registrar candidatura]
 E --> F{Há confirmação?}
 F -->|Não| G[Manter pendente]
 F -->|Sim| H[Registrar comprovante]
```

Uso o portal e o identificador da vaga como referência. Se uma vaga aparece com outro identificador, comparo empresa, cargo e link antes de juntar os registros. Duas vagas com o mesmo título podem ser de equipes diferentes.

### Um exemplo do meu critério de conferência

Na demonstração, a vaga fictícia 1042 chega por dois canais. Quero preservar as duas origens em uma única oportunidade. Se o portal pedir login, mantenho o envio pendente. Se o mesmo comprovante chegar duas vezes, contabilizo uma candidatura.

Usei dados fictícios no portfólio para demonstrar essas regras sem expor minha base pessoal, contatos de recrutadores ou comprovantes.

[Explorar três cenários com dados simulados](https://cleitonsaturninodossantos.github.io/#crm) · [Código da demonstração](https://github.com/CleitonSaturninoDosSantos/cleitonsaturninodossantos.github.io/blob/main/index.html)

## English

**Career CRM · Personal project**

I adapted the sales pipeline I knew from my commercial work to manage my own job search. I organized openings and applications separately in Airtable, used Google Sheets and Outlook, and designed an AI-assisted review process for three career tracks. My demo shows how I distinguish duplicate listings, pending actions and confirmed submissions.

[Try the interactive example](https://cleitonsaturninodossantos.github.io/?lang=en#crm) · [All five projects](https://github.com/CleitonSaturninoDosSantos) · [LinkedIn](https://www.linkedin.com/in/cleitonsaturnino/)

## Documentação técnica

- [Arquitetura lógica](docs/architecture.md) — entidades, deduplicação, ciclo de candidatura e privacidade.
- [Plano de validação](docs/validation-plan.md) — idempotência, falsos positivos, pendências e evidências necessárias.

**Maturidade:** projeto autoral com fluxo e regras documentados. Dados pessoais e integrações privadas permanecem fora do repositório.
