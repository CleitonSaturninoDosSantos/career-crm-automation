# CRM de Carreira

**Projeto autoral · Automação e gestão de dados**

[Cleiton Saturnino dos Santos](https://github.com/CleitonSaturninoDosSantos) · [Simulação interativa](https://cleitonsaturninodossantos.github.io/#crm) · [English](#english)

## Como acompanhar uma candidatura que aparece em mais de um canal?

Criei este projeto para organizar minha própria busca de emprego. Uma vaga pode chegar por alerta e reaparecer em outro portal. Sem um histórico comum, eu poderia repetir a candidatura ou perder uma etapa pendente.

### Minha contribuição

Estruturei um fluxo para classificar vagas pelas trilhas de Tecnologia, Administrativo e MarTech. Defini critérios de prioridade, controle de duplicidades e registro de evidências. Organizei os dados em Airtable e Google Sheets e incluí o Outlook no fluxo de comunicação.

### Como a solução funciona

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

Uso o portal e o identificador da vaga para reconhecer um registro. Se fontes diferentes não compartilham um identificador, título e empresa servem como pistas para revisão. Uma vaga parecida pode corresponder a outra equipe. Se o portal pedir login, a candidatura continua pendente.

### Como eu validaria

No exemplo, a vaga 1042 chega por dois canais. O resultado esperado é uma oportunidade com duas origens. Um pedido de login mantém o envio pendente. Repetir o mesmo comprovante deve resultar em apenas uma candidatura confirmada.

[Explorar três cenários com dados simulados](https://cleitonsaturninodossantos.github.io/#crm) · [Código da demonstração](https://github.com/CleitonSaturninoDosSantos/cleitonsaturninodossantos.github.io/blob/main/index.html)

## English

**Career CRM · Personal project**

I designed an application tracker for my own job search. It preserves sources, separates pending work from confirmed submissions and avoids counting the same receipt twice. The demo uses fictional records and does not access my private databases.

[Try the interactive example](https://cleitonsaturninodossantos.github.io/?lang=en#crm) · [All five projects](https://github.com/CleitonSaturninoDosSantos) · [LinkedIn](https://www.linkedin.com/in/cleitonsaturnino/)
