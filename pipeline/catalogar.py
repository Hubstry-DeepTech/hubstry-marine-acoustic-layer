"""Transforma o pacote BioDCASE 2026 em tabelas (NDJSON), lendo o zip sem extrair.

Uso: python pipeline/catalogar.py base.zip saida/ --gcs-uri gs://... --commit SHA --sha256 HASH

Só cataloga: não aplica filtro nem detector. Qualquer inconsistência interrompe a carga.
"""

import argparse
import csv
import hashlib
import io
import json
import struct
import zipfile
from datetime import datetime, timezone
from pathlib import Path

FONTE_ID = "biodcase-2026-task2"
PACOTE_ID = "biodcase-2026-task2-v2"
VERSAO_SPLIT = "biodcase-2026-v2-original"
URL = "https://zenodo.org/records/18832958/files/2026_BioDCASE_development_set.zip"
MD5_ORIGEM = "1105fa1f707fe9f270ccc3ad05ddb7d0"
PAPEIS = {"train": "ajuste", "validation": "teste"}
FORMATOS = {1: "inteiro", 3: "ponto flutuante", 65534: "extensível"}


def cabecalho(dados):
    """Lê o cabeçalho WAV; devolve formato, bits, canais, taxa e duração."""
    if dados[:4] != b"RIFF" or dados[8:12] != b"WAVE":
        raise ValueError("não é WAV")
    pos, fmt = 12, None
    while pos + 8 <= len(dados):
        nome, tamanho = dados[pos:pos + 4], struct.unpack_from("<I", dados, pos + 4)[0]
        pos += 8
        if nome == b"fmt ":
            fmt = struct.unpack_from("<HHIIHH", dados, pos)
        elif nome == b"data":
            if fmt is None or not fmt[2] or not fmt[3]:
                raise ValueError("formato ausente")
            if pos + tamanho > len(dados):
                raise ValueError("áudio cortado")
            return FORMATOS.get(fmt[0], str(fmt[0])), fmt[5], fmt[1], fmt[2], tamanho / fmt[3]
        pos += tamanho + tamanho % 2
    raise ValueError("sem bloco de áudio")


def instante(texto):
    t = datetime.fromisoformat(texto)
    return (t.replace(tzinfo=timezone.utc) if t.tzinfo is None else t).astimezone(timezone.utc).isoformat()


