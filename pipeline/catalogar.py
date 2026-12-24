"""Transforma o pacote BioDCASE 2026 em tabelas (NDJSON), lendo o zip sem extrair.

Só cataloga e confere: não aplica filtro nem detector. Falha bloqueante interrompe antes de qualquer envio.

Horários: o registro no Zenodo declara nomes de arquivo e anotações em "Zulu Time" (UTC) e descreve as anotações com fuso
explícito, mas os arquivos distribuídos não o trazem. Sem fuso, o horário é lido como UTC por essa declaração e contado no
relatório. A leitura é conferida pelos dados: toda anotação precisa cair dentro da gravação a que pertence.
"""

import argparse
import collections
import csv
import hashlib
import io
import json
import math
import struct
import zipfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

DOI = "10.5281/zenodo.18832958"
ARQUIVO = "2026_BioDCASE_development_set.zip"
FONTE_ID, PACOTE_ID = "biodcase-2026-task2", "biodcase-2026-task2-v2"
VERSAO_SPLIT = "biodcase-2026-v2-original"
URL = f"https://zenodo.org/records/18832958/files/{ARQUIVO}"
PAPEIS = {"train": "ajuste", "validation": "teste"}
ROTULOS = {"bma", "bmb", "bmz", "bmd", "bpd", "bp20", "bp20plus"}
FORMATOS = {1: "inteiro", 3: "ponto flutuante", 65534: "extensível"}
# Licenças cujo texto permite uso comercial. O valor gravado sai do registro da fonte, não do código.
USO_COMERCIAL = {"cc-by-4.0": ("CC BY 4.0", "https://creativecommons.org/licenses/by/4.0/")}
FOLGA = timedelta(seconds=1)


class Reprovado(Exception):
    """A base não atende às regras de carga."""


def resumos(caminho):
    md5, sha = hashlib.md5(usedforsecurity=False), hashlib.sha256()
    with open(caminho, "rb") as f:
        while bloco := f.read(1 << 20):
            md5.update(bloco)
            sha.update(bloco)
    return md5.hexdigest(), sha.hexdigest()


def conferir_registro(registro, md5, tamanho):
    """Comprova DOI, arquivo e licença no registro da fonte primária."""
    if registro.get("doi") != DOI:
        raise Reprovado(f"DOI diferente: {registro.get('doi')}")
    arquivos = {a.get("key"): a for a in registro.get("files", [])}
    a = arquivos.get(ARQUIVO)
    if a is None or a.get("checksum") != f"md5:{md5}" or a.get("size") != tamanho:
        raise Reprovado("o arquivo baixado não corresponde ao do registro")
    licenca = (registro.get("metadata", {}).get("license") or {}).get("id")
    if licenca not in USO_COMERCIAL:
        raise Reprovado(f"licença não reconhecida como de uso comercial: {licenca}")
    return USO_COMERCIAL[licenca]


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
            if fmt is None:
                raise ValueError("formato ausente")
            codigo, canais, taxa, por_segundo, bloco, bits = fmt
            if codigo not in FORMATOS or not canais or not taxa or bits not in (8, 16, 24, 32, 64):
                raise ValueError("formato inválido")
            if bloco != canais * bits // 8 or por_segundo != taxa * bloco:
                raise ValueError("cabeçalho incoerente")
            if not tamanho or tamanho % bloco:
                raise ValueError("áudio vazio ou incompleto")
            if pos + tamanho > len(dados):
                raise ValueError("áudio cortado")
            return FORMATOS[codigo], bits, canais, taxa, tamanho / por_segundo
        pos += tamanho + tamanho % 2
    raise ValueError("sem bloco de áudio")


def inicio_gravacao(arquivo):
    return datetime.strptime(arquivo[:-4], "%Y-%m-%dT%H-%M-%S_%f").replace(tzinfo=timezone.utc)


def instante(texto):
    """Devolve o horário em UTC e se o fuso veio escrito na origem."""
    t = datetime.fromisoformat(texto)
    if t.tzinfo is None:
        return t.replace(tzinfo=timezone.utc), False
    return t.astimezone(timezone.utc), True


