#!/usr/bin/env bash
# Prepara o Google Cloud para o banco de dados acústico do HMAL (sprint 1).
#
# Uso, no Cloud Shell:
#   PROJETO_COM_CREDITO=<id do projeto que já usa o crédito> bash configurar_gcp.sh
#
# O script descobre a conta de faturamento a partir desse projeto, mostra o que vai criar e só age depois de "sim".
# Pode ser executado de novo: o que já existe é mantido. Não apaga nada, não cria chave e não altera o projeto de origem.
set -euo pipefail

PROJETO="${PROJETO:-hmal-dados-piloto}"
PROJETO_COM_CREDITO="${PROJETO_COM_CREDITO:-}"
ORCAMENTO="${ORCAMENTO:-}"
REGIAO="us-central1"
DATASET="hmal_cc_by"
POOL="github-hmal"
PROVEDOR="github"
CONTA="hmal-carga"

# Identificadores numéricos do GitHub: não mudam nem podem ser reaproveitados por terceiros, ao contrário dos nomes.
REPO_ID="1238733705"
DONO_ID="218288586"
WORKFLOW="Hubstry-DeepTech/hubstry-marine-acoustic-layer/.github/workflows/sprint1-carga.yml@refs/heads/main"

BUCKET="${PROJETO}-cc-by"
EMAIL_CONTA="${CONTA}@${PROJETO}.iam.gserviceaccount.com"

passo() { printf '\n== %s\n' "$1"; }
parar() { printf '\nERRO: %s\n' "$1" >&2; exit 1; }

# Permissões e APIs recém-criadas levam alguns segundos para valer.
tentar() {
  local n
  for n in 1 2 3 4 5; do
    if "$@"; then return 0; fi
    [ "$n" -eq 5 ] || { echo "Ainda não disponível; nova tentativa em 15 s ($n/5)"; sleep 15; }
  done
  return 1
}

[ -n "$PROJETO_COM_CREDITO" ] || parar "informe PROJETO_COM_CREDITO (id do projeto que já usa o crédito)."
[ "$PROJETO" != "$PROJETO_COM_CREDITO" ] || parar "o projeto novo não pode ser o projeto que já usa o crédito."

passo "Conferindo conta e faturamento (só leitura)"
USUARIO=$(gcloud config get-value account 2>/dev/null)
[ -n "$USUARIO" ] || parar "nenhuma conta ativa no gcloud."
FATURAMENTO=$(gcloud billing projects describe "$PROJETO_COM_CREDITO" --format='value(billingAccountName)') \
  || parar "sem acesso ao projeto $PROJETO_COM_CREDITO com a conta $USUARIO."
FATURAMENTO="${FATURAMENTO#billingAccounts/}"
[ -n "$FATURAMENTO" ] || parar "o projeto $PROJETO_COM_CREDITO não está ligado a uma conta de faturamento."
NOME_FATURAMENTO=$(gcloud billing accounts describe "$FATURAMENTO" --format='value(displayName)') \
  || parar "sem permissão para ler a conta de faturamento."
ABERTA=$(gcloud billing accounts describe "$FATURAMENTO" --format='value(open)')
[ "$ABERTA" = "True" ] || parar "a conta de faturamento está fechada."
MOEDA=$(gcloud billing accounts describe "$FATURAMENTO" --format='value(currencyCode)')
if [ -z "$ORCAMENTO" ]; then
  case "$MOEDA" in
    USD) ORCAMENTO=25 ;;
    BRL) ORCAMENTO=140 ;;
    *) parar "moeda ${MOEDA:-desconhecida}: informe ORCAMENTO, só o número, equivalente a 25 dólares." ;;
  esac
fi

cat <<RESUMO

Conta Google:          $USUARIO
Faturamento:           $NOME_FATURAMENTO (final ${FATURAMENTO: -4}, $MOEDA)
Projeto novo:          $PROJETO
Região:                $REGIAO
Armazenamento privado: gs://$BUCKET
Tabelas:               $DATASET (fontes, pacotes, gravacoes, anotacoes, splits)
Alerta de orçamento:   $ORCAMENTO $MOEDA por mês (avisa, não bloqueia)
Acesso do GitHub:      só o workflow sprint1-carga.yml, na main, sem chave

Confira se o faturamento acima é o que tem o crédito. O script não consegue ver o saldo.
RESUMO
read -r -p 'Digite "sim" para criar: ' RESPOSTA
[ "$RESPOSTA" = "sim" ] || { echo "Nada foi criado."; exit 0; }

