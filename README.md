# CRM de Carreira

**Projeto autoral · Automação e gestão de dados**

[Cleiton Saturnino dos Santos](https://github.com/CleitonSaturninoDosSantos) · [Simulação interativa](https://cleitonsaturninodossantos.github.io/#crm) · [English](#english)

## Como acompanhar uma candidatura que aparece em mais de um canal?

Criei o CRM de Carreira para organizar minha busca de emprego. Quando encontro uma vaga por e-mail e depois a vejo em outro canal, preciso saber se já me candidatei, qual currículo usei e o que ainda falta fazer.

### Minha contribuição

Separei as oportunidades em três trilhas — Tecnologia, Administrativo e MarTech. Organizei os registros no Airtable e no Google Sheets, defini critérios de prioridade e incluí o Outlook no fluxo de comunicação.

### Como identifico vagas repetidas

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

Uso o portal e o identificador da vaga como chave. Quando recebo a mesma vaga por outro canal, preservo a nova origem no histórico. Se os identificadores forem diferentes, comparo empresa e título antes de decidir se os registros correspondem à mesma oportunidade.

### Como eu validaria

Na simulação, uso a vaga fictícia 1042. Se ela chegar por dois canais, espero encontrar um registro com duas origens. Se o portal pedir login, mantenho o envio pendente. Se receber o mesmo comprovante duas vezes, conto uma única candidatura.

[Explorar três cenários com dados simulados](https://cleitonsaturninodossantos.github.io/#crm) · [Código da demonstração](https://github.com/CleitonSaturninoDosSantos/cleitonsaturninodossantos.github.io/blob/main/index.html)

## English

**Career CRM · Personal project**

I designed this workflow to track my job search across several channels. I record where each opening came from, separate pending applications from confirmed ones and count each receipt once. I use fictional records in the demo to keep my application history private.

[Try the interactive example](https://cleitonsaturninodossantos.github.io/?lang=en#crm) · [All five projects](https://github.com/CleitonSaturninoDosSantos) · [LinkedIn](https://www.linkedin.com/in/cleitonsaturnino/)
