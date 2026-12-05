#!/usr/bin/env python3
"""Horas de trabajo de Andres por día y por rubro de la liquidación, con fecha de corte.

Solo lectura. De las sesiones de Claude lee únicamente la marca de hora de los mensajes
humanos y el nombre de la carpeta de la sesión: no imprime ni guarda contenido.

Regla (decidida por Andres, 2026-11-10):
  - Sesiones de SeguroLoTengo, ChatbotRAG, FNC y Onboarding: 100 % SLT.
  - Sesiones mixtas (WAM, FinOps, Seguridad y otras): horas × porcentaje de PR del mes
    (PR fusionados del grupo SLT ÷ PR fusionados totales; ver pr_share.py).
  - Racha de trabajo: se corta con más de GAP minutos entre mensajes; +5 min al final;
    sesiones en paralelo cuentan una vez. Hora de Bolivia.
Rubros del documento:
  core        = sesiones de SeguroLoTengo
  chatbotrag  = ChatbotRAG/FNC/Onboarding + WAM
  seguridad   = FinOps + Seguridad + Otras

Uso: horas.py --desde AAAA-MM-DD --hasta 2026-11-10 --shares datos/liquidacion/pr-share.json --salida datos/liquidacion/horas.csv
"""

import argparse
import collections
import datetime as dt
import glob
import hashlib
import json
import os
import re
import sys
from pathlib import Path

ROOT = os.path.expanduser("~/.claude/projects")
TZ = dt.timezone(dt.timedelta(hours=-4))
MARGEN = 5
STRIP = re.compile(
    r"<(system-reminder|cross-session-message|artifact-view-context|task-notification|local-command-[a-z]+|command-[a-z]+|side-sessions-event|ci-monitor-event|pasted_content)\b.*?</\1>",
    re.DOTALL,
)
RUBRO = {
    "SLT_sesiones": "core",
    "Cien_modulos": "chatbotrag",
    "WAM": "chatbotrag",
    "FinOps": "seguridad",
    "Seguridad": "seguridad",
    "Otros": "seguridad",
}


def clase(dirname):
    d = dirname.lower()
    if "segurolotengo-demo" in d:
        return "SLT_sesiones"
    if "chatbotrag" in d or "firmas-nocualificadas" in d or "onboarding-generico" in d:
        return "Cien_modulos"
    if "whatsapp-modular" in d:
        return "WAM"
    if "finops-ecosistema" in d:
        return "FinOps"
    if "seguridadgeneral" in d:
        return "Seguridad"
    return "Otros"


def texto_humano(o):
    m = o.get("message")
    if not isinstance(m, dict):
        return None
    c = m.get("content")
    if isinstance(c, str):
        t = c
    elif isinstance(c, list):
        if any(isinstance(x, dict) and x.get("type") == "tool_result" for x in c):
            return None
        t = " ".join(
            x.get("text", "")
            for x in c
            if isinstance(x, dict) and x.get("type") == "text"
        )
    else:
        return None
    return STRIP.sub("", t).strip() or None


def cargar_eventos():
    eventos = {}
    for f in glob.glob(ROOT + "/*/*.jsonl"):
        cl = clase(os.path.basename(os.path.dirname(f)))
        for line in Path(f).read_text(encoding="utf-8", errors="replace").split("\n"):
            if '"type":"user"' not in line.replace('": "', '":"'):
                continue
            try:
                o = json.loads(line)
            except json.JSONDecodeError:
                continue
            if (
                o.get("type") != "user"
                or o.get("isSidechain")
                or o.get("isMeta")
                or o.get("userType") != "external"
            ):
                continue
            ts = o.get("timestamp")
            if not ts:
                continue
            t = texto_humano(o)
            if not t:
                continue
            try:
                when = dt.datetime.fromisoformat(ts)
            except (TypeError, ValueError):
                continue
            k = o.get("uuid") or hashlib.md5((ts + t[:80]).encode()).hexdigest()
            if k not in eventos:
                eventos[k] = (when, cl)
    return sorted(eventos.values(), key=lambda e: e[0])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--hasta",
        required=True,
        help="último día incluido, AAAA-MM-DD (hora de Bolivia)",
    )
    ap.add_argument("--desde", required=True, help="primer día incluido, AAAA-MM-DD")
    ap.add_argument(
        "--shares", required=True, help='JSON {"AAAA-MM": fracción}; ver pr_share.py'
    )
    ap.add_argument("--gap", type=int, default=30)
    ap.add_argument("--salida", required=True)
    a = ap.parse_args()
    shares = json.loads(Path(a.shares).read_text(encoding="utf-8"))
    hasta = dt.date.fromisoformat(a.hasta)
    desde = dt.date.fromisoformat(a.desde)
    ev = cargar_eventos()
    res = collections.defaultdict(lambda: collections.defaultdict(float))
    for i, (w, cl) in enumerate(ev):
        dia = w.astimezone(TZ).date()
        if dia < desde or dia > hasta:
            continue
        sig = ev[i + 1][0] if i + 1 < len(ev) else None
        gap = (sig - w).total_seconds() / 60 if sig else None
        mins = gap if (gap is not None and gap <= a.gap) else MARGEN
        mes = dia.strftime("%Y-%m")
        if cl in ("SLT_sesiones", "Cien_modulos"):
            p = 1.0
        elif mes in shares:
            p = float(shares[mes])
        else:
            sys.exit(
                f"Falta el porcentaje de PR del mes {mes} en {a.shares}: no se entrega sin regla."
            )
        res[dia]["total_sesiones"] += mins / 60
        res[dia][RUBRO[cl]] += mins * p / 60
    os.makedirs(os.path.dirname(os.path.abspath(a.salida)), exist_ok=True)
    with open(a.salida, "w") as fh:
        fh.write(
            "fecha,core,chatbotrag,seguridad,total_trabajo,total_sesiones_sin_reparto,corte\n"
        )
        tot = collections.defaultdict(float)
        for dia in sorted(res):
            r = res[dia]
            t = r["core"] + r["chatbotrag"] + r["seguridad"]
            fh.write(
                "{},{:.4f},{:.4f},{:.4f},{:.4f},{:.4f},{}\n".format(
                    dia,
                    r["core"],
                    r["chatbotrag"],
                    r["seguridad"],
                    t,
                    r["total_sesiones"],
                    hasta,
                )
            )
            for k in ("core", "chatbotrag", "seguridad"):
                tot[k] += r[k]
    print(f"días con trabajo {len(res)}, hasta {a.hasta}")
    print(
        "core {:.2f}  chatbotrag {:.2f}  seguridad {:.2f}  TOTAL {:.2f}".format(
            tot["core"], tot["chatbotrag"], tot["seguridad"], sum(tot.values())
        )
    )


if __name__ == "__main__":
    main()
