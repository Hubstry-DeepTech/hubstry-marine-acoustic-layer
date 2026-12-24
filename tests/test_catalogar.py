"""Testes do catalogador da base BioDCASE com um zip mínimo gerado em memória (nenhum dado real)."""

import hashlib
import importlib.util
import json
import struct
import sys
import zipfile
from pathlib import Path

import pytest

RAIZ_REPO = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("catalogar", RAIZ_REPO / "pipeline" / "catalogar.py")
catalogar = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(catalogar)

COLUNAS = "dataset,filename,annotation,annotator,low_frequency,high_frequency,start_datetime,end_datetime\n"
RAIZ = "2026_BioDCASE_development_set"
A = "2014-01-01T00-00-00_000.wav"
PADRAO = ("bma", "25.0", "28.0", "2014-01-01T00:00:00+00:00", "2014-01-01T00:00:01.5+00:00")


def wav(segundos=2, formato=3, bits=32, taxa=250, extra=b"", valor=b"\0", por_segundo=None):
    bloco = bits // 8
    dados = valor * (segundos * taxa * bloco)
    fmt = struct.pack("<HHIIHH", formato, 1, taxa, por_segundo or taxa * bloco, bloco, bits)
    corpo = b"WAVEfmt " + struct.pack("<I", 16) + fmt + extra + b"data" + struct.pack("<I", len(dados)) + dados
    return b"RIFF" + struct.pack("<I", len(corpo)) + corpo


def linha(*v, arquivo=A):
    r, baixa, alta, ini, fim = v or PADRAO
    return f"casey2014,{arquivo},{r},x,{baixa},{alta},{ini},{fim}\n"


def pacote(caminho, audio=None, linhas=None, teste=None, nome=A):
    with zipfile.ZipFile(caminho, "w") as z:
        z.writestr(f"{RAIZ}/train/audio/casey2014/{nome}", audio or wav())
        z.writestr(f"{RAIZ}/validation/audio/casey2017/{A}", teste or wav(3))
        z.writestr(f"{RAIZ}/train/annotations/casey2014.csv", COLUNAS + (linhas or linha()))
    return caminho


def registro(caminho, **troca):
    dados = Path(caminho).read_bytes()
    r = {"doi": catalogar.DOI, "metadata": {"title": "T", "creators": [{"name": "Autora"}],
                                            "license": {"id": "cc-by-4.0"}},
         "files": [{"key": catalogar.ARQUIVO, "size": len(dados),
                    "checksum": "md5:" + hashlib.md5(dados).hexdigest()}]}
    r.update(troca)
    return r


def rodar(caminho, reg=None):
    return catalogar.catalogar(caminho, reg or registro(caminho), "gs://b/z", "gs://b/e", "abc",
                               agora="2026-12-24T00:00:00+00:00")


def test_liga_anotacao_gravacao_pacote_e_split(tmp_path):
    z = pacote(tmp_path / "b.zip")
    t, manifesto, rel = rodar(z)
    g = {x["parte_origem"]: x for x in t["gravacoes"]}
    assert not rel["falhas"] and not rel["observacoes"]
    assert g["train"]["sha256"] == hashlib.sha256(wav()).hexdigest()
    assert (g["train"]["taxa_hz"], g["train"]["duracao_s"], g["validation"]["duracao_s"]) == (250, 2.0, 3.0)
    assert g["train"]["inicio"] == "2014-01-01T00:00:00+00:00"
    assert t["anotacoes"][0]["gravacao_id"] == g["train"]["gravacao_id"] != g["validation"]["gravacao_id"]
    assert {s["gravacao_id"]: s["papel"] for s in t["splits"]} == {
        g["train"]["gravacao_id"]: "ajuste", g["validation"]["gravacao_id"]: "teste"}
    assert {s["manifesto_sha256"] for s in t["splits"]} == {hashlib.sha256(manifesto.encode()).hexdigest()}
    assert rel["sha256_pacote"] == t["pacotes"][0]["sha256_snapshot"] == hashlib.sha256(z.read_bytes()).hexdigest()


def test_aceita_bloco_extra_e_outros_formatos(tmp_path):
    for audio in (wav(formato=1, bits=16), wav(bits=64), wav(extra=b"LIST" + struct.pack("<I", 5) + b"abcde\0")):
        t, _, rel = rodar(pacote(tmp_path / "b.zip", audio))
        assert not rel["falhas"] and t["gravacoes"][0]["duracao_s"] == 2.0


