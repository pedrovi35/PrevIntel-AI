# Configuração de segurança do repositório no GitHub

Estas opções ficam nas configurações do repositório e **não** são versionadas. Um mantenedor com permissão de administrador precisa aplicá-las. Marque cada item ao concluir.

## Settings → Security (Code security and analysis)

- [ ] **Private vulnerability reporting**: ativado (necessário para o canal do SECURITY.md).
- [ ] **Dependency graph**: ativado.
- [ ] **Dependabot alerts**: ativado.
- [ ] **Dependabot security updates**: ativado.
- [ ] **Secret scanning**: ativado.
- [ ] **Push protection**: ativado (bloqueia push com segredo conhecido).
- [ ] **Code scanning**: usar o workflow `seguranca.yml` (CodeQL); não ativar também o "default setup", para evitar duplicidade.

## Settings → Rules → Rulesets (branch `main`)

- [ ] Restringir exclusão e **bloquear force push**.
- [ ] **Exigir pull request** antes do merge, com pelo menos **1 aprovação**.
- [ ] Descartar aprovações quando houver novo commit.
- [ ] **Exigir revisão dos Code Owners**.
- [ ] Exigir que a aprovação mais recente seja de alguém que não fez o último push.
- [ ] Exigir resolução de conversas.
- [ ] **Status checks obrigatórios**: `Lint, testes e verificações de dados`, `Segredos no histórico (gitleaks)`, `Análise estática (CodeQL)`, `Revisão de dependências`.
- [ ] Exigir branch atualizada antes do merge.
- [ ] Histórico linear (squash merge).
- [ ] Opcional: exigir commits assinados.

## Settings → Actions → General

- [ ] **Workflow permissions**: "Read repository contents and packages permissions" (somente leitura).
- [ ] Desmarcar "Allow GitHub Actions to create and approve pull requests".
- [ ] **Fork pull request workflows**: exigir aprovação para **todos os colaboradores externos**.
- [ ] Opcional: permitir apenas actions do GitHub, de criadores verificados e as listadas (`gitleaks` é baixado como binário com checksum, não como action).

## Settings → General

- [ ] Desativar **Wikis** (documentação fica versionada em `docs/`).
- [ ] Merge: permitir apenas **squash merge**; apagar branch após merge.
- [ ] Issues: manter; templates já desativam issues em branco.

## Contas

- [ ] **2FA obrigatório** para todos os mantenedores.
- [ ] Tokens pessoais com escopo mínimo e expiração.
- [ ] Revisar colaboradores e permissões a cada sprint.

## Moderação

- [ ] Settings → Moderation options: limitar interações temporariamente se houver spam.
- [ ] Ao encontrar dado pessoal em issue/comentário: ocultar ou editar imediatamente e seguir [Incidentes](../governanca-de-dados.md#incidentes).
