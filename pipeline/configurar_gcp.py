#!/usr/bin/env python3
"""Prepara e confere o Google Cloud do banco de dados acústico do HMAL (sprint 1).

Uso, no Cloud Shell:
    python3 configurar_gcp.py --projeto-com-credito ID [--somente-conferir]

1. Confere, só com leitura, a conta, o faturamento e tudo o que já existir.
2. Se algo existente divergir do esperado, para sem alterar nada.
3. Mostra o plano e só cria depois de "sim".
4. No fim, relê e confere todos os recursos.

Pode ser repetido depois de uma interrupção. Não apaga nada, não cria chave e não altera o projeto de origem.
"""

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
import time

REGIAO = "us-central1"
DEFINITIVO, TEMPORARIO = "hmal_cc_by", "hmal_tmp"
POOL, PROVEDOR, CONTA, PAPEL = "github-hmal", "github", "hmal-carga", "hmalCargaDefinitiva"
MARCA = {"finalidade": "hmal-dados-piloto"}
ORCAMENTOS = {"USD": 25, "BRL": 140}
LIMIARES = [0.2, 0.5, 1.0]
COTA_ID, COTA_PREFERENCIA, COTA_GIB = "QueryUsagePerDay", "hmal-consulta-diaria", 10
COTA_UNIDADES = {"By": 2**30, "KiBy": 2**20, "MiBy": 2**10, "GiBy": 1}

# Identificadores numéricos do GitHub: não mudam nem podem ser reaproveitados por terceiros, ao contrário dos nomes.
REPO_ID, DONO_ID = "1238733705", "218288586"
WORKFLOW = "Hubstry-DeepTech/hubstry-marine-acoustic-layer/.github/workflows/sprint1-carga.yml@refs/heads/main"
EMISSOR = "https://token.actions.githubusercontent.com/"
MAPA = {"google.subject": "assertion.sub", "attribute.repository_id": "assertion.repository_id"}
CONDICAO = (
    f"assertion.repository_id=='{REPO_ID}' && assertion.repository_owner_id=='{DONO_ID}'"
    " && assertion.ref=='refs/heads/main' && assertion.event_name=='workflow_dispatch'"
    f" && assertion.workflow_ref=='{WORKFLOW}'"
)

APIS = [f"{a}.googleapis.com" for a in (
    "bigquery", "billingbudgets", "cloudquotas", "cloudresourcemanager", "iam", "iamcredentials", "storage", "sts")]
# Nas tabelas definitivas a carga lê e insere; não pode apagar a tabela nem mudar o esquema.
PERMISSOES = ["bigquery.tables.get", "bigquery.tables.getData", "bigquery.tables.updateData"]
CICLO = [
    {"action": {"type": "AbortIncompleteMultipartUpload"}, "condition": {"age": 1}},
    {"action": {"type": "Delete"}, "condition": {"age": 30, "matchesPrefix": ["intermediario/"]}},
]

# nome tipo, com "!" quando obrigatório
TABELAS = {
    "fontes": "fonte_id STRING!, titulo STRING!, autores STRING!, doi STRING, versao STRING, licenca STRING!, "
              "licenca_url STRING, licenca_evidencia STRING!, uso_comercial_permitido BOOL!, origem_primaria STRING, "
              "citacao STRING!, modificacoes STRING, registrado_em TIMESTAMP!",
    "pacotes": "pacote_id STRING!, fonte_id STRING!, arquivo STRING!, url STRING!, bytes INT64!, md5_origem STRING, "
               "sha256_snapshot STRING!, gcs_uri STRING!, baixado_em TIMESTAMP!, commit_sha STRING!",
    "gravacoes": "gravacao_id STRING!, pacote_id STRING!, fonte_id STRING!, parte_origem STRING!, conjunto STRING!, "
                 "arquivo STRING!, caminho_no_pacote STRING!, inicio TIMESTAMP!, sha256 STRING!, bytes INT64!, "
                 "taxa_hz INT64!, bits INT64!, formato STRING!, canais INT64!, duracao_s FLOAT64!, "
                 "uso_comercial_permitido BOOL!",
    "anotacoes": "anotacao_id STRING!, gravacao_id STRING!, rotulo STRING!, anotador STRING, freq_min_hz FLOAT64!, "
                 "freq_max_hz FLOAT64!, inicio TIMESTAMP!, fim TIMESTAMP!, arquivo_anotacao STRING!, "
                 "arquivo_anotacao_sha256 STRING!, origem_anotacao STRING!, ressalva STRING",
    "splits": "split_id STRING!, versao_split STRING!, gravacao_id STRING!, papel STRING!, congelado_em TIMESTAMP!, "
              "manifesto_sha256 STRING!",
}
TIPOS_API = {"INT64": "INTEGER", "FLOAT64": "FLOAT", "BOOL": "BOOLEAN"}