def catalogar(zip_path, registro, gcs_uri, evidencia_uri, commit, agora=None):
    """Devolve (tabelas, manifesto, relatório). O relatório separa falhas bloqueantes de observações."""
    agora = agora or datetime.now(timezone.utc).isoformat()
    md5, sha256 = resumos(zip_path)
    tamanho = Path(zip_path).stat().st_size
    licenca, licenca_url = conferir_registro(registro, md5, tamanho)
    falhas, observacoes, exemplos = collections.Counter(), collections.Counter(), {}

    def anotar(onde, motivo, exemplo):
        onde[motivo] += 1
        exemplos.setdefault(motivo, exemplo)

    gravacoes, anotacoes = {}, []
    with zipfile.ZipFile(zip_path) as base:
        nomes = sorted(n for n in base.namelist() if not n.endswith("/"))
        if len(nomes) != len(set(nomes)):
            raise Reprovado("o pacote tem arquivos com o mesmo caminho")
        for nome in nomes:
            p = nome.split("/")
            if not (nome.lower().endswith(".wav") and "audio" in p):
                continue
            i = p.index("audio")
            parte, conjunto = p[i - 1], p[i + 1]
            gid = f"{PACOTE_ID}/{parte}/{conjunto}/{p[-1]}"
            dados = base.read(nome)
            try:
                formato, bits, canais, taxa, duracao = cabecalho(dados)
                comeco = inicio_gravacao(p[-1])
            except (ValueError, struct.error) as erro:
                anotar(falhas, f"gravação inválida: {erro}", nome)
                continue
            if parte not in PAPEIS:
                anotar(falhas, "parte desconhecida", nome)
                continue
            if gid in gravacoes:
                anotar(falhas, "identificador de gravação repetido", nome)
                continue
            gravacoes[gid] = {
                "gravacao_id": gid, "pacote_id": PACOTE_ID, "fonte_id": FONTE_ID, "parte_origem": parte,
                "conjunto": conjunto, "arquivo": p[-1], "caminho_no_pacote": nome, "inicio": comeco.isoformat(),
                "sha256": hashlib.sha256(dados).hexdigest(), "bytes": len(dados), "taxa_hz": taxa, "bits": bits,
                "formato": formato, "canais": canais, "duracao_s": duracao, "uso_comercial_permitido": True,
            }

        partes_por_audio = collections.defaultdict(set)
        for g in gravacoes.values():
            if g["parte_origem"] in partes_por_audio[g["sha256"]]:
                anotar(observacoes, "áudio idêntico repetido na mesma parte", g["caminho_no_pacote"])
            partes_por_audio[g["sha256"]].add(g["parte_origem"])
            if len(partes_por_audio[g["sha256"]]) > 1:
                anotar(falhas, "áudio idêntico no ajuste e no teste", g["caminho_no_pacote"])

        vistas = set()
        for nome in nomes:
            p = nome.split("/")
            if not (nome.lower().endswith(".csv") and "annotations" in p):
                continue
            parte = p[p.index("annotations") - 1]
            dados = base.read(nome)
            resumo = hashlib.sha256(dados).hexdigest()
            for n, linha in enumerate(csv.DictReader(io.StringIO(dados.decode("utf-8-sig"))), start=2):
                aqui = f"{nome}, linha {n}"
                gid = f"{PACOTE_ID}/{parte}/{linha['dataset']}/{linha['filename']}"
                g = gravacoes.get(gid)
                if g is None:
                    anotar(falhas, "anotação sem gravação", aqui)
                    continue
                try:
                    baixa, alta = float(linha["low_frequency"]), float(linha["high_frequency"])
                    (inicio, fuso_i), (fim, fuso_f) = map(instante, (linha["start_datetime"], linha["end_datetime"]))
                except ValueError:
                    anotar(falhas, "valor ilegível", aqui)
                    continue
                if not (fuso_i and fuso_f):
                    anotar(observacoes, "horário sem fuso, lido como UTC", aqui)
                if linha["annotation"] not in ROTULOS:
                    anotar(falhas, "rótulo não previsto", aqui)
                if not (math.isfinite(baixa) and math.isfinite(alta)) or baixa < 0:
                    anotar(falhas, "frequência não finita ou negativa", aqui)
                elif baixa > alta:
                    anotar(falhas, "frequência mínima maior que a máxima", aqui)
                elif baixa >= g["taxa_hz"] / 2:
                    anotar(falhas, "faixa inteira acima do limite de Nyquist", aqui)
                elif alta > g["taxa_hz"] / 2:
                    # O especialista desenhou a caixa além do topo do espectro. O valor original é mantido.
                    anotar(observacoes, "frequência máxima acima do limite de Nyquist", f"{aqui}: {alta} Hz")
                if fim <= inicio:
                    anotar(falhas, "fim não é posterior ao início", aqui)
                comeco = datetime.fromisoformat(g["inicio"])
                termino = comeco + timedelta(seconds=g["duracao_s"])
                if inicio >= termino or fim <= comeco:
                    anotar(falhas, "anotação fora da gravação", aqui)
                elif inicio < comeco - FOLGA or fim > termino + FOLGA:
                    anotar(observacoes, "anotação ultrapassa a gravação em mais de 1 s", aqui)
                conteudo = (gid, linha["annotation"], linha["annotator"], baixa, alta, inicio, fim)
                repetida = conteudo in vistas
                if repetida:
                    anotar(observacoes, "anotação idêntica repetida na origem", aqui)
                vistas.add(conteudo)
                ressalvas = []
                if alta > g["taxa_hz"] / 2:
                    ressalvas.append("frequência máxima acima de Nyquist")
                if repetida:
                    ressalvas.append("repetida na origem")
                anotacoes.append({
                    "anotacao_id": f"{PACOTE_ID}/{parte}/{p[-1]}#{n}", "gravacao_id": gid,
                    "rotulo": linha["annotation"], "anotador": linha["annotator"] or None,
                    "freq_min_hz": baixa, "freq_max_hz": alta, "inicio": inicio.isoformat(), "fim": fim.isoformat(),
                    "arquivo_anotacao": nome, "arquivo_anotacao_sha256": resumo,
                    "origem_anotacao": "especialistas, distribuída no pacote",
                    "ressalva": "; ".join(ressalvas) or None,
                })

    if len({a["anotacao_id"] for a in anotacoes}) != len(anotacoes):
        anotar(falhas, "identificador de anotação repetido", "")
    manifesto = "".join(f"{g['sha256']}  {g['caminho_no_pacote']}\n" for g in gravacoes.values())
    resumo_manifesto = hashlib.sha256(manifesto.encode()).hexdigest()
    tabelas = {
        "fontes": [{
            "fonte_id": FONTE_ID, "titulo": registro["metadata"]["title"],
            "autores": "; ".join(c["name"] for c in registro["metadata"]["creators"]), "doi": DOI, "versao": "v2",
            "licenca": licenca, "licenca_url": licenca_url, "licenca_evidencia": evidencia_uri,
            "uso_comercial_permitido": True, "origem_primaria": "AcousticTrends BlueFinLibrary, Miller et al. (2021), "
            "doi:10.1038/s41598-020-78995-8",
            "citacao": f"Jean-Labadye, L. et al. (2026). 2026 BioDCASE Task 2: Development set, v2. Zenodo. "
                       f"https://doi.org/{DOI}", "modificacoes": "nenhuma", "registrado_em": agora,
        }],
        "pacotes": [{
            "pacote_id": PACOTE_ID, "fonte_id": FONTE_ID, "arquivo": ARQUIVO, "url": URL, "bytes": tamanho,
            "md5_origem": md5, "sha256_snapshot": sha256, "gcs_uri": gcs_uri, "baixado_em": agora,
            "commit_sha": commit,
        }],
        "gravacoes": list(gravacoes.values()),
        "anotacoes": anotacoes,
        "splits": [{
            "split_id": f"{VERSAO_SPLIT}/{g['parte_origem']}", "versao_split": VERSAO_SPLIT, "gravacao_id": gid,
            "papel": PAPEIS[g["parte_origem"]], "congelado_em": agora, "manifesto_sha256": resumo_manifesto,
        } for gid, g in gravacoes.items()],
    }
    relatorio = {
        "gravacoes": len(gravacoes), "anotacoes": len(anotacoes), "sha256_pacote": sha256, "md5_pacote": md5,
        "sha256_manifesto": resumo_manifesto, "licenca": licenca, "falhas": dict(falhas),
        "observacoes": dict(observacoes), "exemplos": exemplos,
    }
    return tabelas, manifesto, relatorio