passo "Projeto"
if gcloud projects describe "$PROJETO" >/dev/null 2>&1; then
  echo "Já existe"
else
  gcloud projects create "$PROJETO" --name="HMAL Dados Piloto" \
    || parar "não foi possível criar. Se o nome já estiver em uso, rode de novo com PROJETO=outro-nome."
fi
LIGADO=$(gcloud billing projects describe "$PROJETO" --format='value(billingAccountName)')
case "$LIGADO" in
  "billingAccounts/$FATURAMENTO") echo "Faturamento já ligado" ;;
  "") gcloud billing projects link "$PROJETO" --billing-account="$FATURAMENTO" >/dev/null ;;
  *) parar "o projeto $PROJETO já está ligado a outra conta de faturamento." ;;
esac
NUMERO=$(gcloud projects describe "$PROJETO" --format='value(projectNumber)')

passo "APIs"
tentar gcloud services enable --project="$PROJETO" \
  billingbudgets.googleapis.com bigquery.googleapis.com cloudresourcemanager.googleapis.com \
  iam.googleapis.com iamcredentials.googleapis.com storage.googleapis.com sts.googleapis.com

passo "Alerta de orçamento"
# Os créditos ficam fora da conta: com eles incluídos, o gasto apareceria como zero e o alerta não dispararia.
criar_orcamento() {
  local existente
  existente=$(gcloud billing budgets list --billing-account="$FATURAMENTO" --billing-project="$PROJETO" \
    --filter="displayName=$PROJETO" --format='value(name)') || return 1
  if [ -n "$existente" ]; then echo "Já existe"; return 0; fi
  gcloud billing budgets create --billing-account="$FATURAMENTO" --billing-project="$PROJETO" \
    --display-name="$PROJETO" --budget-amount="$ORCAMENTO" --filter-projects="projects/$NUMERO" \
    --credit-types-treatment=exclude-all-credits \
    --threshold-rule=percent=0.2 --threshold-rule=percent=0.5 --threshold-rule=percent=1.0
}
tentar criar_orcamento || parar "o alerta de orçamento não foi criado. Nenhum recurso com custo foi criado nesta execução."

passo "Armazenamento privado"
if gcloud storage buckets describe "gs://$BUCKET" --project="$PROJETO" >/dev/null 2>&1; then
  echo "Já existe"
else
  LIMPEZA=$(mktemp)
  echo '{"rule":[{"action":{"type":"AbortIncompleteMultipartUpload"},"condition":{"age":1}}]}' > "$LIMPEZA"
  tentar gcloud storage buckets create "gs://$BUCKET" --project="$PROJETO" --location="$REGIAO" \
    --uniform-bucket-level-access --public-access-prevention --lifecycle-file="$LIMPEZA"
  rm -f "$LIMPEZA"
fi

passo "Conta de serviço, sem chave"
if gcloud iam service-accounts describe "$EMAIL_CONTA" --project="$PROJETO" >/dev/null 2>&1; then
  echo "Já existe"
else
  tentar gcloud iam service-accounts create "$CONTA" --project="$PROJETO" --display-name="HMAL carga de dados"
fi
# Lê e acrescenta arquivos; não apaga nem sobrescreve.
for papel in roles/storage.objectCreator roles/storage.objectViewer; do
  tentar gcloud storage buckets add-iam-policy-binding "gs://$BUCKET" --project="$PROJETO" \
    --member="serviceAccount:$EMAIL_CONTA" --role="$papel" >/dev/null
done
tentar gcloud projects add-iam-policy-binding "$PROJETO" --condition=None \
  --member="serviceAccount:$EMAIL_CONTA" --role=roles/bigquery.jobUser >/dev/null
echo "Permissões aplicadas"

