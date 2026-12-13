# Modelo de ameaças

Revisar a cada sprint e sempre que um componente novo entrar. Formato: ameaça → impacto → controle → estado.

Estado: **ativo** (implementado e verificado), **planejado** (sprint indicada), **política** (regra documentada, sem automação).

## Ativos protegidos

1. Dados pessoais de segurados (CNIS real, relatórios).
2. Integridade do corpus jurídico (o texto citado é o texto oficial).
3. Credenciais (APIs de LLM, MinIO, Postgres, Langfuse).
4. Confiança nas respostas (sem citação inventada, sem conclusão sem revisão).

## Repositório público e CI

| Ameaça | Impacto | Controle | Estado |
|---|---|---|---|
| Segredo commitado | Uso indevido de contas e cotas | gitleaks no pre-commit e no histórico completo no CI; push protection do GitHub; `.env` ignorado | ativo (push protection: ver [configuração](configuracao-github.md)) |
| CPF/NIT ou documento real commitado | Incidente LGPD público e permanente | `check_pii.py` no pre-commit e CI; `.gitignore` de documentos; regras no PR template | ativo |
| Dado pessoal em issue/PR | Idem | Avisos nos templates; moderação; issues em branco desabilitadas | política |
| Logs de CI públicos expõem dados | Vazamento | Nenhum dado real no CI; gitleaks com `--redact`; `check_pii` mascara a saída | ativo |
| PR de fork rouba segredos | Credenciais vazadas | Workflows sem segredos; `pull_request` (nunca `pull_request_target`); aprovação para contribuidores novos | ativo / ver configuração |
| Action comprometida (supply chain) | Execução de código no CI | Actions fixadas por SHA; `GITHUB_TOKEN` somente leitura; `persist-credentials: false`; Dependabot | ativo |
| Dependência vulnerável | Exploração na aplicação | Versões fixadas; Dependency Review; Dependabot; CodeQL | ativo |
| Hook de pre-commit adulterado | Código malicioso no dev | Hooks fixados por SHA | ativo |

## Aplicação

| Ameaça | Impacto | Controle | Estado |
|---|---|---|---|
| **Injeção de prompt** via documento ingerido (PDF/HTML) | Agente ignora regras, vaza dados ou inventa resposta | Conteúdo recuperado tratado como dado, delimitado no prompt; ferramentas do agente em lista fechada; sem acesso à internet em produção; verificação de citação independente do LLM | planejado S5 |
| **Citação inventada** | Fundamento jurídico falso | Toda citação precisa casar com chunk existente (id, URL, hash); senão a resposta é descartada; meta zero no conjunto de avaliação | planejado S5 |
| Resposta sem evidência | Orientação errada | Política de abstenção com limiar; teste com perguntas sem resposta | planejado S5 |
| CNIS real enviado a LLM externo | Incidente LGPD | `PERMITIR_LLM_EXTERNO=false` em produção; bloqueio por zona de dado no cliente LLM | planejado S5 |
| PII em traces (Langfuse/OTel) | Vazamento interno | Langfuse local; máscara antes do envio; retenção curta | planejado S6 |
| Fonte oficial adulterada ou trocada | Corpus incorreto | HTTPS; domínio oficial obrigatório; SHA-256 por versão; versionamento imutável no MinIO | ativo (validador) / planejado S1 (coletor) |
| Fonte desatualizada | Resposta com lei revogada | Data de coleta e vigência por trecho; aviso de desatualização | planejado S2 |
| PDF malicioso (parser) | Execução de código/DoS | Docling em container sem rede, com limite de CPU/memória e tamanho de arquivo | planejado S2 |
| Upload abusivo na API | DoS, path traversal | Limite de tamanho e tipo; nomes de arquivo gerados pelo servidor; Pydantic | planejado S5 |
| Serviços expostos na rede | Acesso ao banco e aos dados | Compose publica portas só em `127.0.0.1`; sem senhas padrão; Streamlit atrás de proxy autenticado | planejado S1/S6 |
| Pesos de modelo adulterados | Comportamento malicioso | Baixar de origem oficial; registrar hash; não executar código remoto (`trust_remote_code=False`) | planejado S3 |
| Acesso indevido a relatórios | Vazamento | Autenticação na API; schema separado; usuário de banco com privilégio mínimo; trilha de auditoria | planejado S5/S6 |

## Riscos de negócio associados

- **Responsabilidade profissional**: o relatório deixa explícito que é rascunho revisável e identifica o revisor.
- **Termos de uso de fontes**: uso comercial de DataJud e datasets precisa de confirmação antes de integrar.
- **Cotas gratuitas**: produção não depende de API externa.
