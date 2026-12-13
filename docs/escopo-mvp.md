# Escopo do MVP

## Missão

Entregar em **45 dias** um MVP on-premises que:

1. **audita um CNIS sintético**, apontando lacunas, inconsistências e pendências;
2. **responde consultas jurídicas previdenciárias** com fundamento citado em fonte oficial versionada, abstendo-se quando não há evidência suficiente;
3. **gera um relatório revisável**, em que um profissional aceita, corrige ou rejeita cada achado.

O sistema **apoia** o profissional; não substitui a análise jurídica nem decide sozinho.

## Entregas

### 1. Auditoria de CNIS sintético

- Entrada: extrato CNIS **sintético** (PDF ou estruturado), rotulado como tal.
- Extração com Docling e normalização em vínculos, remunerações e indicadores.
- Regras de auditoria candidatas (todas **a validar com o jurídico** antes de uso real):
  - períodos com data de início sem data de fim;
  - lacunas entre vínculos;
  - vínculos concomitantes;
  - competências sem remuneração ou com remuneração abaixo do salário mínimo da época;
  - indicadores de pendência ou extemporaneidade sinalizados no próprio extrato.
- Cada achado aponta a linha de origem no extrato e a regra que o gerou.

### 2. Consulta jurídica fundamentada

- Pergunta em linguagem natural; resposta com **citação verificável**: dispositivo, URL oficial, data de coleta e hash do texto.
- Recuperação híbrida (vetorial com BGE-M3 + textual) sobre o corpus oficial.
- **Política de abstenção**: sem trecho oficial que sustente a resposta, o sistema responde que não há evidência suficiente e indica o que falta.
- Toda citação gerada é conferida contra o corpus armazenado; citação que não existe no corpus invalida a resposta.

### 3. Relatório revisável

- Resumo, achados da auditoria, fundamentos e ressalvas.
- Campos de revisão por achado: aceito / corrigido / rejeitado, com comentário e identificação do revisor.
- Marca d'água "DADOS SINTÉTICOS" quando a entrada for sintética; aviso de desatualização quando alguma fonte vier de snapshot antigo.

## Fora do escopo

- Nuvem pública (AWS, GCP, Azure) e serviços gerenciados.
- Acesso automático ao Meu INSS ou qualquer sistema que exija login do segurado.
- Decisão jurídica autônoma, protocolo de requerimentos ou petições.
- Jurisprudência sem fonte oficial acessível, verificável e permitida.
- Cálculo definitivo de renda mensal inicial para uso real.
- Spark, Kafka ou qualquer infraestrutura distribuída.

## Critérios de aceite do MVP

- Fluxo ponta a ponta rodando com `docker compose up` em uma máquina local.
- Corpus com EC 103/2019, Lei 8.213/1991, Lei 8.212/1991 e Decreto 3.048/1999, cada fonte com proveniência completa em `config/fontes.yaml`, ou registro explícito do motivo de ausência.
- Conjunto de avaliação com perguntas e respostas esperadas, incluindo perguntas sem resposta no corpus (para medir abstenção).
- Nenhuma citação inventada no conjunto de avaliação.
- Relatório gerado para ao menos três CNIS sintéticos com perfis diferentes.

## Premissas em aberto (decisão do negócio)

Estas premissas mudam requisitos e precisam ser confirmadas antes de avançar nas sprints indicadas:

| Premissa | Por que importa | Até |
|---|---|---|
| **Público-alvo**: escritório de advocacia, contador, RH ou o próprio segurado? | Define linguagem do relatório, nível de detalhe e responsabilidade profissional | S1 |
| **Responsável pela validação jurídica** (nome/OAB, fora do repositório) | Regras de auditoria e respostas só valem após validação | S4 |
| **Licença do código** | Repositório público sem licença = todos os direitos reservados | S1 |
| **Uso comercial** do produto | Condiciona o uso do DataJud e de alguns datasets abertos | S2 |
| **Base legal LGPD** para tratar CNIS real | Sem ela, nenhum CNIS real entra no sistema | antes do uso real |
| **Hardware de produção** (GPU/RAM) | Define tamanho do modelo local (Qwen3 4B ou 8B) e latência aceitável | S5 |
