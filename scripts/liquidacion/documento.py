#!/usr/bin/env python3
"""Arma la liquidación (mismo formato del documento enviado) y la hoja «qué cambió», con fecha de corte.

Solo lee archivos locales. Reglas:
  - Filas anteriores a --historico-hasta-trabajo: se copian del documento base (meses cerrados, congelados).
  - Horas de trabajo desde esa fecha: salida de horas.py.
  - Reuniones hasta --historico-hasta-reuniones: columna del documento base.
  - Reuniones posteriores: (Calendar + 0,75 h por sesión sin cita) x factor de calibración.
  - Antes de entregar verifica que las sumas cuadren; si no, falla.
Genera HTML; la conversión a PDF la hace el navegador en modo sin ventana.
"""

import argparse
import collections
import csv
import datetime as dt
import html
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from salidas import escribir_en_datos, ruta_en_datos

MESES = {
    "08": "Agosto",
    "09": "Septiembre",
    "10": "Octubre",
    "11": "Noviembre",
    "12": "Diciembre",
}
CSS = """
@page{size:A4 portrait;margin:11mm 10mm}
body{font-family:Carlito,Calibri,sans-serif;font-size:8.2pt;color:#1a1a1a;margin:0}
h1{background:#1f2168;color:#fff;font-size:11pt;margin:0;padding:5px 6px}
.sub{border:1px solid #c9cee6;background:#f3f6fd;font-style:italic;padding:4px 6px;margin-bottom:10px;color:#2a2f6a}
h2{background:#1f2168;color:#fff;font-size:8.8pt;margin:12px 0 0;padding:4px 6px}
table{width:100%;border-collapse:collapse}
th{background:#2f3a85;color:#fff;border:1px solid #c3c8de;padding:4px;font-size:7.8pt}
td{border:1px solid #c3c8de;padding:3px 5px}
.dia td{padding:0 5px;line-height:1.32}
td.n{text-align:right}td.c{text-align:center}
tr.s td{background:#e8f1fb;font-weight:bold;color:#1f2168;border-top:2px solid #1f2168;border-bottom:2px solid #1f2168}
tr.p td{background:#fdeaea;font-weight:bold;color:#a3191f;border:2px solid #1f2168}
tr.g td{background:#eaf6ea;font-weight:bold;color:#1e6b2a}
.nota{font-size:7.4pt;color:#555;margin-top:6px}
thead{display:table-header-group}tr{page-break-inside:avoid}
"""


def n(x):
    return f"{x:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def usd(x):
    return ("-" if x < 0 else "") + "USD " + n(abs(x))


def fila(celdas, clase="", tipos=None):
    tipos = tipos or [""] * len(celdas)
    return '<tr class="{}">{}</tr>'.format(
        clase,
        "".join(
            f'<td class="{t}">{html.escape(str(c))}</td>' for c, t in zip(celdas, tipos)
        ),
    )


def tabla(cab, filas, clase=""):
    return (
        '<table class="{}"><thead><tr>{}</tr></thead><tbody>{}</tbody></table>'.format(
            clase, "".join(f"<th>{html.escape(c)}</th>" for c in cab), "".join(filas)
        )
    )


def pagina(cuerpo):
    return f'<!doctype html><html lang="es"><head><meta charset="utf-8"><style>{CSS}</style></head><body>{cuerpo}</body></html>'


def exigir(condicion, mensaje):
    if not condicion:
        sys.exit(f"{mensaje}: no se entrega.")


def leer_cubierto(ruta, hasta, nombre):
    """Filas de una entrada por día; cada una declara en 'corte' hasta qué fecha se relevó."""
    filas = list(csv.DictReader(Path(ruta).read_text(encoding="utf-8").splitlines()))
    exigir(filas, f"{nombre} está vacío")
    exigir(
        all((r.get("corte") or "") >= hasta for r in filas),
        f"{nombre} no declara cobertura hasta {hasta} (columna corte)",
    )
    return filas


def meses_entre(ini, fin):
    y, m = int(ini[:4]), int(ini[5:7])
    while f"{y:04d}-{m:02d}" <= fin:
        yield f"{y:04d}-{m:02d}"
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)


