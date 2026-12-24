"""Testes da configuração do Google Cloud contra uma nuvem falsa com estado (nenhum recurso real é usado)."""

import copy
import importlib.util
import json
import re
from pathlib import Path

import pytest

_spec = importlib.util.spec_from_file_location(
    "configurar_gcp", Path(__file__).resolve().parents[1] / "pipeline" / "configurar_gcp.py")
cfg = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cfg)

P, FAT = "hmal-dados-piloto", "0X0X0X-0X0X0X-0X0XZZ"
MUDANCAS = ("create", "link", "enable", "add-iam-policy-binding", "create-oidc", "query")


# Leituras e mudanças que só respondem depois de ligar as APIs do projeto.
COM_API = ("budgets", "quotas", "buckets", "iam service-accounts", "iam workload", "iam roles", "bq ")


class Queda(Exception):
    """Simula a sessão do Cloud Shell caindo no meio."""


class NuvemFalsa:
    """Interpreta os mesmos comandos do script e guarda o resultado no formato das APIs."""

    def __init__(self):
        self.r, self.mudancas, self.cair_em, self.negar = {}, [], None, None

    def __call__(self, c):
        texto = " ".join(c)
        if self.negar and self.negar in texto:
            return 1, "", "PERMISSION_DENIED: caller does not have permission"
        if ("projeto" in self.r and "services enable" not in texto and not self.r.get("apis")
                and any(x in texto for x in COM_API)):
            return 1, "", "PERMISSION_DENIED: X API has not been used in project 42 before or it is disabled."
        if any(x in MUDANCAS for x in c):
            if self.cair_em is not None and len(self.mudancas) == self.cair_em:
                raise Queda
            self.mudancas.append(texto)
            self.mudar(c)
            return 0, "", ""
        r = self.ler(c, texto)
        return (1, "", "NOT_FOUND: recurso") if r is None else (0, r if isinstance(r, str) else json.dumps(r), "")

    @staticmethod
    def op(c, nome, todos=False):
        v = [x.split("=", 1)[1] for x in c if x.startswith(f"--{nome}=")]
        return v if todos else (v[0] if v else None)

    def ler(self, c, t):
        r = self.r
        if "get-value account" in t:
            return "fundador@hubstry.dev\n"
        if "billing projects describe" in t:
            alvo = c[4]
            if alvo == "origem":
                return {"billingAccountName": f"billingAccounts/{FAT}"}
            return {"billingAccountName": r["faturamento"]} if "faturamento" in r else {}
        if "billing accounts describe" in t:
            return {"open": True, "displayName": "Conta", "currencyCode": "USD"}
        if "projects list" in t:
            return [r["projeto"]] if "projeto" in r else []
        if "get-ancestors-iam-policy" in t:
            return r.get("ancestrais", [{"type": "project", "policy": {}}])
        if "projects get-iam-policy" in t:
            return r["pol_projeto"]
        if "budgets list" in t:
            return r.get("orcamentos", [])
        if "quotas info describe" in t:
            return {"metricUnit": r.get("unidade", "MiBy")}
        if "quotas preferences describe" in t:
            return r.get("cota")
        if "buckets describe" in t:
            return r.get("balde")
        if "buckets get-iam-policy" in t:
            return r.get("pol_balde")
        if "keys list" in t:
            return r.get("chaves", [])
        if "service-accounts describe" in t:
            return r.get("conta")
        if "service-accounts get-iam-policy" in t:
            return r.get("pol_conta")
        if "providers list" in t:
            return r.get("provedores", [])
        if "workload-identity-pools describe" in t:
            return r.get("pool")
        if "roles describe" in t:
            return r.get("papel")
        if c[0] == "bq" and "--schema" in c:
            return r.get(("esquema", c[-1]))
        if c[0] == "bq" and "get-iam-policy" in c:
            return r.get(("pol", c[-1]), {})
        if c[0] == "bq" and "show" in c:
            return r.get(("conjunto", c[-1]))
        raise AssertionError(t)

    def ligar(self, chave, c):
        self.r.setdefault(chave, {}).setdefault("bindings", []).append(
            {"role": self.op(c, "role"), "members": [self.op(c, "member")]})

    def mudar(self, c):
        r, t = self.r, " ".join(c)
        if "projects create" in t:
            r["projeto"] = {"projectId": P, "projectNumber": "42", "lifecycleState": "ACTIVE",
                            "labels": dict([self.op(c, "labels").split("=")])}
            r["pol_projeto"] = {"bindings": [{"role": "roles/owner", "members": ["user:fundador@hubstry.dev"]}]}
        elif "projects link" in t:
            r["faturamento"] = f"billingAccounts/{self.op(c, 'billing-account')}"
        elif "services enable" in t:
            r["apis"] = True
        elif "budgets create" in t:
            r.setdefault("orcamentos", []).append({
                "displayName": self.op(c, "display-name"),
                "amount": {"specifiedAmount": {"units": re.sub(r"\D", "", self.op(c, "budget-amount")),
                                               "currencyCode": "USD"}},
                "budgetFilter": {"projects": [self.op(c, "filter-projects")], "calendarPeriod": "MONTH",
                                 "creditTypesTreatment": "EXCLUDE_ALL_CREDITS"},
                "thresholdRules": [{"thresholdPercent": float(x.split("=")[1]), "spendBasis": "CURRENT_SPEND"}
                                   for x in self.op(c, "threshold-rule", todos=True)], "notificationsRule": {}})
        elif "preferences create" in t:
            r["cota"] = {"quotaId": self.op(c, "quota-id"), "service": self.op(c, "service"),
                         "quotaConfig": {"preferredValue": self.op(c, "preferred-value"),
                                         "grantedValue": r.get("concede", self.op(c, "preferred-value"))}}
        elif "buckets create" in t:
            regra = json.loads(Path(self.op(c, "lifecycle-file")).read_text())
            r["balde"] = {"projectNumber": "42", "location": self.op(c, "location").upper(), "lifecycle": regra,
                          "iamConfiguration": {"uniformBucketLevelAccess": {"enabled": True},
                                               "publicAccessPrevention": "enforced"}}
            r["pol_balde"] = {"bindings": [{"role": "roles/storage.legacyBucketOwner",
                                            "members": [f"projectOwner:{P}"]}]}
        elif "buckets add-iam-policy-binding" in t:
            self.ligar("pol_balde", c)
        elif "service-accounts create" in t:
            r["conta"], r["pol_conta"] = {"email": "x"}, {}
        elif "service-accounts add-iam-policy-binding" in t:
            self.ligar("pol_conta", c)
        elif "projects add-iam-policy-binding" in t:
            self.ligar("pol_projeto", c)
        elif "roles create" in t:
            r["papel"] = {"includedPermissions": self.op(c, "permissions").split(",")}
        elif "create-oidc" in c:
            r["provedores"] = [{"name": f"x/providers/{c[c.index('create-oidc') + 1]}", "state": "ACTIVE",
                                "attributeCondition": self.op(c, "attribute-condition"),
                                "attributeMapping": dict(x.split("=") for x in
                                                         self.op(c, "attribute-mapping").split(",")),
                                "oidc": {"issuerUri": self.op(c, "issuer-uri")}}]
        elif "workload-identity-pools create" in t:
            r["pool"] = {"state": "ACTIVE"}
        elif c[0] == "bq" and "query" in c:
            self.sql(c[-1])
        elif c[0] == "bq":
            self.ligar(("pol", c[-1]), c)
        else:
            raise AssertionError(t)

    def sql(self, q):
        m = re.match(r"CREATE SCHEMA IF NOT EXISTS `[^.]+\.(\w+)`", q)
        if m:
            d = self.r.setdefault(("conjunto", m[1]), {"location": "us-central1", "access": [
                {"role": "OWNER", "specialGroup": "projectOwners"}]})
            if "expiration_days=1" in q:
                d["defaultTableExpirationMs"] = "86400000"
            if "GRANT" in q:
                d["access"].append({"role": "WRITER", "userByEmail": f"hmal-carga@{P}.iam.gserviceaccount.com"})
            return
        m = re.match(r"CREATE TABLE IF NOT EXISTS `[^.]+\.(\w+\.\w+)` \((.*)\)$", q)
        colunas = [x.split(" ", 2) for x in m[2].split(", ")]
        self.r[("esquema", m[1])] = [
            {"name": x[0], "type": cfg.TIPOS_API.get(x[1], x[1]), "mode": "REQUIRED" if len(x) > 2 else "NULLABLE"}
            for x in colunas]


