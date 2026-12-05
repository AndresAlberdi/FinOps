#!/usr/bin/env python3
"""Gastos externos atribuidos a SLT por mes, con la regla de cada proveedor.

Solo lectura de un registro (CSV) con fuente y fecha por línea; no consulta ningún servicio.
Tratamiento por línea: 'total' (entra completo), 'excluido' (no entra, por decisión de Andres)
o 'claude' (entra según la regla del mes: '100', 'pr' = porcentaje de PR del mes, o '0' desde el mes `claude_desde_cero`).
Un mes de Claude sin regla hace fallar el script a propósito.

Uso: gastos.py --registro datos/liquidacion/gastos-ledger.csv --reglas datos/liquidacion/reglas-gastos.json \
       --shares datos/liquidacion/pr-share.json --hasta-mes 2026-10 --salida datos/liquidacion/gastos.csv [--claude-100]
"""

import argparse
import collections
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from salidas import escribir_en_datos


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--registro", required=True)
    ap.add_argument("--reglas", required=True)
    ap.add_argument("--shares", required=True)
    ap.add_argument("--hasta-mes", required=True, help="último mes incluido, AAAA-MM")
    ap.add_argument("--salida", required=True)
    ap.add_argument(
        "--claude-100",
        action="store_true",
        help="prueba: Claude completo (100 por ciento) en todos los meses",
    )
    a = ap.parse_args()
    cfg = json.loads(Path(a.reglas).read_text(encoding="utf-8"))
    reglas = cfg["claude"]
    shares = json.loads(Path(a.shares).read_text(encoding="utf-8"))
    desde_cero = cfg.get(
        "claude_desde_cero"
    )  # desde este mes Claude ya no se atribuye a SLT
    filas = []
    tot = collections.defaultdict(float)
    por_mes = collections.defaultdict(float)
    for r in csv.DictReader(Path(a.registro).read_text(encoding="utf-8").splitlines()):
        if r["mes"] > a.hasta_mes:
            continue
        m = float(r["monto"])
        t = r["tratamiento"]
        if t == "excluido":
            f = 0.0
        elif t == "total":
            f = 1.0
        elif t == "claude":
            regla = "100" if a.claude_100 else reglas.get(r["mes"])
            if not a.claude_100 and desde_cero and r["mes"] >= desde_cero:
                regla = "0"
            if regla is None:
                sys.exit("Claude sin regla en {}: no se entrega.".format(r["mes"]))
            if regla == "100":
                f = 1.0
            elif regla == "0":
                f = 0.0
            elif regla == "pr":
                if r["mes"] not in shares:
                    sys.exit("Falta el porcentaje de PR de {}.".format(r["mes"]))
                f = float(shares[r["mes"]])
            else:
                sys.exit(f"Regla desconocida: {regla}")
        else:
            sys.exit(f"Tratamiento desconocido: {t}")
        v = round(m * f, 2)
        filas.append(
            (
                r["mes"],
                r["proveedor"],
                r["concepto"],
                m,
                round(f, 4),
                v,
                t,
                r["fuente"],
                r["fecha_fuente"],
            )
        )
        tot[r["proveedor"]] += v
        por_mes[r["mes"]] += v
    lineas = [
        "mes,proveedor,concepto,monto_facturado,fraccion,monto_atribuido,tratamiento,fuente,fecha_fuente"
    ]
    lineas += [",".join(str(c) for c in x) for x in filas]
    escribir_en_datos(a.salida, "\n".join(lineas) + "\n")
    print("por mes:", {k: round(v, 2) for k, v in sorted(por_mes.items())})
    print("por proveedor:", {k: round(v, 2) for k, v in sorted(tot.items())})
    print(f"TOTAL {sum(tot.values()):.2f}")


if __name__ == "__main__":
    main()
