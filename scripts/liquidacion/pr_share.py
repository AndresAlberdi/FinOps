#!/usr/bin/env python3
"""Porcentaje de PR de SLT por mes: PR fusionados del grupo SLT ÷ PR fusionados totales.

Solo lectura (gh repo list / gh pr list) sobre las dos cuentas de GitHub de Andres.
Hora de Bolivia. El grupo SLT se lee de un archivo local.

Uso: pr_share.py --desde AAAA-MM-DD --grupo datos/liquidacion/grupo-repos.json --hasta 2026-11-10 --salida datos/liquidacion/pr-share.json
Salida: {"AAAA-MM": fracción}, más "_detalle" con numerador y denominador.
"""

import argparse
import collections
import datetime as dt
import json
import os
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from salidas import escribir_en_datos

TZ = dt.timezone(dt.timedelta(hours=-4))
# Dos configuraciones de gh: la de la sesión y la de la segunda cuenta.
CONFIGS = [None, os.path.expanduser("~/.config/gh-pro")]


def gh(args, config):
    env = dict(os.environ)
    if config:
        env["GH_CONFIG_DIR"] = config
    for intento in range(4):
        r = subprocess.run(
            ["gh"] + args, capture_output=True, text=True, env=env, check=False
        )
        if r.returncode == 0:
            return r.stdout
        time.sleep(5 * (intento + 1))
    # Un fallo silencioso achica el total de PR e infla el porcentaje: no se entrega.
    sys.exit("Falló gh {}: {}".format(" ".join(args[:4]), r.stderr.strip()[:200]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--desde", required=True)
    ap.add_argument("--hasta", required=True)
    ap.add_argument("--salida", required=True)
    ap.add_argument(
        "--congeladas",
        help="JSON con meses cerrados que no se recalculan (los repositorios cambian y el total de PR se mueve)",
    )
    ap.add_argument(
        "--grupo",
        required=True,
        help="JSON local (fuera de git): lista de repositorios del grupo, en minúsculas",
    )
    a = ap.parse_args()
    grupo = set(json.loads(Path(a.grupo).read_text(encoding="utf-8")))
    hasta = dt.date.fromisoformat(a.hasta)
    vistos = set()
    cuenta = collections.defaultdict(lambda: [0, 0])
    for cfg in CONFIGS:
        repos = gh(
            [
                "repo",
                "list",
                "--limit",
                "100",
                "--json",
                "nameWithOwner",
                "-q",
                ".[].nameWithOwner",
            ],
            cfg,
        ).split()
        for repo in repos:
            if repo in vistos:
                continue
            vistos.add(repo)
            fechas = []
            ini = dt.date.fromisoformat(a.desde)
            while ini <= hasta:
                # Por semanas: gh corta en 1000 resultados y un repositorio activo perdía los meses viejos.
                fin = min(ini + dt.timedelta(days=6), hasta)
                lote = gh(
                    [
                        "pr",
                        "list",
                        "-R",
                        repo,
                        "--state",
                        "merged",
                        "--limit",
                        "1000",
                        "--search",
                        f"merged:{ini}T00:00:00-04:00..{fin}T23:59:59-04:00",
                        "--json",
                        "mergedAt",
                        "-q",
                        ".[].mergedAt",
                    ],
                    cfg,
                ).split()
                if len(lote) >= 1000:
                    sys.exit(
                        f"Ventana truncada en {repo} ({ini} a {fin}): no se entrega."
                    )
                if (
                    ini == dt.date.fromisoformat(a.desde)
                    and not lote
                    and not gh(
                        [
                            "pr",
                            "list",
                            "-R",
                            repo,
                            "--state",
                            "merged",
                            "--limit",
                            "1",
                            "--json",
                            "number",
                            "-q",
                            ".[].number",
                        ],
                        cfg,
                    ).strip()
                ):
                    break  # repositorio sin PR fusionados
                fechas += lote
                ini = fin + dt.timedelta(days=1)
            for ts in fechas:
                d = dt.datetime.fromisoformat(ts).astimezone(TZ).date()
                if d > hasta:
                    continue
                c = cuenta[d.strftime("%Y-%m")]
                c[1] += 1
                if repo.split("/")[-1].lower() in grupo:
                    c[0] += 1
    if not cuenta:
        sys.exit("Sin datos de PR: no se escribe nada.")
    out = {m: v[0] / v[1] for m, v in sorted(cuenta.items()) if v[1]}
    if a.congeladas:
        for m, v in json.loads(Path(a.congeladas).read_text(encoding="utf-8")).items():
            out[m] = v
    out["_detalle"] = {m: f"{v[0]}/{v[1]}" for m, v in sorted(cuenta.items())}
    escribir_en_datos(a.salida, json.dumps(out, indent=1))
    print(out["_detalle"])


if __name__ == "__main__":
    main()
