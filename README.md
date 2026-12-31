[![CRM de Carreira · Cleiton Saturnino](capa.svg)](https://cleitonsaturninodossantos.github.io/#crm)

# Meu CRM de Carreira


[Minha simulação](https://cleitonsaturninodossantos.github.io/#crm) · [Meu perfil](https://github.com/CleitonSaturninoDosSantos) · [English](#english)

Eu já usava CRM na área comercial para saber em que ponto retomar uma negociação. Quando comecei a procurar trabalho em mais de uma área, percebi que tinha uma dúvida parecida. **Eu tinha só salvado aquela vaga ou já havia enviado o currículo?**

Em 2026, montei um CRM para minha própria busca. No Airtable, separei **oportunidades** de **candidaturas**. Consigo guardar uma vaga, comparar os requisitos e decidir se vale a pena me candidatar sem aumentar a contagem de envios.

## O que organizei e por quê

1. Configurei buscas automatizadas e estruturei uma triagem em 12 etapas com apoio de IA. Separei as oportunidades em Tecnologia, Administrativo e MarTech.
2. Coloquei o campo de currículo recomendado ao lado do cargo. Para priorizar as vagas, comparo experiência, formação, requisitos obrigatórios, localização e modalidade. A pontuação serve para organizar minha agenda.
3. Usei Airtable e Google Sheets para acompanhar as vagas, os processos e a próxima ação. Incluí empresas, recrutadores, entrevistas, testes, propostas e retornos. Organizei o acompanhamento das comunicações pelo Outlook.
4. Passei a tratar o comprovante de envio separadamente. Se o portal pedir login e eu parar ali, deixo uma pendência.

Na captura que guardei do Airtable em dezembro de 2026, contei **51 registros no banco de vagas**. Essa é uma fotografia da minha lista de oportunidades naquele momento. Para contar os envios, consulto a tabela de candidaturas.

## Como lido com uma vaga que aparece duas vezes

~~~mermaid
flowchart TD
 A[Vaga encontrada] --> B{Mesmo portal e ID?}
 B -->|Sim| C[Acrescento a origem ao histórico]
 B -->|Não| D[Confiro empresa, cargo e endereço]
 D --> E{Já conheço a vaga?}
 E -->|Sim| C
 E -->|Não| F[Crio uma oportunidade]
 C --> G[Decido se vou me candidatar]
 F --> G
~~~

Se uma empresa anuncia duas vagas de suporte com o mesmo título, posso estar olhando para equipes diferentes. Por isso, quando o identificador muda, confiro a página antes de juntar os registros.

Na [simulação do portfólio](https://cleitonsaturninodossantos.github.io/#crm), mostro três decisões com dados fictícios.

Acompanhe a mesma vaga fictícia do portal A, ID 1042. As duas últimas colunas mostram os totais acumulados.

| Evento | Decisão | Vagas únicas | Envios confirmados |
| --- | --- | ---: | ---: |
| Alerta com a vaga 1042 | Crio a oportunidade. | 1 | 0 |
| Newsletter com a mesma vaga | Registro o segundo canal na ficha existente. | 1 | 0 |
| Portal pede login | Salvo o link para retomar a inscrição. | 1 | 0 |
| Recebo o protocolo DEMO-8 | Confirmo a candidatura. | 1 | 1 |
| Recebo DEMO-8 novamente | Preservo a confirmação original. | 1 | 1 |

## Onde dá para conferir meu trabalho

No [desenho do fluxo](docs/architecture.md), mostro como uma oportunidade passa da triagem para o acompanhamento. No [plano de validação](docs/validation-plan.md), registro os casos que uso para conferir as regras, incluindo vagas parecidas e comprovantes repetidos. Para preservar os dados das pessoas envolvidas, usei exemplos fictícios na demonstração e mantive meus currículos, contatos e comprovantes em ambiente privado.

[Código da simulação no navegador](https://github.com/CleitonSaturninoDosSantos/cleitonsaturninodossantos.github.io/blob/main/index.html) · [LinkedIn](https://www.linkedin.com/in/cleitonsaturnino/)

## English

I adapted the sales pipeline I used at work to manage my own job search. I keep openings and applications in separate Airtable tables and use Google Sheets and Outlook for follow-up. In [my browser demo](https://cleitonsaturninodossantos.github.io/?lang=en#crm), I explain duplicate listings, pending actions and confirmed submissions.

---

[← Portal de matrículas na AWS](https://github.com/CleitonSaturninoDosSantos/aws-enrollment-platform) · [Meu perfil](https://github.com/CleitonSaturninoDosSantos) · [INPLANTA AI SDR →](https://github.com/CleitonSaturninoDosSantos/inplanta-ai-sdr)