@pytest.mark.parametrize("audio", [b"xx", wav()[:-10], wav(0), wav(formato=7), wav(por_segundo=1)])
def test_wav_invalido_e_falha(tmp_path, audio):
    _, _, rel = rodar(pacote(tmp_path / "b.zip", audio))
    assert any(f.startswith("gravação inválida") for f in rel["falhas"])


def _troca(i, valor):
    v = list(PADRAO)
    v[i] = valor
    return linha(*v)


@pytest.mark.parametrize("linhas,motivo", [
    (linha(arquivo="falta.wav"), "anotação sem gravação"),
    (_troca(0, "golfinho"), "rótulo não previsto"),
    (_troca(1, "nan"), "frequência não finita ou negativa"),
    (_troca(1, "-1"), "frequência não finita ou negativa"),
    (_troca(1, "30"), "frequência mínima maior que a máxima"),
    (linha("bma", "125", "126", *PADRAO[3:]), "faixa inteira acima do limite de Nyquist"),
    (_troca(2, ""), "valor ilegível"),
    (_troca(3, "ontem"), "valor ilegível"),
    (_troca(4, "2014-01-01T00:00:00+00:00"), "fim não é posterior ao início"),
    (linha("bma", "25", "28", "2015-01-01T00:00:00+00:00", "2015-01-01T00:00:01+00:00"), "anotação fora da gravação"),
])
def test_anotacao_inconsistente_e_falha(tmp_path, linhas, motivo):
    assert motivo in rodar(pacote(tmp_path / "b.zip", linhas=linhas))[2]["falhas"]


def test_outro_fuso_e_convertido_para_utc(tmp_path):
    l = linha("bma", "25", "28", "2013-12-31T21:00:00-03:00", "2013-12-31T21:00:01-03:00")
    t, _, rel = rodar(pacote(tmp_path / "b.zip", linhas=l))
    assert not rel["falhas"] and t["anotacoes"][0]["inicio"] == "2014-01-01T00:00:00+00:00"


def test_sem_fuso_e_lido_como_utc_e_contado(tmp_path):
    l = linha("bma", "25", "28", "2014-01-01T00:00:00", "2014-01-01T00:00:01")
    t, _, rel = rodar(pacote(tmp_path / "b.zip", linhas=l))
    assert not rel["falhas"] and rel["observacoes"] == {"horário sem fuso, lido como UTC": 1}
    assert t["anotacoes"][0]["inicio"] == "2014-01-01T00:00:00+00:00"


def test_hora_local_disfarcada_de_utc_e_falha(tmp_path):
    l = linha("bma", "25", "28", "2013-12-31T21:00:00", "2013-12-31T21:00:01")
    assert "anotação fora da gravação" in rodar(pacote(tmp_path / "b.zip", linhas=l))[2]["falhas"]


def test_caixa_alem_do_espectro_e_mantida_e_contada(tmp_path):
    t, _, rel = rodar(pacote(tmp_path / "b.zip", linhas=_troca(2, "126")))
    assert not rel["falhas"] and rel["observacoes"] == {"frequência máxima acima do limite de Nyquist": 1}
    assert t["anotacoes"][0]["freq_max_hz"] == 126.0
    assert t["anotacoes"][0]["ressalva"] == "frequência máxima acima de Nyquist"


def test_repeticao_na_origem_e_observada_sem_apagar(tmp_path):
    t, _, rel = rodar(pacote(tmp_path / "b.zip", linhas=linha() * 2))
    assert rel["observacoes"] == {"anotação idêntica repetida na origem": 1} and len(t["anotacoes"]) == 2
    assert [a["ressalva"] for a in t["anotacoes"]] == [None, "repetida na origem"]


def test_mesmo_audio_no_ajuste_e_no_teste_e_falha(tmp_path):
    assert "áudio idêntico no ajuste e no teste" in rodar(pacote(tmp_path / "b.zip", teste=wav()))[2]["falhas"]


@pytest.mark.parametrize("troca", [
    {"doi": "10.5281/zenodo.1"}, {"files": []},
    {"metadata": {"title": "T", "creators": [], "license": {"id": "cc-by-nc-4.0"}}},
    {"metadata": {"title": "T", "creators": []}},
])
def test_registro_que_nao_comprova_a_fonte_reprova(tmp_path, troca):
    z = pacote(tmp_path / "b.zip")
    with pytest.raises(catalogar.Reprovado):
        rodar(z, registro(z, **troca))