passo "Tabelas"
SQL=$(cat <<SQL
CREATE SCHEMA IF NOT EXISTS \`$PROJETO.$DATASET\`
  OPTIONS (location = "$REGIAO", description = "Dados de terceiros sob CC BY 4.0. Não misturar com fontes de uso não comercial.");

CREATE TABLE IF NOT EXISTS \`$PROJETO.$DATASET.fontes\` (
  fonte_id STRING NOT NULL, titulo STRING NOT NULL, autores STRING NOT NULL, doi STRING, versao STRING,
  licenca STRING NOT NULL, licenca_url STRING, uso_comercial_permitido BOOL NOT NULL,
  origem_primaria STRING, citacao STRING NOT NULL, modificacoes STRING, registrado_em TIMESTAMP NOT NULL);

CREATE TABLE IF NOT EXISTS \`$PROJETO.$DATASET.pacotes\` (
  pacote_id STRING NOT NULL, fonte_id STRING NOT NULL, arquivo STRING NOT NULL, url STRING NOT NULL,
  bytes INT64 NOT NULL, md5_origem STRING, sha256_snapshot STRING NOT NULL, gcs_uri STRING NOT NULL,
  baixado_em TIMESTAMP NOT NULL, commit_sha STRING NOT NULL);

CREATE TABLE IF NOT EXISTS \`$PROJETO.$DATASET.gravacoes\` (
  gravacao_id STRING NOT NULL, pacote_id STRING NOT NULL, fonte_id STRING NOT NULL,
  parte_origem STRING NOT NULL, conjunto STRING NOT NULL, arquivo STRING NOT NULL, caminho_no_pacote STRING NOT NULL,
  sha256 STRING NOT NULL, bytes INT64 NOT NULL, taxa_hz INT64 NOT NULL, bits INT64 NOT NULL, formato STRING NOT NULL,
  canais INT64 NOT NULL, duracao_s FLOAT64 NOT NULL, uso_comercial_permitido BOOL NOT NULL);

CREATE TABLE IF NOT EXISTS \`$PROJETO.$DATASET.anotacoes\` (
  anotacao_id STRING NOT NULL, gravacao_id STRING NOT NULL, rotulo STRING NOT NULL, anotador STRING,
  freq_min_hz FLOAT64, freq_max_hz FLOAT64, inicio TIMESTAMP NOT NULL, fim TIMESTAMP NOT NULL,
  arquivo_anotacao STRING NOT NULL, arquivo_anotacao_sha256 STRING NOT NULL, origem_anotacao STRING NOT NULL);

CREATE TABLE IF NOT EXISTS \`$PROJETO.$DATASET.splits\` (
  split_id STRING NOT NULL, versao_split STRING NOT NULL, gravacao_id STRING NOT NULL, papel STRING NOT NULL,
  congelado_em TIMESTAMP NOT NULL, manifesto_sha256 STRING NOT NULL);

GRANT \`roles/bigquery.dataEditor\` ON SCHEMA \`$PROJETO.$DATASET\` TO "serviceAccount:$EMAIL_CONTA";
SQL
)
criar_tabelas() {
  bq --headless --project_id="$PROJETO" --location="$REGIAO" query --use_legacy_sql=false "$SQL" >/dev/null
}
tentar criar_tabelas
echo "Prontas"

passo "Acesso do GitHub, sem chave"
CONDICAO="assertion.repository_id=='$REPO_ID' && assertion.repository_owner_id=='$DONO_ID'"
CONDICAO+=" && assertion.ref=='refs/heads/main' && assertion.event_name=='workflow_dispatch'"
CONDICAO+=" && assertion.workflow_ref=='$WORKFLOW'"
MAPA="google.subject=assertion.sub,attribute.repository_id=assertion.repository_id"
if gcloud iam workload-identity-pools describe "$POOL" --project="$PROJETO" --location=global >/dev/null 2>&1; then
  echo "Pool já existe"
else
  tentar gcloud iam workload-identity-pools create "$POOL" --project="$PROJETO" --location=global \
    --display-name="GitHub HMAL"
fi
# Se o provedor já existe, a condição é reaplicada: uma versão antiga e mais aberta não pode sobreviver.
if gcloud iam workload-identity-pools providers describe "$PROVEDOR" --project="$PROJETO" --location=global \
  --workload-identity-pool="$POOL" >/dev/null 2>&1; then
  ACAO=update-oidc
else
  ACAO=create-oidc
fi
tentar gcloud iam workload-identity-pools providers "$ACAO" "$PROVEDOR" --project="$PROJETO" --location=global \
  --workload-identity-pool="$POOL" --issuer-uri="https://token.actions.githubusercontent.com/" \
  --attribute-mapping="$MAPA" --attribute-condition="$CONDICAO"
tentar gcloud iam service-accounts add-iam-policy-binding "$EMAIL_CONTA" --project="$PROJETO" \
  --role=roles/iam.workloadIdentityUser \
  --member="principalSet://iam.googleapis.com/projects/$NUMERO/locations/global/workloadIdentityPools/$POOL/attribute.repository_id/$REPO_ID" \
  >/dev/null

cat <<FIM

PRONTO. Copie só as duas linhas abaixo (não são segredo):
PROJETO=$PROJETO
NUMERO=$NUMERO
FIM