def rodar(falsa, resposta="sim", **k):
    linhas = []
    n = cfg.Nuvem(P, k.pop("origem", "origem"), rodar=falsa, dormir=lambda _: None, dizer=linhas.append)
    ok = cfg.principal(n, perguntar=lambda _: resposta, **k)
    return ok, "\n".join(linhas)


@pytest.fixture
def pronta():
    f = NuvemFalsa()
    rodar(f)
    f.mudancas.clear()
    return f


def test_cria_tudo_e_confere():
    f = NuvemFalsa()
    ok, tela = rodar(f)
    assert ok and "PROJETO=hmal-dados-piloto\nNUMERO=42" in tela and "ausente" not in tela
    ordem = [next(i for i, m in enumerate(f.mudancas) if x in m) for x in
             ("projects link", "budgets create", "preferences create", "buckets create")]
    assert ordem == sorted(ordem), "os controles de gasto vêm antes do armazenamento"
    assert "AINDA NÃO APLICADA" in tela and "Todos os itens foram conferidos, inclusive a cota diária" in tela
    assert "--preferred-value=10240" in next(m for m in f.mudancas if "preferences create" in m)
    assert not any("dataEditor" in m and cfg.DEFINITIVO in m for m in f.mudancas)


def test_repetir_nao_altera_nada(pronta):
    antes = copy.deepcopy(pronta.r)
    ok, tela = rodar(pronta, resposta="não deveria perguntar")
    assert ok and "NUMERO=42" in tela and "APLICADA e confirmada pelo Google: 10 GiB" in tela and not pronta.mudancas and pronta.r == antes