def catalogar(zip_path, gcs_uri, commit, sha256_pacote, agora=None):
    agora = agora or datetime.now(timezone.utc).isoformat()
    gravacoes, anotacoes = {}, []
    with zipfile.ZipFile(zip_path) as base:
        nomes = [n for n in base.namelist() if not n.endswith("/")]
        for nome in sorted(nomes):
            p = nome.split("/")
            if not (nome.lower().endswith(".wav") and "audio" in p):
                continue
            i = p.index("audio")
            parte, conjunto = p[i - 1], p[i + 1]
            if parte not in PAPEIS:
                raise ValueError(f"parte desconhecida: {parte}")
            dados = base.read(nome)
            try:
                formato, bits, canais, taxa, duracao = cabecalho(dados)
            except (ValueError, struct.error) as erro:
                raise ValueError(f"{nome}: {erro}") from erro
            gid = f"{PACOTE_ID}/{parte}/{conjunto}/{p[-1]}"
            if gid in gravacoes:
                raise ValueError(f"gravação repetida: {gid}")
            gravacoes[gid] = {
                "gravacao_id": gid, "pacote_id": PACOTE_ID, "fonte_id": FONTE_ID, "parte_origem": parte,
                "conjunto": conjunto, "arquivo": p[-1], "caminho_no_pacote": nome,
                "sha256": hashlib.sha256(dados).hexdigest(), "bytes": len(dados), "taxa_hz": taxa, "bits": bits,
                "formato": formato, "canais": canais, "duracao_s": duracao, "uso_comercial_permitido": True,
            }
        for nome in sorted(nomes):
            p = nome.split("/")
            if not (nome.lower().endswith(".csv") and "annotations" in p):
                continue
            parte = p[p.index("annotations") - 1]
            dados = base.read(nome)
            resumo = hashlib.sha256(dados).hexdigest()
            for n, linha in enumerate(csv.DictReader(io.StringIO(dados.decode("utf-8-sig"))), start=2):
                gid = f"{PACOTE_ID}/{parte}/{linha['dataset']}/{linha['filename']}"
                if gid not in gravacoes:
                    raise ValueError(f"{nome}, linha {n}: gravação inexistente")
                inicio, fim = instante(linha["start_datetime"]), instante(linha["end_datetime"])
                if datetime.fromisoformat(fim) <= datetime.fromisoformat(inicio):
                    raise ValueError(f"{nome}, linha {n}: fim não é posterior ao início")
                anotacoes.append({
                    "anotacao_id": f"{PACOTE_ID}/{parte}/{p[-1]}#{n}", "gravacao_id": gid,
                    "rotulo": linha["annotation"], "anotador": linha["annotator"] or None,
                    "freq_min_hz": float(linha["low_frequency"]), "freq_max_hz": float(linha["high_frequency"]),
                    "inicio": inicio, "fim": fim, "arquivo_anotacao": nome, "arquivo_anotacao_sha256": resumo,
                    "origem_anotacao": "especialistas, distribuída no pacote",
                })
    manifesto = "".join(f"{g['sha256']}  {g['caminho_no_pacote']}\n" for g in gravacoes.values())
    resumo_manifesto = hashlib.sha256(manifesto.encode()).hexdigest()
    tabelas = {
        "fontes": [{
            "fonte_id": FONTE_ID, "titulo": "2026 BioDCASE Task 2: Development set",
            "autores": "Jean-Labadye, L.; Parcerisas, C.; Miller, B.; Cazau, D. e outros",
            "doi": "10.5281/zenodo.18832958", "versao": "v2", "licenca": "CC BY 4.0",
            "licenca_url": "https://creativecommons.org/licenses/by/4.0/", "uso_comercial_permitido": True,
            "origem_primaria": "AcousticTrends BlueFinLibrary (Miller et al., 2021)",
            "citacao": "Jean-Labadye, L. et al. (2026). 2026 BioDCASE Task 2: Development set, v2. Zenodo. "
                       "https://doi.org/10.5281/zenodo.18832958",
            "modificacoes": "nenhuma", "registrado_em": agora,
        }],
        "pacotes": [{
            "pacote_id": PACOTE_ID, "fonte_id": FONTE_ID, "arquivo": URL.rsplit("/", 1)[1], "url": URL,
            "bytes": Path(zip_path).stat().st_size, "md5_origem": MD5_ORIGEM, "sha256_snapshot": sha256_pacote,
            "gcs_uri": gcs_uri, "baixado_em": agora, "commit_sha": commit,
        }],
        "gravacoes": list(gravacoes.values()),
        "anotacoes": anotacoes,
        "splits": [{
            "split_id": f"{VERSAO_SPLIT}/{g['parte_origem']}", "versao_split": VERSAO_SPLIT, "gravacao_id": gid,
            "papel": PAPEIS[g["parte_origem"]], "congelado_em": agora, "manifesto_sha256": resumo_manifesto,
        } for gid, g in gravacoes.items()],
    }
    return tabelas, manifesto


def main():
    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    a.add_argument("zip")
    a.add_argument("saida")
    a.add_argument("--gcs-uri", required=True)
    a.add_argument("--commit", required=True)
    a.add_argument("--sha256", required=True)
    a.add_argument("--esperado-gravacoes", type=int, required=True)
    a.add_argument("--esperado-anotacoes", type=int, required=True)
    o = a.parse_args()
    tabelas, manifesto = catalogar(o.zip, o.gcs_uri, o.commit, o.sha256)
    obtido = len(tabelas["gravacoes"]), len(tabelas["anotacoes"])
    if obtido != (o.esperado_gravacoes, o.esperado_anotacoes):
        raise SystemExit(f"::error::Contagem inesperada: {obtido[0]} gravações e {obtido[1]} anotações")
    saida = Path(o.saida)
    saida.mkdir(parents=True, exist_ok=True)
    for nome, linhas in tabelas.items():
        with open(saida / f"{nome}.ndjson", "w", encoding="utf-8") as f:
            f.writelines(json.dumps(linha, ensure_ascii=False) + "\n" for linha in linhas)
        print(f"{nome}: {len(linhas)}")
    (saida / "SHA256SUMS").write_text(manifesto, encoding="utf-8")


if __name__ == "__main__":
    main()