# Três situações diferentes, testadas nesta ordem: a mensagem de API desligada também fala em permissão.
API_DESLIGADA = re.compile(r"SERVICE_DISABLED|has not been used|accessNotConfigured|API .*not enabled", re.I)
ACESSO_RECUSADO = re.compile(r"PERMISSION_DENIED|does not have permission|access denied|forbidden|\b403\b", re.I)
AUSENTE = re.compile(r"NOT_FOUND|not found|does not exist|\b404\b", re.I)
PUBLICO = {"allUsers", "allAuthenticatedUsers"}


class Parar(Exception):
    """Interrompe a execução com uma mensagem para o responsável."""


class ApiDesligada(Exception):
    """Não dá para saber se o recurso existe enquanto a API dele estiver desligada."""


class Ressalva(str):
    """Item que não pôde ser confirmado por inteiro, mas não impede o uso."""


def executar(comando):
    ambiente = {**os.environ, "CLOUDSDK_CORE_DISABLE_PROMPTS": "1",
                "CLOUDSDK_CORE_SHOULD_PROMPT_TO_ENABLE_API": "False"}
    r = subprocess.run(comando, capture_output=True, text=True, env=ambiente, check=False)
    return r.returncode, r.stdout, r.stderr


def colunas(tabela):
    return [(n, t.rstrip("!"), t.endswith("!")) for n, t in (c.split() for c in TABELAS[tabela].split(", "))]


def membros(politica):
    """Conjunto de pares (papel, membro) de uma política de acesso."""
    return {(b["role"], m) for b in (politica or {}).get("bindings", []) for m in b.get("members", [])}


class Pendente(Ressalva):
    """Ressalva que pode se resolver sozinha em minutos; a conferência final espera um pouco por ela."""


