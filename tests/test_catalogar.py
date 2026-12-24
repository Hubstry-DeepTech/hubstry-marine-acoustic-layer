"""Testes do catalogador da base BioDCASE com um zip mínimo gerado em memória (nenhum dado real)."""

import hashlib
import importlib.util
import struct
import zipfile
from pathlib import Path

import pytest

_spec = importlib.util.spec_from_file_location(
    "catalogar", Path(__file__).resolve().parents[1] / "pipeline" / "catalogar.py")
catalogar = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(catalogar)

COLUNAS = "dataset,filename,annotation,annotator,low_frequency,high_frequency,start_datetime,end_datetime\n"
RAIZ = "2026_BioDCASE_development_set"


def wav(segundos=2, formato=3, bits=32, taxa=250, extra=b""):
    bloco = bits // 8
    dados = b"\0" * (segundos * taxa * bloco)
    fmt = struct.pack("<HHIIHH", formato, 1, taxa, taxa * bloco, bloco, bits)
    corpo = b"WAVEfmt " + struct.pack("<I", 16) + fmt + extra + b"data" + struct.pack("<I", len(dados)) + dados
    return b"RIFF" + struct.pack("<I", len(corpo)) + corpo


def pacote(caminho, audio=None, linha=None):
    linha = linha or "casey2014,a.wav,bma,x,25.0,28.0,2014-01-01T00:00:00+00:00,2014-01-01T00:00:01.5+00:00\n"
    with zipfile.ZipFile(caminho, "w") as z:
        z.writestr(f"{RAIZ}/train/audio/casey2014/a.wav", audio or wav())
        z.writestr(f"{RAIZ}/validation/audio/casey2017/a.wav", wav(3))
        z.writestr(f"{RAIZ}/train/annotations/casey2014.csv", COLUNAS + linha)
    return caminho


def rodar(caminho):
    return catalogar.catalogar(caminho, "gs://b/base.zip", "abc", "0" * 64, agora="2026-12-24T00:00:00+00:00")


def test_liga_anotacao_gravacao_pacote_e_split(tmp_path):
    tabelas, manifesto = rodar(pacote(tmp_path / "b.zip"))
    g = {x["parte_origem"]: x for x in tabelas["gravacoes"]}
    assert g["train"]["sha256"] == hashlib.sha256(wav()).hexdigest()
    assert (g["train"]["taxa_hz"], g["train"]["duracao_s"], g["validation"]["duracao_s"]) == (250, 2.0, 3.0)
    assert g["train"]["gravacao_id"] != g["validation"]["gravacao_id"]
    assert tabelas["anotacoes"][0]["gravacao_id"] == g["train"]["gravacao_id"]
    assert {s["gravacao_id"]: s["papel"] for s in tabelas["splits"]} == {
        g["train"]["gravacao_id"]: "ajuste", g["validation"]["gravacao_id"]: "teste"}
    assert {s["manifesto_sha256"] for s in tabelas["splits"]} == {hashlib.sha256(manifesto.encode()).hexdigest()}
    assert tabelas["gravacoes"][0]["pacote_id"] == tabelas["pacotes"][0]["pacote_id"]


def test_aceita_bloco_extra_e_outros_formatos(tmp_path):
    for audio in (wav(formato=1, bits=16), wav(bits=64), wav(extra=b"LIST" + struct.pack("<I", 5) + b"abcde\0")):
        tabelas, _ = rodar(pacote(tmp_path / "b.zip", audio))
        assert tabelas["gravacoes"][0]["duracao_s"] == 2.0


@pytest.mark.parametrize("audio", [b"xx", wav()[:-10]])
def test_audio_invalido_interrompe(tmp_path, audio):
    with pytest.raises(ValueError):
        rodar(pacote(tmp_path / "b.zip", audio))


@pytest.mark.parametrize("linha", [
    "casey2014,falta.wav,bma,x,25,28,2014-01-01T00:00:00,2014-01-01T00:00:01\n",
    "casey2014,a.wav,bma,x,25,28,2014-01-01T00:00:01,2014-01-01T00:00:01\n",
])
def test_anotacao_inconsistente_interrompe(tmp_path, linha):
    with pytest.raises(ValueError):
        rodar(pacote(tmp_path / "b.zip", linha=linha))