def test_falha_nao_gera_arquivo_de_carga(tmp_path, monkeypatch):
    z = pacote(tmp_path / "b.zip", linhas=_troca(1, "-1"))
    (tmp_path / "r.json").write_text(json.dumps(registro(z)))
    sha = hashlib.sha256(z.read_bytes()).hexdigest()
    base = ["x", str(z), str(tmp_path / "r.json"), str(tmp_path / "saida"), "--gravacoes=2", "--anotacoes=1",
            f"--manifesto={rodar(z)[2]['sha256_manifesto']}"]
    for argumentos, motivo in ((f"--sha256={sha}", "bloqueantes"), ("--sha256=0", "difere")):
        monkeypatch.setattr(sys, "argv", base + [argumentos])
        with pytest.raises(SystemExit, match=motivo):
            catalogar.main()
    assert not (tmp_path / "saida").exists()


@pytest.fixture
def ensaio(tmp_path):
    pytest.importorskip("duckdb")
    sys.path.insert(0, str(RAIZ_REPO / "tests"))
    import ensaio_sql
    z = pacote(tmp_path / "b.zip")
    t, _, rel = rodar(z)
    for nome, linhas in t.items():
        (tmp_path / f"{nome}.ndjson").write_text("".join(json.dumps(x) + "\n" for x in linhas))
    return ensaio_sql, ensaio_sql.Ensaio(
        tmp_path, 2, 1, rel["sha256_pacote"], rel["md5_pacote"], rel["sha256_manifesto"])


def test_consultas_carregam_uma_vez_e_reconhecem_o_estado(ensaio):
    modulo, e = ensaio
    assert e.estado() == "vazio"
    e.carga()
    assert e.estado() == "completo"
    with pytest.raises(modulo.Recusada, match="já há dados"):
        e.carga()
    assert e.estado() == "completo"


@pytest.mark.parametrize("estrago", [
    "DELETE FROM {}.anotacoes", "INSERT INTO {0}.gravacoes SELECT * FROM {0}.gravacoes LIMIT 1",
    "UPDATE {}.gravacoes SET sha256 = 'x' WHERE parte_origem = 'train'", "UPDATE {}.anotacoes SET gravacao_id = 'x'",
    "UPDATE {}.pacotes SET sha256_snapshot = 'x'", "UPDATE {}.fontes SET licenca = 'CC BY-NC 4.0'",
    "UPDATE {}.gravacoes SET uso_comercial_permitido = false", "UPDATE {}.splits SET papel = 'ajuste'",
    "UPDATE {}.gravacoes SET sha256 = 'x'", "UPDATE {}.anotacoes SET rotulo = 'golfinho'",
    "UPDATE {}.anotacoes SET freq_min_hz = 200, freq_max_hz = 201", "UPDATE {}.anotacoes SET fim = inicio",
    "UPDATE {}.anotacoes SET freq_max_hz = 126", "UPDATE {}.splits SET manifesto_sha256 = 'x'", "DELETE FROM {}.splits WHERE papel = 'teste'",
])
def test_dado_estragado_nao_e_consolidado_nem_aceito(ensaio, estrago):
    modulo, e = ensaio
    e.con.execute("CREATE SCHEMA copia")
    for t in modulo.TABELAS:
        e.con.execute(f"CREATE TABLE copia.{t} AS SELECT * FROM hmal_tmp.{t}")
    e.con.execute(estrago.format("hmal_tmp"))
    with pytest.raises(modulo.Recusada):
        e.carga()
    assert e.estado() == "vazio"
    for t in modulo.TABELAS:
        e.con.execute(f"INSERT INTO hmal_cc_by.{t} SELECT * FROM copia.{t}")
    assert e.estado() == "completo"
    e.con.execute(estrago.format("hmal_cc_by"))
    assert e.estado() == "inconsistente"


def test_falha_dentro_da_transacao_desfaz_tudo(ensaio):
    modulo, e = ensaio
    e.con.execute("INSERT INTO hmal_cc_by.splits SELECT * FROM hmal_tmp.splits")
    with pytest.raises(modulo.Recusada, match="já há dados"):
        e.carga()
    assert e.con.execute("SELECT COUNT(*) FROM hmal_cc_by.gravacoes").fetchone()[0] == 0