class Nuvem:
    def __init__(self, projeto, origem, orcamento=None, rodar=executar, dormir=time.sleep, dizer=print):
        self.projeto, self.origem, self.orcamento = projeto, origem, orcamento
        self.rodar, self.dormir, self.dizer = rodar, dormir, dizer
        self.balde = f"{projeto}-cc-by"
        self.email = f"{CONTA}@{projeto}.iam.gserviceaccount.com"
        self.sa = f"serviceAccount:{self.email}"
        self.papel = f"projects/{projeto}/roles/{PAPEL}"
        self.numero = None
        self.sem_cota = False

    # --- comandos -------------------------------------------------------------------------------------------------

    def ler(self, *comando):
        """Lê um recurso em JSON; None só quando o Google responde que ele não existe."""
        codigo, saida, erro = self.rodar(list(comando))
        if codigo:
            texto = erro + saida
            if API_DESLIGADA.search(texto):
                raise ApiDesligada
            recusado = ACESSO_RECUSADO.search(texto)
            if AUSENTE.search(texto) and not recusado:
                return None
            motivo = "acesso recusado" if recusado else "leitura falhou"
            raise Parar(f"{motivo}: {' '.join(comando[:5])}\n{(erro or saida).strip()[:600]}")
        inicio = re.search(r"[\[{]", saida)
        return json.loads(saida[inicio.start():]) if inicio else None

    def gcloud(self, *a):
        return self.ler("gcloud", *a, "--format=json")

    def bq(self, *a):
        return self.ler("bq", "--headless", f"--project_id={self.projeto}", "--format=json", *a)

    def mudar(self, *comando, tentativas=6):
        """Executa uma alteração. Repete porque permissões e APIs novas levam até alguns minutos para valer."""
        for n in range(1, tentativas + 1):
            codigo, saida, erro = self.rodar(list(comando))
            if codigo == 0:
                return
            if n < tentativas:
                self.dizer(f"  aguardando o Google liberar ({n}/{tentativas - 1})")
                self.dormir(20)
        raise Parar(f"não foi possível executar: {' '.join(comando[:5])}\n{(erro or saida).strip()[:600]}")

    # --- leitura inicial ------------------------------------------------------------------------------------------

    def preparar(self):
        if self.projeto == self.origem:
            raise Parar("o projeto novo não pode ser o projeto que já usa o crédito.")
        codigo, saida, _ = self.rodar(["gcloud", "config", "get-value", "account"])
        self.usuario = saida.strip()
        if codigo or not self.usuario or self.usuario == "(unset)":
            raise Parar("nenhuma conta ativa no gcloud.")
        ligacao = self.gcloud("billing", "projects", "describe", self.origem) or {}
        self.faturamento = ligacao.get("billingAccountName", "").removeprefix("billingAccounts/")
        if not self.faturamento:
            raise Parar(f"a conta {self.usuario} não vê faturamento no projeto {self.origem}.")
        conta = self.gcloud("billing", "accounts", "describe", self.faturamento) or {}
        if not conta.get("open"):
            raise Parar("a conta de faturamento está fechada ou não pode ser lida.")
        self.nome_faturamento, self.moeda = conta.get("displayName", "?"), conta.get("currencyCode", "")
        if self.orcamento is None:
            if self.moeda not in ORCAMENTOS:
                raise Parar(f"moeda {self.moeda or 'desconhecida'}: informe --orcamento equivalente a 25 dólares.")
            self.orcamento = ORCAMENTOS[self.moeda]

    def existe_projeto(self):
        achados = self.gcloud("projects", "list", f"--filter=projectId={self.projeto}") or []
        if not achados:
            return False
        p = achados[0]
        if p.get("lifecycleState") != "ACTIVE":
            raise Parar(f"o projeto {self.projeto} existe, mas está em exclusão.")
        if any(p.get("labels", {}).get(k) != v for k, v in MARCA.items()):
            raise Parar(f"o projeto {self.projeto} existe e não foi criado por este script. Use --projeto outro-nome.")
        self.numero = str(p["projectNumber"])
        return True

    # --- conferência ----------------------------------------------------------------------------------------------

    def itens(self):
        itens = {
            "faturamento": self.c_faturamento, "acesso ao projeto": self.c_projeto,
            "permissões herdadas": self.c_herdadas, "orçamento": self.c_orcamento,
            "cota diária": self.c_cota, "armazenamento": self.c_balde, "acesso ao armazenamento": self.c_acesso_balde,
            "conta de serviço": self.c_conta, "acesso do GitHub": self.c_provedor,
            "vínculo com o GitHub": self.c_vinculo, "papel restrito": self.c_papel,
            "conjunto definitivo": self.c_definitivo, "conjunto temporário": self.c_temporario,
        }
        itens.update({f"tabela {t}": (lambda t=t: self.c_tabela(t)) for t in TABELAS})
        return itens

    def conferir(self):
        """Devolve {recurso: "ok" | "ausente" | "API desligada" | Ressalva | lista de divergências}, sem alterar nada."""
        estado = {}
        for nome, funcao in self.itens().items():
            try:
                r = funcao()
            except ApiDesligada:
                r = "API desligada"
            estado[nome] = "ausente" if r is None else (r or "ok")
        return estado

    @staticmethod
    def comparar(pares):
        return [f"{nome}: esperado {esperado!r}, encontrado {achado!r}"
                for nome, achado, esperado in pares if achado != esperado]

    def acesso(self, politica, esperado):
        """Compara vínculos da conta de carga e do GitHub; None se ainda faltar algum esperado e nada sobrar."""
        achado = membros(politica)
        nossos = {(p, m) for p, m in achado if self.email in m or m.startswith(("principal:", "principalSet:"))}
        problemas = [f"acesso público: {p}" for p, m in sorted(achado) if m in PUBLICO]
        problemas += [f"acesso além do previsto: {p} para {m}" for p, m in sorted(nossos - esperado)]
        problemas += [f"acesso com condição não prevista: {b['role']}" for b in (politica or {}).get("bindings", [])
                      if b.get("condition") and any((b["role"], m) in esperado for m in b.get("members", []))]
        return problemas or (None if esperado - achado else [])

    def c_faturamento(self):
        nome = (self.gcloud("billing", "projects", "describe", self.projeto) or {}).get("billingAccountName", "")
        return self.comparar([("conta", nome, f"billingAccounts/{self.faturamento}")]) if nome else None

    def c_herdadas(self):
        try:
            niveis = self.gcloud("projects", "get-ancestors-iam-policy", self.projeto) or []
        except Parar:
            return Ressalva("não conferidas: esta conta não pode lê-las; os acessos efetivos só foram vistos em parte")
        return [f"herdado de {n.get('type')}: {h}" for n in niveis if n.get("type") != "project"
                for h in self.acesso(n.get("policy"), set())]

    def c_projeto(self):
        return self.acesso(self.gcloud("projects", "get-iam-policy", self.projeto),
                           {("roles/bigquery.jobUser", self.sa)})

    def c_orcamento(self):
        todos = self.gcloud("billing", "budgets", "list", f"--billing-account={self.faturamento}",
                            f"--billing-project={self.projeto}")
        achados = [b for b in todos or [] if b.get("displayName") == self.projeto]
        if not achados:
            return None
        if len(achados) > 1:
            return ["há mais de um orçamento com este nome"]
        b = achados[0]
        valor, filtro = b.get("amount", {}).get("specifiedAmount", {}), b.get("budgetFilter", {})
        extras = sorted(set(filtro) - {"projects", "creditTypesTreatment", "calendarPeriod"})
        return self.comparar([
            ("valor", str(valor.get("units")), str(self.orcamento)), ("moeda", valor.get("currencyCode"), self.moeda),
            ("fração do valor", valor.get("nanos", 0), 0), ("escopo", filtro.get("projects"), [f"projects/{self.numero}"]),
            ("créditos", filtro.get("creditTypesTreatment"), "EXCLUDE_ALL_CREDITS"),
            ("período", filtro.get("calendarPeriod", "MONTH"), "MONTH"), ("outros filtros", extras, []),
            ("limiares", sorted((float(r["thresholdPercent"]), r.get("spendBasis", "CURRENT_SPEND"))
                                for r in b.get("thresholdRules", [])), [(x, "CURRENT_SPEND") for x in LIMIARES]),
            ("aviso por e-mail desligado",
             b.get("notificationsRule", {}).get("disableDefaultIamRecipients", False), False),
        ])

    def valor_cota(self):
        info = self.gcloud("quotas", "info", "describe", COTA_ID, "--service=bigquery.googleapis.com",
                           f"--project={self.projeto}") or {}
        fator = COTA_UNIDADES.get(info.get("metricUnit", "").split("/")[0])
        if fator is None:
            # Sem unidade explícita, o valor padrão de fábrica (200 TiB por dia) revela a unidade usada.
            padroes = {str(d.get("details", {}).get("value")) for d in info.get("dimensionsInfos", [])}
            fator = next((f for f in COTA_UNIDADES.values() if str(200 * 2**10 * f) in padroes), None)
        return None if fator is None else COTA_GIB * fator

    def esperar_cota(self):
        for _ in range(4):
            valor = self.valor_cota()
            if valor:
                return valor
            self.dormir(20)
        raise Parar("o Google não informou a unidade da cota")

    def c_cota(self):
        p = self.gcloud("quotas", "preferences", "describe", COTA_PREFERENCIA, f"--project={self.projeto}")
        if p is None:
            if not self.sem_cota:
                return None
            return Ressalva("NÃO APLICADA: não há limite diário de consultas; resta só o limite de 1 GB por consulta "
                            "do workflow")
        valores, esperado = p.get("quotaConfig", {}), str(self.valor_cota())
        problemas = self.comparar([
            ("cota", p.get("quotaId"), COTA_ID), ("serviço", p.get("service"), "bigquery.googleapis.com"),
            ("limite pedido", str(valores.get("preferredValue")), esperado),
        ])
        concedido = valores.get("grantedValue")
        if problemas or str(concedido) == esperado:
            return problemas
        # Pedir não é aplicar: só o valor concedido pelo Google conta como limite em vigor.
        return Pendente(f"PEDIDA, MAS NÃO CONFIRMADA: o Google ainda não concedeu o limite (valor em vigor: "
                        f"{concedido or 'não informado'}). Rode de novo mais tarde para conferir")

    def c_balde(self):
        b = self.gcloud("storage", "buckets", "describe", f"gs://{self.balde}", "--raw")
        if b is None:
            return None
        acesso = b.get("iamConfiguration", {})
        ordem = lambda regras: sorted(json.dumps(r, sort_keys=True) for r in regras)  # noqa: E731
        return self.comparar([
            ("projeto dono", str(b.get("projectNumber")), self.numero),
            ("local", b.get("location", "").lower(), REGIAO),
            ("acesso uniforme", acesso.get("uniformBucketLevelAccess", {}).get("enabled"), True),
            ("bloqueio de acesso público", acesso.get("publicAccessPrevention"), "enforced"),
            ("retenção", ordem(b.get("lifecycle", {}).get("rule", [])), ordem(CICLO)),
        ])

    def c_acesso_balde(self):
        politica = self.gcloud("storage", "buckets", "get-iam-policy", f"gs://{self.balde}")
        if politica is None:
            return None
        return self.acesso(politica, {(p, self.sa) for p in self.papeis_balde()})

    @staticmethod
    def papeis_balde():
        return "roles/storage.objectCreator", "roles/storage.objectViewer"

    def c_conta(self):
        c = self.gcloud("iam", "service-accounts", "describe", self.email, f"--project={self.projeto}")
        if c is None:
            return None
        chaves = self.gcloud("iam", "service-accounts", "keys", "list", f"--iam-account={self.email}",
                             "--managed-by=user", f"--project={self.projeto}") or []
        return self.comparar([("desativada", c.get("disabled", False), False), ("chaves permanentes", len(chaves), 0)])

    def c_provedor(self):
        local = ["--location=global", f"--project={self.projeto}"]
        pool = self.gcloud("iam", "workload-identity-pools", "describe", POOL, *local)
        if pool is None:
            return None
        problemas = self.comparar([("grupo ativo", pool.get("state"), "ACTIVE"),
                                   ("grupo desativado", pool.get("disabled", False), False)])
        lista = self.gcloud("iam", "workload-identity-pools", "providers", "list",
                            f"--workload-identity-pool={POOL}", "--show-deleted", *local) or []
        nomes = sorted(p["name"].rsplit("/", 1)[1] for p in lista)
        if problemas or not nomes:
            return problemas or None
        p = lista[0]
        return self.comparar([("provedores no grupo", nomes, [PROVEDOR])]) or self.comparar([
            ("estado", p.get("state"), "ACTIVE"), ("desativado", p.get("disabled", False), False),
            ("condição", p.get("attributeCondition"), CONDICAO), ("mapeamento", p.get("attributeMapping"), MAPA),
            ("emissor", p.get("oidc", {}).get("issuerUri", "").rstrip("/"), EMISSOR.rstrip("/")),
            ("públicos extras", p.get("oidc", {}).get("allowedAudiences", []), []),
        ])

    def principal(self):
        return (f"principalSet://iam.googleapis.com/projects/{self.numero}/locations/global/"
                f"workloadIdentityPools/{POOL}/attribute.repository_id/{REPO_ID}")

    def c_vinculo(self):
        politica = self.gcloud("iam", "service-accounts", "get-iam-policy", self.email, f"--project={self.projeto}")
        esperado = {("roles/iam.workloadIdentityUser", self.principal())}
        if politica is None:
            return None
        sobra = sorted(membros(politica) - esperado)
        return [f"acesso além do previsto: {p} para {m}" for p, m in sobra] or self.acesso(politica, esperado)

    def c_papel(self):
        p = self.gcloud("iam", "roles", "describe", PAPEL, f"--project={self.projeto}")
        if p is None:
            return None
        return self.comparar([("excluído", p.get("deleted", False), False),
                              ("permissões", sorted(p.get("includedPermissions", [])), PERMISSOES)])

    def conjunto(self, nome, esperado_conta, validade):
        d = self.bq("show", nome)
        if d is None:
            return None
        acessos = d.get("access", [])
        publicos = [a for a in acessos if a.get("specialGroup") == "allAuthenticatedUsers" or a.get("iamMember") in PUBLICO]
        conta = sorted(a.get("role", "") for a in acessos if a.get("userByEmail") == self.email)
        problemas = self.comparar([("local", d.get("location", "").lower(), REGIAO),
                                   ("validade das tabelas (ms)", d.get("defaultTableExpirationMs"), validade),
                                   ("acessos públicos", len(publicos), 0)])
        aceitos = {"WRITER", "roles/bigquery.dataEditor"} if esperado_conta else set()
        sobra = [r for r in conta if r not in aceitos]
        problemas += [f"acesso além do previsto da conta de carga: {r}" for r in sobra]
        return problemas or (None if esperado_conta and not conta else [])

    def c_definitivo(self):
        return self.conjunto(DEFINITIVO, False, None)

    def c_temporario(self):
        return self.conjunto(TEMPORARIO, True, "86400000")

    def c_tabela(self, t):
        esquema = self.bq("show", "--schema", f"{DEFINITIVO}.{t}")
        if esquema is None:
            return None
        achado = [(c["name"], c["type"], c.get("mode", "NULLABLE")) for c in esquema]
        esperado = [(n, TIPOS_API.get(tp, tp), "REQUIRED" if ob else "NULLABLE") for n, tp, ob in colunas(t)]
        if achado != esperado:
            return ["colunas diferentes do esperado"]
        return self.acesso(self.bq("get-iam-policy", "--table", f"{DEFINITIVO}.{t}"), {(self.papel, self.sa)})

    # --- criação --------------------------------------------------------------------------------------------------

    def sql(self, texto):
        self.mudar("bq", "--headless", f"--project_id={self.projeto}", f"--location={REGIAO}", "query",
                   "--use_legacy_sql=false", texto)

    def criar_projeto(self):
        marca = ",".join(f"{k}={v}" for k, v in MARCA.items())
        self.mudar("gcloud", "projects", "create", self.projeto, "--name=HMAL Dados Piloto", f"--labels={marca}",
                   tentativas=1)
        for _ in range(6):
            if self.existe_projeto():
                return
            self.dormir(10)
        raise Parar("o projeto foi criado, mas ainda não aparece. Rode de novo em alguns minutos.")

    def completar(self, estado):
        """Cria só o que está ausente, com os controles de gasto antes de qualquer recurso que gere custo."""
        p = f"--project={self.projeto}"
        if estado["faturamento"] == "ausente":
            self.dizer("- faturamento")
            self.mudar("gcloud", "billing", "projects", "link", self.projeto, f"--billing-account={self.faturamento}")
        self.dizer("- APIs")
        self.mudar("gcloud", "services", "enable", p, *APIS)
        # Com as APIs ligadas, o que antes era desconhecido passa a ser conferido antes de qualquer criação.
        for n in range(10):
            estado = self.conferir()
            if "API desligada" not in estado.values():
                break
            self.dizer("  aguardando as APIs")
            self.dormir(20)
        else:
            raise Parar("as APIs ainda não responderam. Rode de novo em alguns minutos.")
        exigir_compativel(estado, self.dizer)
        falta = {nome for nome, r in estado.items() if r == "ausente"}

        def etapa(nome, *comandos):
            if nome in falta:
                self.dizer(f"- {nome}")
                for comando in comandos:
                    self.mudar(*comando)

        etapa("orçamento", [
            "gcloud", "billing", "budgets", "create", f"--billing-account={self.faturamento}",
            f"--billing-project={self.projeto}", f"--display-name={self.projeto}",
            f"--budget-amount={self.orcamento}{self.moeda}", f"--filter-projects=projects/{self.numero}",
            "--calendar-period=month", "--credit-types-treatment=exclude-all-credits",
            *[f"--threshold-rule=percent={x}" for x in LIMIARES]])
        if "cota diária" in falta:
            # Camada extra de proteção: se o Google recusar, a carga segue e a tela mostra o aviso.
            try:
                etapa("cota diária", [
                    "gcloud", "quotas", "preferences", "create", p, "--service=bigquery.googleapis.com",
                    f"--quota-id={COTA_ID}", f"--preferred-value={self.esperar_cota()}",
                    f"--preference-id={COTA_PREFERENCIA}", f"--email={self.usuario}",
                    "--allow-high-percentage-quota-decrease"])
            except Parar as erro:
                self.sem_cota = True
                self.dizer(f"  cota não aplicada: {erro}")
        if "armazenamento" in falta:
            with tempfile.NamedTemporaryFile("w", suffix=".json") as f:
                json.dump({"rule": CICLO}, f)
                f.flush()
                etapa("armazenamento", [
                    "gcloud", "storage", "buckets", "create", f"gs://{self.balde}", p, f"--location={REGIAO}",
                    "--uniform-bucket-level-access", "--public-access-prevention", f"--lifecycle-file={f.name}"])
        etapa("conta de serviço", ["gcloud", "iam", "service-accounts", "create", CONTA, p,
                                   "--display-name=HMAL carga de dados"])
        etapa("acesso ao armazenamento", *[
            ["gcloud", "storage", "buckets", "add-iam-policy-binding", f"gs://{self.balde}",
             f"--member={self.sa}", f"--role={papel}"] for papel in self.papeis_balde()])
        etapa("acesso ao projeto", ["gcloud", "projects", "add-iam-policy-binding", self.projeto, "--condition=None",
                                    f"--member={self.sa}", "--role=roles/bigquery.jobUser"])
        etapa("papel restrito", ["gcloud", "iam", "roles", "create", PAPEL, p, "--title=HMAL carga definitiva",
                                 f"--permissions={','.join(PERMISSOES)}", "--stage=GA"])
        if "conjunto definitivo" in falta:
            self.dizer("- conjunto definitivo")
            self.sql(f"CREATE SCHEMA IF NOT EXISTS `{self.projeto}.{DEFINITIVO}` OPTIONS (location='{REGIAO}', "
                     "description='Dados de terceiros sob CC BY 4.0. Não misturar com fontes de uso não comercial.')")
        if "conjunto temporário" in falta:
            self.dizer("- conjunto temporário")
            self.sql(f"CREATE SCHEMA IF NOT EXISTS `{self.projeto}.{TEMPORARIO}` OPTIONS (location='{REGIAO}', "
                     "default_table_expiration_days=1, description='Carga em andamento; apaga em 1 dia.'); "
                     f"GRANT `roles/bigquery.dataEditor` ON SCHEMA `{self.projeto}.{TEMPORARIO}` TO '{self.sa}'")
        for t in TABELAS:
            if f"tabela {t}" in falta:
                self.dizer(f"- tabela {t}")
                corpo = ", ".join(f"{n} {tp}{' NOT NULL' if ob else ''}" for n, tp, ob in colunas(t))
                self.sql(f"CREATE TABLE IF NOT EXISTS `{self.projeto}.{DEFINITIVO}.{t}` ({corpo})")
                self.mudar("bq", "--headless", f"--project_id={self.projeto}", "add-iam-policy-binding", "--table",
                           f"--member={self.sa}", f"--role={self.papel}", f"{DEFINITIVO}.{t}")
        if "acesso do GitHub" in falta:
            self.dizer("- acesso do GitHub")
            local = ["--location=global", p]
            if self.gcloud("iam", "workload-identity-pools", "describe", POOL, *local) is None:
                self.mudar("gcloud", "iam", "workload-identity-pools", "create", POOL, *local,
                           "--display-name=GitHub HMAL")
            self.mudar("gcloud", "iam", "workload-identity-pools", "providers", "create-oidc", PROVEDOR, *local,
                       f"--workload-identity-pool={POOL}", f"--issuer-uri={EMISSOR}",
                       "--attribute-mapping=" + ",".join(f"{k}={v}" for k, v in MAPA.items()),
                       f"--attribute-condition={CONDICAO}")
        etapa("vínculo com o GitHub", [
            "gcloud", "iam", "service-accounts", "add-iam-policy-binding", self.email, p,
            "--role=roles/iam.workloadIdentityUser", f"--member={self.principal()}"])


