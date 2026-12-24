"""Ensaia estado.sql e carga.sql em um banco local (DuckDB), com os NDJSON gerados pelo catalogador.

Traduz só a sintaxe que difere do BigQuery e reproduz ASSERT com desfazimento da transação. Não substitui a carga real:
serve para provar a lógica de contagem, unicidade, ligação, hash e "tudo ou nada" antes de usar a nuvem.

Uso: python tests/ensaio_sql.py DIRETORIO_DAS_TABELAS GRAVACOES ANOTACOES SHA256
"""

import re
import sys
from pathlib import Path

import duckdb

PIPELINE = Path(__file__).resolve().parents[1] / "pipeline"
TABELAS = ("fontes", "pacotes", "gravacoes", "anotacoes", "splits")


class Recusada(Exception):
    """Um ASSERT falhou."""


def traduzir(sql):
    sql = re.sub(r"--[^\n]*", "", sql).replace("`", "")
    sql = re.sub(r"TO_HEX\(SHA256\((STRING_AGG\(.*?ORDER BY \w+\))\)\)", r"sha256(\1)", sql, flags=re.S)
    sql = sql.replace("'\\n'", "chr(10)").replace("LOGICAL_AND", "bool_and")
    return re.sub(r"(STRING_AGG\(.*?), '' ORDER BY", r"\1, '' ORDER BY", sql, flags=re.S)


class Ensaio:
    def __init__(self, tabelas, gravacoes, anotacoes, sha256):
        self.con = duckdb.connect()
        self.p = {"pacote": "biodcase-2026-task2-v2", "fonte": "biodcase-2026-task2",
                  "versao_split": "biodcase-2026-v2-original", "gravacoes": gravacoes, "anotacoes": anotacoes,
                  "sha256": sha256}
        self.con.execute("SET TimeZone='UTC'; CREATE SCHEMA hmal_tmp; CREATE SCHEMA hmal_cc_by")
        for t in TABELAS:
            self.con.execute(f"CREATE TABLE hmal_tmp.{t} AS SELECT * FROM "
                             f"read_json('{Path(tabelas) / t}.ndjson', format='newline_delimited')")
            self.con.execute(f"CREATE TABLE hmal_cc_by.{t} AS SELECT * FROM hmal_tmp.{t} LIMIT 0")

    def rodar(self, sql):
        usados = {k: v for k, v in self.p.items() if re.search(rf"@{k}\b", sql)}
        return self.con.execute(re.sub(r"@(\w+)", r"$\1", sql), usados)

    def estado(self):
        return self.rodar(traduzir((PIPELINE / "estado.sql").read_text(encoding="utf-8")).strip().rstrip(";")
                          ).fetchone()[0]

    def carga(self):
        aberta = False
        try:
            for c in traduzir((PIPELINE / "carga.sql").read_text(encoding="utf-8")).split(";"):
                c = c.strip()
                if not c or c.startswith("DECLARE"):
                    continue
                if c.startswith("SET manifesto = "):
                    self.p["manifesto"] = self.rodar("SELECT " + c.split("=", 1)[1]).fetchone()[0]
                elif c.startswith("ASSERT"):
                    teste, motivo = re.match(r"ASSERT\s+(.*)\s+AS\s+'([^']*)'$", c, re.S).groups()
                    teste = re.sub(r"\bmanifesto\b", "@manifesto", teste)
                    if not self.rodar(f"SELECT {teste}").fetchone()[0]:
                        raise Recusada(motivo)
                elif c == "BEGIN TRANSACTION":
                    self.con.execute(c)
                    aberta = True
                elif c == "COMMIT TRANSACTION":
                    self.con.execute("COMMIT")
                    aberta = False
                else:
                    self.rodar(c)
        except Exception:
            if aberta:
                self.con.execute("ROLLBACK")
            raise


def main():
    tabelas, gravacoes, anotacoes, sha256 = sys.argv[1:]
    e = Ensaio(tabelas, int(gravacoes), int(anotacoes), sha256)
    passos = [e.estado()]
    e.carga()
    passos.append(e.estado())
    try:
        e.carga()
        passos.append("duplicou")
    except Recusada as erro:
        passos.append(str(erro))
    print("Ensaio das consultas:", passos)
    if passos != ["vazio", "completo", "pacote já carregado"]:
        raise SystemExit("::error::O ensaio das consultas não terminou como esperado")


if __name__ == "__main__":
    main()
