"""Mostra um .sql da carga, com estado.sql no lugar de {{ESTADO}}."""

import re
import sys
from pathlib import Path


def montar(caminho):
    pasta = Path(caminho).parent
    limpar = lambda p: re.sub(r"--[^\n]*", "", p.read_text(encoding="utf-8")).strip()  # noqa: E731
    return limpar(Path(caminho)).replace("{{ESTADO}}", limpar(pasta / "estado.sql"))


if __name__ == "__main__":
    print(montar(sys.argv[1]))