def relatar(estado, dizer):
    for nome, r in estado.items():
        if isinstance(r, list):
            dizer(f"  DIVERGENTE     {nome}")
            for x in r:
                dizer(f"                 {x}")
        elif isinstance(r, Ressalva):
            dizer(f"  RESSALVA       {nome}: {r}")
        else:
            dizer(f"  {r:<13}  {nome}")


def exigir_compativel(estado, dizer):
    if any(isinstance(r, list) for r in estado.values()):
        relatar(estado, dizer)
        raise Parar("há recurso existente diferente do esperado. Nenhum recurso foi criado ou alterado além das APIs.")


def concluido(estado):
    return all(r == "ok" or isinstance(r, Ressalva) for r in estado.values())


def situacao_cota(estado):
    r = (estado or {}).get("cota diária", "ausente")
    if r == "ok":
        return f"APLICADA e confirmada pelo Google: {COTA_GIB} GiB de consultas por dia (limite aproximado)"
    if isinstance(r, Ressalva):
        return str(r)
    return f"AINDA NÃO APLICADA: será pedida ao Google agora ({COTA_GIB} GiB por dia, limite aproximado)"


def principal(nuvem, somente_conferir=False, perguntar=input):
    dizer = nuvem.dizer
    dizer("Conferindo o que já existe (só leitura)...")
    nuvem.preparar()
    estado = None
    if nuvem.existe_projeto():
        estado = nuvem.conferir()
        exigir_compativel(estado, dizer)
        relatar(estado, dizer)
    completo = estado is not None and concluido(estado)
    dizer(f"""
Conta Google:   {nuvem.usuario}
Faturamento:    {nuvem.nome_faturamento} (final {nuvem.faturamento[-4:]}, {nuvem.moeda})
Projeto:        {nuvem.projeto} ({'existe' if estado else 'será criado'})
Região:         {REGIAO}
Armazenamento:  gs://{nuvem.balde}, privado; arquivos intermediários somem em 30 dias
Tabelas:        {DEFINITIVO} (definitivas) e {TEMPORARIO} (somem em 1 dia)
Orçamento:      {nuvem.orcamento} {nuvem.moeda} por mês, sem descontar créditos (avisa, não bloqueia)
Cota diária:    {situacao_cota(estado)}
Conta de carga: lê e insere nas tabelas definitivas; não as apaga, mas pode alterar linhas
GitHub:         só o workflow sprint1-carga.yml, na main, sem chave
""")
    if somente_conferir:
        dizer("Modo de conferência: nada foi alterado.")
        return completo
    if not completo:
        dizer("O script não vê o saldo: confira se o faturamento acima é o que tem o crédito.")
        if perguntar('Digite "sim" para criar o que falta: ').strip() != "sim":
            dizer("Nada foi criado.")
            return False
        if estado is None:
            nuvem.criar_projeto()
            estado = dict.fromkeys(nuvem.itens(), "ausente")
        nuvem.completar(estado)
        dizer("\nConferindo o resultado...")
        for tentativa in range(6):
            estado = nuvem.conferir()
            if concluido(estado) and not isinstance(estado["cota diária"], Pendente):
                break
            if tentativa < 5:
                nuvem.dormir(20)
        relatar(estado, dizer)
        if not concluido(estado):
            raise Parar("a conferência final encontrou diferenças. Copie esta tela e envie.")
    ressalvas = [f"- {n}: {r}" for n, r in estado.items() if isinstance(r, Ressalva)]
    if ressalvas:
        dizer("\nPRONTO, COM CONFERÊNCIA PARCIAL:\n" + "\n".join(ressalvas))
    else:
        dizer("\nPRONTO. Todos os itens foram conferidos, inclusive a cota diária.")
    dizer(f"Copie as duas linhas abaixo (não são segredo):\nPROJETO={nuvem.projeto}\nNUMERO={nuvem.numero}")
    return True


def main():
    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    a.add_argument("--projeto-com-credito", required=True)
    a.add_argument("--projeto", default="hmal-dados-piloto")
    a.add_argument("--orcamento", type=int)
    a.add_argument("--somente-conferir", action="store_true")
    o = a.parse_args()
    try:
        principal(Nuvem(o.projeto, o.projeto_com_credito, o.orcamento), o.somente_conferir)
    except Parar as erro:
        sys.exit(f"\nPAROU: {erro}")


if __name__ == "__main__":
    main()
