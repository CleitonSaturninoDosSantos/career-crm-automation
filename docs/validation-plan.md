# Plano de validação — CRM de Carreira

**Status:** matriz de aceitação proposta para o fluxo descrito. Os cenários abaixo não são apresentados como testes automatizados já executados.

## Matriz de testes

| ID | Entrada | Resultado esperado | Tipo |
| --- | --- | --- | --- |
| CRM-01 | Mesmo portal e mesmo ID recebidos por dois canais. | Uma oportunidade; duas origens preservadas no histórico. | Funcional |
| CRM-02 | Mesmo título, empresa diferente ou ID diferente. | Registros separados até revisão. | Antifalso positivo |
| CRM-03 | Vaga sem ID externo. | Comparação assistida por empresa, cargo e URL; sem fusão automática. | Exceção |
| CRM-04 | Portal exige login antes do envio. | Candidatura permanece pendente; não entra na contagem de envios. | Estado |
| CRM-05 | Mesmo comprovante de envio recebido duas vezes. | Uma candidatura confirmada; evento duplicado idempotente. | Idempotência |
| CRM-06 | Mudança de etapa para entrevista ou teste. | Histórico preservado e próxima ação atualizada. | Ciclo de vida |
| CRM-07 | Oportunidade descartada na triagem. | Motivo registrado sem criar candidatura. | Regra de negócio |
| CRM-08 | Exportação de demonstração. | Somente dados sintéticos; nenhum dado pessoal é publicado. | Privacidade |

## Regras de consistência

- Uma candidatura referencia uma oportunidade existente.
- A origem da oportunidade não é sobrescrita quando um novo canal é identificado.
- A contagem de candidaturas confirmadas usa um identificador de envio/comprovante estável quando disponível.
- A transição de pendente para enviada exige evidência de confirmação.
- O mesmo título não é uma chave de deduplicação suficiente.

## Validação manual recomendada

1. Criar duas oportunidades sintéticas com o mesmo título e IDs diferentes.
2. Enviar a mesma oportunidade por dois canais e confirmar que as origens ficam preservadas.
3. Simular um login pendente e conferir se a candidatura não é contabilizada como enviada.
4. Repetir o mesmo evento de confirmação e conferir se a contagem permanece estável.
5. Revisar os dados exportados e confirmar que não há informações pessoais reais.

## Evidência e pendências

A documentação pública explica as regras e apresenta uma simulação com dados fictícios no portfólio. Não há testes automatizados de integrações externas no repositório. Para elevar a evidência técnica, o próximo passo é publicar fixtures sintéticas e testes de contrato sem expor a base pessoal.