def test_recusa_e_modo_de_conferencia_nao_alteram():
    for k in ({"resposta": "nao"}, {"somente_conferir": True}):
        f = NuvemFalsa()
        ok, _ = rodar(f, **k)
        assert not ok and not f.mudancas


def test_retoma_depois_de_queda_em_qualquer_passo(pronta):
    completa = NuvemFalsa()
    rodar(completa)
    for passo in range(len(completa.mudancas)):
        f = NuvemFalsa()
        f.cair_em = passo
        with pytest.raises(Queda):
            rodar(f)
        f.cair_em = None
        ok, _ = rodar(f)
        assert ok, passo
        assert len(f.r["orcamentos"]) == 1 and len(f.r["provedores"]) == 1


def _vinculo(papel, membro):
    return {"role": papel, "members": [membro]}


SA = f"serviceAccount:hmal-carga@{P}.iam.gserviceaccount.com"
INCOMPATIVEIS = {
    "projeto de outra finalidade": lambda r: r["projeto"].update(labels={}),
    "outro faturamento": lambda r: r.update(faturamento="billingAccounts/OUTRA"),
    "orçamento maior": lambda r: r["orcamentos"][0]["amount"]["specifiedAmount"].update(units="2500"),
    "orçamento em outra moeda": lambda r: r["orcamentos"][0]["amount"]["specifiedAmount"].update(currencyCode="BRL"),
    "orçamento desconta créditos": lambda r: r["orcamentos"][0]["budgetFilter"].update(
        creditTypesTreatment="INCLUDE_ALL_CREDITS"),
    "orçamento de outro projeto": lambda r: r["orcamentos"][0]["budgetFilter"].update(projects=["projects/7"]),
    "orçamento sem avisos": lambda r: r["orcamentos"][0]["notificationsRule"].update(
        disableDefaultIamRecipients=True),
    "orçamento sem limiares": lambda r: r["orcamentos"][0].pop("thresholdRules"),
    "cota maior": lambda r: r["cota"]["quotaConfig"].update(preferredValue="999999"),
    "balde em outra região": lambda r: r["balde"].update(location="EU"),
    "balde de outro dono": lambda r: r["balde"].update(projectNumber="7"),
    "balde sem bloqueio público": lambda r: r["balde"]["iamConfiguration"].update(publicAccessPrevention="inherited"),
    "balde sem retenção": lambda r: r["balde"].pop("lifecycle"),
    "balde público": lambda r: r["pol_balde"]["bindings"].append(_vinculo("roles/storage.objectViewer", "allUsers")),
    "carga pode apagar arquivos": lambda r: r["pol_balde"]["bindings"].append(
        _vinculo("roles/storage.objectAdmin", SA)),
    "carga é dona do projeto": lambda r: r["pol_projeto"]["bindings"].append(_vinculo("roles/owner", SA)),
    "permissão herdada": lambda r: r.update(ancestrais=[
        {"type": "organization", "policy": {"bindings": [_vinculo("roles/editor", SA)]}}]),
    "chave permanente": lambda r: r.update(chaves=[{"name": "k"}]),
    "outro repositório entra": lambda r: r["pol_conta"]["bindings"].append(
        _vinculo("roles/iam.workloadIdentityUser", "principalSet://outro")),
    "outra pessoa assume a conta": lambda r: r["pol_conta"]["bindings"].append(
        _vinculo("roles/iam.serviceAccountTokenCreator", "user:x@y.z")),
    "condição mais aberta": lambda r: r["provedores"][0].update(attributeCondition="true"),
    "segundo provedor": lambda r: r["provedores"].append(dict(r["provedores"][0], name="x/providers/outro")),
    "papel com exclusão": lambda r: r["papel"]["includedPermissions"].append("bigquery.tables.delete"),
    "carga edita o conjunto definitivo": lambda r: r[("conjunto", "hmal_cc_by")]["access"].append(
        {"role": "WRITER", "userByEmail": SA.split(":")[1]}),
    "temporário sem validade": lambda r: r[("conjunto", "hmal_tmp")].pop("defaultTableExpirationMs"),
    "coluna a mais": lambda r: r[("esquema", "hmal_cc_by.fontes")].append({"name": "x", "type": "STRING"}),
}


