# Arquitetura lógica — CRM de Carreira

**Status:** projeto autoral de organização da busca de emprego. O repositório documenta o fluxo e as regras; não publica a base pessoal, comprovantes, conectores ou automações privadas.

## Objetivo

Acompanhar oportunidades e candidaturas como entidades diferentes, preservar a origem de cada vaga, evitar contagens duplicadas e registrar a próxima ação necessária em cada processo.

## Fluxo lógico

~~~mermaid
flowchart TD
    SRC[Fontes de vagas] --> ING[Captura e normalização]
    ING --> TRI[Triagem assistida por IA]
    TRI --> OPP[Cadastro de oportunidades]
    OPP --> DEDUP{Portal e ID já conhecidos?}
    DEDUP -->|Sim| HIST[Atualizar histórico e origens]
    DEDUP -->|Não| REVIEW[Comparar empresa, cargo e URL]
    REVIEW --> DECIDE{Duplicidade confirmada?}
    DECIDE -->|Sim| HIST
    DECIDE -->|Não| NEW[Manter nova oportunidade]
    HIST --> APP[Registro de candidatura]
    NEW --> APP
    APP --> TRACK[Acompanhamento e próxima ação]
    TRACK --> AIR[Airtable]
    TRACK --> SHEETS[Google Sheets]
    TRACK --> MAIL[Outlook]
~~~

O diagrama descreve a organização lógica relatada no projeto. Não representa uma integração pública exportada ou um pipeline executável neste repositório.

## Entidades e responsabilidades

| Entidade lógica | Campos úteis | Regra |
| --- | --- | --- |
| Opportunity | portal, external_id, company, title, URL, location, work_mode, source | Uma oportunidade pode chegar por mais de um canal. |
| Application | opportunity_id, resume_version, status, submitted_at, confirmation_id | Uma oportunidade pode existir sem candidatura. |
| Company | name, website, notes | Agrupa oportunidades da mesma empresa sem fundir vagas distintas. |
| Contact | company_id, name, role, channel | Contatos devem permanecer fora de exemplos públicos quando forem reais. |
| Activity | application_id, type, occurred_at, next_action, evidence_ref | Registra entrevistas, testes, retornos, propostas e pendências. |

A tabela é um modelo lógico para explicar o domínio; não afirma que estes sejam os nomes ou tipos exatos dos campos da base Airtable.

## Deduplicação e idempotência

1. Quando portal e identificador externo existem, a chave primária de comparação é o par **portal + external_id**.
2. Se o identificador estiver ausente ou mudar, comparar empresa, cargo, URL e contexto antes de consolidar.
3. Não fundir automaticamente vagas apenas porque têm o mesmo título.
4. Preservar todas as origens e ocorrências recebidas no histórico.
5. Um comprovante repetido não deve aumentar o total de candidaturas confirmadas.

## Ciclo de candidatura

Um ciclo lógico pode passar por descoberta, triagem, oportunidade salva, candidatura pendente, envio confirmado, entrevista, teste, proposta, rejeição ou encerramento. O status submitted só deve ser atribuído quando existir confirmação do portal ou evidência equivalente; uma tela de login ou formulário incompleto permanece pendente.

A classificação assistida por IA organiza prioridades com critérios definidos pelo usuário. Não é uma nota de empregabilidade nem uma previsão do resultado de recrutamento.

## Privacidade e segurança

- Dados de currículos, recrutadores, contatos, entrevistas e comprovantes são pessoais e não devem ser commitados.
- Publicar somente registros fictícios e remover nomes, e-mails, telefones, URLs privadas e tokens de exemplos.
- Guardar credenciais em cofres de segredo das plataformas utilizadas, nunca em arquivos versionados.
- Definir retenção e exclusão de dados operacionais conforme a finalidade.
- Revisar resultados da IA antes de tomar decisões sobre uma candidatura.

## Limitações

O repositório não inclui exportação de Airtable, planilhas, scripts de integração, prompts privados ou credenciais. A configuração operacional descrita no README não pode ser auditada integralmente apenas pelo código público.