def main():
    ap = argparse.ArgumentParser()
    for x in (
        "base",
        "horas",
        "reuniones",
        "gastos",
        "hasta",
        "salida",
        "cambios",
        "csv",
    ):
        ap.add_argument("--" + x, required=True)
    ap.add_argument("--historico-hasta-trabajo", default="2026-10-31")
    ap.add_argument("--historico-hasta-reuniones", default="2026-11-10")
    ap.add_argument(
        "--config",
        required=True,
        help="JSON local (fuera de git) con textos del documento, tarifa, adelanto y cifras de la versión enviada",
    )
    a = ap.parse_args()
    K = json.loads(Path(a.config).read_text(encoding="utf-8"))
    a.factor, a.tarifa, a.adelanto = K["factor"], K["tarifa"], K["adelanto"]
    base = {
        r["fecha"]: [
            float(r[k])
            for k in (
                "core_slt",
                "chatbotrag_fnc_wa_bio",
                "seguridad_control_otras",
                "reuniones_coordinacion",
            )
        ]
        for r in csv.DictReader(Path(a.base).read_text(encoding="utf-8").splitlines())
    }
    horas = {
        r["fecha"]: [float(r[k]) for k in ("core", "chatbotrag", "seguridad")]
        for r in leer_cubierto(a.horas, a.hasta, "--horas")
    }
    reu = {}
    for r in leer_cubierto(a.reuniones, a.hasta, "--reuniones"):
        crudo = float(r["calendar_h"]) + 0.75 * (
            int(r["meet_sin_cita_sesiones"]) + int(r["teams_sin_cita_sesiones"])
        )
        reu[r["fecha"]] = reu.get(r["fecha"], 0) + crudo * a.factor
    dias = {}
    for f in sorted(set(base) | set(horas) | set(reu)):
        if f > a.hasta:
            continue
        if f <= a.historico_hasta_trabajo:
            w = base.get(f, [0, 0, 0, 0])[:3]
        else:
            w = horas.get(f, [0, 0, 0])
        m = (
            base.get(f, [0, 0, 0, 0])[3]
            if f <= a.historico_hasta_reuniones
            else reu.get(f, 0)
        )
        v = [round(x, 2) for x in w + [m]]
        if sum(v) > 0:
            dias[f] = v
    tot = [round(sum(v[i] for v in dias.values()), 2) for i in range(4)]
    th = round(sum(tot), 2)
    mes = collections.OrderedDict()
    for f, v in dias.items():
        k = f[5:7]
        mes.setdefault(k, [0, 0, 0, 0])
        mes[k] = [x + y for x, y in zip(mes[k], v)]
    gm = collections.defaultdict(float)
    gp = collections.defaultdict(float)
    for r in csv.DictReader(Path(a.gastos).read_text(encoding="utf-8").splitlines()):
        gm[r["mes"]] += float(r["monto_atribuido"])
        gp[r["proveedor"]] += float(r["monto_atribuido"])
    faltan = [m for m in meses_entre(min(base)[:7], a.hasta[:7]) if m not in gm]
    exigir(not faltan, "--gastos no tiene los meses {}".format(", ".join(faltan)))
    gastos = round(sum(gm.values()), 2)
    montos = [round(x * a.tarifa, 2) for x in tot]
    trabajo = round(sum(montos), 2)
    invertido = round(trabajo + gastos, 2)
    saldo = round(invertido - a.adelanto, 2)
    liquido = round(a.adelanto - gastos, 2)
    # controles
    exigir(abs(sum(sum(x) for x in mes.values()) - th) < 0.02, "Los meses no cuadran")
    exigir(abs(trabajo - th * a.tarifa) < 0.5, "La valorización no cuadra")

    desde = dt.date.fromisoformat(K["inicio"])
    h = dt.date.fromisoformat(a.hasta)
    hs = h.strftime("%d/%m/%Y")
    d = [
        "<h1>{}</h1>".format(html.escape(K["titulo"])),
        f'<div class="sub">Período: {desde:%d/%m/%Y} al {hs} ({len(dias)} jornadas) | {html.escape(K["pie_subtitulo"])}</div>',
        "<h2>{}</h2>".format(html.escape(K["seccion_resumen"])),
    ]
    t5 = ["", "", "n", "n", "n"]
    rub = K["rubros"]
    f1 = [
        fila([r, al, n(tot[i]), usd(a.tarifa), usd(montos[i])], tipos=t5)
        for i, (r, al) in enumerate(rub)
    ]
    f1 += [
        fila(
            [
                f"SUBTOTAL HORAS DE TRABAJO (Ago – {MESES[a.hasta[5:7]][:3]})",
                f"Equivalente a ~{round(th / 160)} meses de dedicación exclusiva full-time",
                n(th),
                usd(a.tarifa),
                usd(trabajo),
            ],
            "s",
            t5,
        ),
        fila(
            [
                f"(+) Gastos Servicios Externos (Ago – {MESES[a.hasta[5:7]][:3]})",
                K["gastos_alcance"],
                "-",
                "-",
                usd(gastos),
            ],
            tipos=t5,
        ),
        fila(
            [
                "(=) TOTAL INVERTIDO (Trabajo + Gastos)",
                K["total_alcance"],
                n(th),
                "-",
                usd(invertido),
            ],
            "s",
            t5,
        ),
        fila(
            [K["adelanto_rubro"], K["adelanto_alcance"], "-", "-", usd(-a.adelanto)],
            tipos=t5,
        ),
        fila(
            [
                "(=) SALDO TOTAL PENDIENTE A LIQUIDAR",
                "Trabajo devengado + gastos externos menos adelanto recibido",
                "-",
                "-",
                usd(saldo),
            ],
            "p",
            t5,
        ),
        fila(
            [
                "INGRESO LÍQUIDO REAL (Adelanto - Gastos)",
                f"{usd(a.adelanto)} recibidos menos {usd(gastos)} de gastos (= USD {n(liquido / th)}/h)",
                n(th),
                "USD " + n(liquido / th),
                usd(liquido),
            ],
            "g",
            t5,
        ),
    ]
    d.append(
        tabla(
            [
                "Rubro / Categoría de Trabajo",
                "Alcance Principal Ejecutado",
                "Horas Invertidas",
                "Tarifa / Hora",
                "Monto Total (USD)",
            ],
            f1,
        )
    )
    cab = K["columnas_mes"]
    t6 = ["", "n", "n", "n", "n", "n"]
    f2 = []
    for k, v in mes.items():
        ini = desde.strftime("%d/%m") if k == desde.strftime("%m") else "01/" + k
        fin = (
            hs[:5]
            if k == a.hasta[5:7]
            else {"08": "31/08", "09": "30/09", "10": "31/10", "11": "30/11"}[k]
        )
        f2.append(
            fila(
                [f"{MESES[k]} 2026 ({ini} al {fin})"] + [n(x) for x in v] + [n(sum(v))],
                tipos=t6,
            )
        )
    f2.append(fila(["TOTAL HORAS ACUMULADAS"] + [n(x) for x in tot] + [n(th)], "s", t6))
    f2.append(
        fila(
            [f"VALORIZACIÓN TOTAL (a {usd(a.tarifa)} / h)"]
            + [usd(x) for x in montos]
            + [usd(trabajo)],
            "s",
            t6,
        )
    )
    d += [
        f"<h2>2. RESUMEN MENSUAL DE HORAS Y VALORIZACIÓN (AGOSTO A {MESES[a.hasta[5:7]].upper()} 2026)</h2>",
        tabla(["Mes / Período"] + cab + ["Total Horas Mes"], f2),
        "<h2>{}</h2>".format(html.escape(K["seccion_diario"])),
    ]
    t7 = ["c", "n", "n", "n", "n", "n"]
    f3 = [
        fila([f] + [n(x) for x in v] + [n(sum(v))], tipos=t7) for f, v in dias.items()
    ]
    f3 += [
        fila(["Total Horas"] + [n(x) for x in tot] + [n(th)], "s", t6),
        fila(["Precio p/hora (USD)"] + [usd(a.tarifa)] * 5, tipos=t6),
        fila(
            ["Total Trabajo (USD)"] + [usd(x) for x in montos] + [usd(trabajo)], "s", t6
        ),
    ]
    d.append(tabla(K["columnas_dia"], f3, "dia"))
    t3 = ["", "", "n"]
    d.append(
        tabla(
            ["Concepto", "Detalle", "USD"],
            [
                fila(
                    [
                        "(+) Servicios Externos",
                        "{} (Ago a {} 2026)".format(
                            K["gastos_final"], MESES[a.hasta[5:7]][:3]
                        ),
                        usd(gastos),
                    ],
                    tipos=t3,
                ),
                fila(
                    ["(-) Adelanto Recibido", K["adelanto_final"], usd(-a.adelanto)],
                    tipos=t3,
                ),
                fila(
                    [
                        "(=) Neto Líquido Percibido",
                        f"Adelanto recibido ({usd(a.adelanto)}) menos gastos externos pagados ({usd(gastos)})",
                        usd(liquido),
                    ],
                    "g",
                    t3,
                ),
                fila(
                    [
                        "(=) SALDO TOTAL PENDIENTE A LIQUIDAR",
                        f"Total Trabajo ({usd(trabajo)}) + Gastos ({usd(gastos)}) - Adelanto ({usd(a.adelanto)})",
                        usd(saldo),
                    ],
                    "p",
                    t3,
                ),
            ],
        )
    )
    d.append('<div class="nota">{}</div>'.format(html.escape(K["nota"])))
    # qué cambió frente al documento base
    bt = [sum(v[i] for v in base.values()) for i in range(4)]
    bh = sum(bt)
    bg = K["enviado_gastos"]
    btr = round(bh * a.tarifa, 2)
    bs = round(btr + bg - a.adelanto, 2)
    hb = max(base)
    w = lambda src, lo, hi: sum(sum(v[:3]) for f, v in src.items() if lo <= f <= hi)
    ini = "2026-11-01"
    reajuste = w(dias, ini, hb) - w(base, ini, hb)
    nuevos = w(dias, "2026-11-11", a.hasta)
    reun_n = sum(v[3] for f, v in dias.items() if f > a.historico_hasta_reuniones)
    resto = th - bh - reajuste - nuevos - reun_n
    exigir(abs(resto) < 0.05, f"Quedan horas sin explicar: {resto:.2f}")
    t4 = ["", "n", "n", "n"]
    r1 = [
        fila([c, x, y, z], tipos=t4)
        for c, x, y, z in [
            ("Horas totales", n(bh), n(th), n(th - bh)),
            ("Trabajo valorizado", usd(btr), usd(trabajo), usd(trabajo - btr)),
            ("Gastos externos", usd(bg), usd(gastos), usd(gastos - bg)),
            ("Adelanto recibido", usd(-a.adelanto), usd(-a.adelanto), usd(0)),
            ("Saldo pendiente", usd(bs), usd(saldo), usd(saldo - bs)),
        ]
    ]
    t2 = ["", "n", "n"]
    r2 = [
        fila(
            [
                f"Días nuevos de trabajo, 11/11 al {hs[:5]}",
                n(nuevos),
                usd(nuevos * a.tarifa),
            ],
            tipos=t2,
        ),
        fila(
            [
                "Reajuste del 01/11 al 10/11: el porcentaje de PR de noviembre se cerró en su valor de fin de mes",
                n(reajuste),
                usd(reajuste * a.tarifa),
            ],
            tipos=t2,
        ),
        fila(
            [
                f"Reuniones nuevas desde el 11/11 (calibradas x {n(a.factor)})",
                n(reun_n),
                usd(reun_n * a.tarifa),
            ],
            tipos=t2,
        ),
        fila(
            [
                "Gastos: regla de Claude de octubre (porcentaje de PR en lugar de 100 %)",
                "-",
                usd(gm["2026-10"] - K["enviado_gastos_oct"]),
            ],
            tipos=t2,
        ),
        fila(["Gastos de noviembre agregados", "-", usd(gm["2026-11"])], tipos=t2),
    ]
    ctrl = (
        trabajo
        - btr
        + (gm["2026-10"] - K["enviado_gastos_oct"])
        + gm["2026-11"]
        - (saldo - bs)
    )
    exigir(abs(ctrl) < 0.5, f"El cambio de saldo no se explica: {ctrl:.2f}")
    c = [
        "<h1>QUÉ CAMBIÓ — liquidación al {} frente a la enviada (corte {})</h1>".format(
            hs, dt.date.fromisoformat(hb).strftime("%d/%m/%Y")
        ),
        '<div class="sub">Documento de control interno.</div>',
        tabla(["Concepto", "Enviada", "Nueva", "Diferencia"], r1),
        "<h2>De dónde sale la diferencia</h2>",
        tabla(["Causa", "Horas", "USD"], r2),
        "<h2>Gastos externos atribuidos, por proveedor</h2>",
        tabla(
            ["Proveedor", "USD"],
            [fila([k, usd(v)], tipos=["", "n"]) for k, v in sorted(gp.items())],
        ),
        "<h2>Por confirmar antes de enviar</h2><ul>{}</ul>".format(
            "".join(f"<li>{html.escape(x)}</li>" for x in K["pendientes"])
        ),
    ]
    for destino in (a.salida, a.csv, a.cambios):
        ruta_en_datos(destino)  # las tres rutas se validan antes de escribir la primera
    escribir_en_datos(a.salida, pagina("".join(d)))

    lineas = [
        "fecha,seguro_lo_tengo,chatbotrag_fnc_wa_bio,seguridad_control_otras,reuniones_coordinacion,total_dia"
    ]
    for f, v in dias.items():
        lineas.append("{},{:.2f},{:.2f},{:.2f},{:.2f},{:.2f}".format(f, *v, sum(v)))
    escribir_en_datos(a.csv, "\n".join(lineas) + "\n")
    escribir_en_datos(a.cambios, pagina("".join(c)))
    detalle = " / ".join(f"{x:.2f}" for x in tot)
    print(
        f"jornadas {len(dias)} | horas {th:.2f} ({detalle}) | trabajo {trabajo:.2f} | "
        f"gastos {gastos:.2f} | saldo {saldo:.2f} | enviado {bs:.2f}"
    )
    print(
        f"causas: nuevos {nuevos:.2f} h, reajuste {reajuste:.2f} h, reuniones {reun_n:.2f} h"
    )


if __name__ == "__main__":
    main()