@pytest.mark.parametrize("caso", INCOMPATIVEIS)
def test_configuracao_incompativel_para_sem_alterar(pronta, caso):
    INCOMPATIVEIS[caso](pronta.r)
    with pytest.raises(cfg.Parar):
        rodar(pronta)
    assert not pronta.mudancas


def test_leitura_negada_nao_vira_ausencia(pronta):
    pronta.negar = "buckets describe"
    with pytest.raises(cfg.Parar, match="acesso recusado"):
        rodar(pronta)
    assert not pronta.mudancas


def test_api_desligada_nao_vira_ausencia(pronta):
    """Recurso escondido pela API desligada é conferido depois de ligá-la, antes de criar qualquer coisa."""
    pronta.r["apis"] = False
    pronta.r["balde"]["location"] = "EU"
    linhas = []
    n = cfg.Nuvem(P, "origem", rodar=pronta, dormir=lambda _: None, dizer=linhas.append)
    assert not cfg.principal(n, perguntar=lambda _: "nao")
    assert "API desligada  armazenamento" in "\n".join(linhas) and not pronta.mudancas
    with pytest.raises(cfg.Parar, match="diferente do esperado"):
        rodar(pronta)
    assert len(pronta.mudancas) == 1 and "services enable" in pronta.mudancas[0]


def test_cota_recusada_aparece_como_conferencia_parcial():
    f = NuvemFalsa()
    f.negar = "preferences create"
    ok, tela = rodar(f)
    assert ok and "CONFERÊNCIA PARCIAL" in tela and "cota diária: NÃO APLICADA" in tela
    assert "Todos os itens foram conferidos" not in tela


def test_cota_pedida_e_nao_concedida_nao_conta_como_aplicada():
    f = NuvemFalsa()
    f.r["concede"] = "209715200"
    ok, tela = rodar(f)
    assert ok and "CONFERÊNCIA PARCIAL" in tela and "PEDIDA, MAS NÃO CONFIRMADA" in tela and "209715200" in tela
    f.mudancas.clear()
    ok, tela = rodar(f)
    assert ok and "PEDIDA, MAS NÃO CONFIRMADA" in tela and not f.mudancas
    f.r["cota"]["quotaConfig"]["grantedValue"] = "10240"
    ok, tela = rodar(f)
    assert ok and "Todos os itens foram conferidos, inclusive a cota diária" in tela and not f.mudancas


def test_permissoes_herdadas_ilegiveis_aparecem_como_conferencia_parcial(pronta):
    pronta.negar = "get-ancestors-iam-policy"
    ok, tela = rodar(pronta)
    assert ok and "CONFERÊNCIA PARCIAL" in tela and "permissões herdadas: não conferidas" in tela


@pytest.mark.parametrize("erro,tipo", [
    ("ERROR: PERMISSION_DENIED: Cloud IAM API has not been used in project 1 before", cfg.ApiDesligada),
    ("ERROR: PERMISSION_DENIED: Permission denied (or it may not exist)", cfg.Parar),
    ("ERROR: tempo esgotado", cfg.Parar),
    ("ERROR: gs://x not found: 404.", None), ("BigQuery error: Not found: Dataset x", None),
])
def test_diferencia_as_respostas_do_google(erro, tipo):
    n = cfg.Nuvem(P, "origem", rodar=lambda _: (1, "", erro))
    if tipo is None:
        assert n.ler("x") is None
    else:
        with pytest.raises(tipo):
            n.ler("x")


def test_projeto_de_origem_e_protegido():
    with pytest.raises(cfg.Parar):
        rodar(NuvemFalsa(), origem=P)