def main():
    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    a.add_argument("zip")
    a.add_argument("registro")
    a.add_argument("saida")
    a.add_argument("--gcs-uri", default="")
    a.add_argument("--evidencia-uri", default="")
    a.add_argument("--commit", default="")
    a.add_argument("--sha256", required=True)
    a.add_argument("--manifesto", required=True)
    a.add_argument("--gravacoes", type=int, required=True)
    a.add_argument("--anotacoes", type=int, required=True)
    o = a.parse_args()
    try:
        registro = json.loads(Path(o.registro).read_text(encoding="utf-8"))
        tabelas, manifesto, relatorio = catalogar(o.zip, registro, o.gcs_uri, o.evidencia_uri, o.commit)
    except Reprovado as erro:
        raise SystemExit(f"::error::{erro}") from erro
    print(json.dumps(relatorio, ensure_ascii=False, indent=2))
    if relatorio["sha256_pacote"] != o.sha256:
        raise SystemExit("::error::SHA-256 calculado pelo catalogador difere do congelado")
    if relatorio["sha256_manifesto"] != o.manifesto:
        raise SystemExit("::error::A lista de hashes das gravações difere da congelada")
    if (relatorio["gravacoes"], relatorio["anotacoes"]) != (o.gravacoes, o.anotacoes):
        raise SystemExit("::error::Contagem diferente da esperada")
    if relatorio["falhas"]:
        raise SystemExit("::error::A base tem falhas bloqueantes; nada será enviado")
    saida = Path(o.saida)
    (saida / "tabelas").mkdir(parents=True)
    (saida / "evidencias").mkdir()
    for nome, linhas in tabelas.items():
        with open(saida / "tabelas" / f"{nome}.ndjson", "w", encoding="utf-8") as f:
            f.writelines(json.dumps(linha, ensure_ascii=False) + "\n" for linha in linhas)
    (saida / "evidencias" / "SHA256SUMS").write_text(manifesto, encoding="utf-8")
    (saida / "evidencias" / "relatorio.json").write_text(
        json.dumps(relatorio, ensure_ascii=False, indent=2), encoding="utf-8")
    (saida / "evidencias" / "zenodo.json").write_text(
        json.dumps(registro, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
