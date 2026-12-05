"""Pruebas de scripts/liquidacion con datos inventados (sin red ni sesiones reales)."""

import importlib
import json
import subprocess
import sys
from pathlib import Path

import pytest

CARPETA = Path(__file__).resolve().parent.parent / "scripts" / "liquidacion"
sys.path.insert(0, str(CARPETA))
salidas = importlib.import_module("salidas")
documento = importlib.import_module("documento")
gastos = importlib.import_module("gastos")
horas = importlib.import_module("horas")
pr_share = importlib.import_module("pr_share")


@pytest.fixture(autouse=True)
def datos(tmp_path, monkeypatch):
    raiz = tmp_path / "datos"
    raiz.mkdir()
    monkeypatch.setattr(salidas, "DATOS", raiz)
    return raiz


def correr(monkeypatch, modulo, **opciones):
    argv = [modulo.__name__]
    for nombre, valor in opciones.items():
        argv += ["--" + nombre.replace("_", "-"), str(valor)]
    monkeypatch.setattr(sys, "argv", argv)
    modulo.main()


def escribir(ruta, *lineas):
    ruta.write_text("\n".join(lineas) + "\n", encoding="utf-8")
    return ruta


def test_no_se_escribe_fuera_de_datos(datos):
    with pytest.raises(SystemExit):
        salidas.escribir_en_datos(datos.parent / "fuera.txt", "x")
    with pytest.raises(SystemExit):
        salidas.escribir_en_datos(datos / ".." / "fuera.txt", "x")
    assert not (datos.parent / "fuera.txt").exists()


# --- documento.py --------------------------------------------------------------


def entradas(carpeta, corte="2026-11-30", meses=("2026-10", "2026-11")):
    config = {
        "factor": 2.0,
        "tarifa": 10.0,
        "adelanto": 50.0,
        "inicio": "2026-10-01",
        "titulo": "T",
        "pie_subtitulo": "P",
        "seccion_resumen": "R",
        "seccion_diario": "D",
        "columnas_mes": ["a", "b", "c", "d"],
        "columnas_dia": ["f", "a", "b", "c", "d", "t"],
        "rubros": [[f"r{i}", "al"] for i in range(4)],
        "gastos_alcance": "g",
        "total_alcance": "t",
        "adelanto_rubro": "ar",
        "adelanto_alcance": "aa",
        "gastos_final": "gf",
        "adelanto_final": "af",
        "nota": "n",
        "pendientes": ["uno"],
        "enviado_gastos": 5.0,
        "enviado_gastos_oct": 5.0,
    }
    (carpeta / "c.json").write_text(json.dumps(config), encoding="utf-8")
    base = escribir(
        carpeta / "base.csv",
        "fecha,core_slt,chatbotrag_fnc_wa_bio,seguridad_control_otras,reuniones_coordinacion",
        "2026-10-30,1,0,0,0",
        "2026-11-10,1,0,0,1",
    )
    h = escribir(
        carpeta / "h.csv",
        "fecha,core,chatbotrag,seguridad,corte",
        f"2026-11-10,1.5,0,0,{corte}",
        f"2026-11-12,2,1,0,{corte}",
    )
    r = escribir(
        carpeta / "r.csv",
        "fecha,calendar_h,meet_sin_cita_sesiones,teams_sin_cita_sesiones,corte",
        f"2026-11-12,1,1,0,{corte}",
    )
    g = escribir(
        carpeta / "g.csv",
        "mes,proveedor,monto_atribuido",
        *[f"{m},x,5" for m in meses],
    )
    return {
        "config": carpeta / "c.json",
        "base": base,
        "horas": h,
        "reuniones": r,
        "gastos": g,
        "hasta": "2026-11-30",
        "salida": carpeta / "d.html",
        "cambios": carpeta / "q.html",
        "csv": carpeta / "d.csv",
    }


def test_documento_completo(datos, monkeypatch, capsys):
    o = entradas(datos)
    correr(monkeypatch, documento, **o)
    # horas: 1 (octubre) + 1,5 + 3 de trabajo; reuniones 1 + (1 + 0,75) x 2
    assert "horas 10.00" in capsys.readouterr().out
    assert o["csv"].read_text().splitlines()[-1].startswith("2026-11-12,2.00,1.00")
    assert "USD 60,00" in o["salida"].read_text()  # saldo: 100 + 10 - 50
    assert o["cambios"].exists()


@pytest.mark.parametrize(
    "cambio", [{"corte": "2026-11-19"}, {"meses": ("2026-10",)}, {"meses": ()}]
)
def test_documento_falla_sin_escribir_si_falta_un_dato(datos, monkeypatch, cambio):
    o = entradas(datos, **cambio)
    with pytest.raises(SystemExit):
        correr(monkeypatch, documento, **o)
    assert not any(o[k].exists() for k in ("salida", "cambios", "csv"))


def test_documento_no_deja_archivos_parciales(datos, monkeypatch):
    o = entradas(datos)
    o["cambios"] = datos.parent / "fuera.html"
    with pytest.raises(SystemExit):
        correr(monkeypatch, documento, **o)
    assert not o["salida"].exists()


def test_meses_entre_cruza_el_anio():
    assert list(documento.meses_entre("2026-11", "2027-01")) == [
        "2026-11",
        "2026-12",
        "2027-01",
    ]


# --- gastos.py -----------------------------------------------------------------


def test_gastos_aplica_las_reglas(datos, monkeypatch, capsys):
    registro = escribir(
        datos / "reg.csv",
        "mes,proveedor,concepto,monto,tratamiento,fuente,fecha_fuente",
        "2026-09,claude,c,100,claude,f,d",
        "2026-10,claude,c,100,claude,f,d",
        "2026-11,claude,c,100,claude,f,d",
        "2026-11,aws,c,7,excluido,f,d",
        "2026-11,github,c,4,total,f,d",
    )
    (datos / "reglas.json").write_text(
        json.dumps(
            {
                "claude": {"2026-09": "100", "2026-10": "pr"},
                "claude_desde_cero": "2026-11",
            }
        )
    )
    (datos / "sh.json").write_text('{"2026-10": 0.5}')
    opciones = {
        "registro": registro,
        "reglas": datos / "reglas.json",
        "shares": datos / "sh.json",
        "hasta_mes": "2026-11",
        "salida": datos / "g.csv",
    }
    correr(monkeypatch, gastos, **opciones)
    assert "TOTAL 154.00" in capsys.readouterr().out
    (datos / "sh.json").write_text("{}")
    with pytest.raises(SystemExit):
        correr(monkeypatch, gastos, **opciones)


# --- horas.py ------------------------------------------------------------------


def mensaje(hora, texto="hola"):
    return json.dumps(
        {
            "type": "user",
            "userType": "external",
            "timestamp": hora,
            "uuid": hora,
            "message": {"content": [{"type": "text", "text": texto}]},
        }
    )


def test_horas_reparte_por_rubro_y_declara_el_corte(datos, monkeypatch):
    sesiones = datos.parent / "projects"
    for carpeta, marcas in (
        ("x-segurolotengo-demo", ["2026-11-02T14:00:00Z", "2026-11-02T14:25:00Z"]),
        ("x-finops-ecosistema", ["2026-11-02T20:00:00Z"]),
    ):
        (sesiones / carpeta).mkdir(parents=True)
        escribir(
            sesiones / carpeta / "s.jsonl",
            "no es json",
            '{"type":"user" roto',
            mensaje("sin fecha"),
            *[mensaje(m) for m in marcas],
        )
    monkeypatch.setattr(horas, "ROOT", str(sesiones))
    (datos / "sh.json").write_text('{"2026-11": 0.5}')
    opciones = {
        "desde": "2026-11-01",
        "hasta": "2026-11-30",
        "shares": datos / "sh.json",
        "salida": datos / "h.csv",
    }
    correr(monkeypatch, horas, **opciones)
    fila = (datos / "h.csv").read_text().splitlines()[1].split(",")
    assert fila[0] == "2026-11-02" and fila[-1] == "2026-11-30"
    assert float(fila[1]) == pytest.approx(0.5)  # 25 min + 5 de margen
    assert float(fila[3]) == pytest.approx(5 / 60 * 0.5, abs=1e-4)
    (datos / "sh.json").write_text("{}")
    with pytest.raises(SystemExit):
        correr(monkeypatch, horas, **opciones)


def test_clases_de_sesion():
    nombres = ["chatbotrag", "whatsapp-modular", "seguridadgeneral", "otra"]
    assert [horas.clase(n) for n in nombres] == [
        "Cien_modulos",
        "WAM",
        "Seguridad",
        "Otros",
    ]


# --- pr_share.py ---------------------------------------------------------------


def falso_gh(args, **_):
    if args[1] == "repo":
        salida = "d/grupo\nd/otro\nd/vacio\n"
    elif "--search" not in args or args[4] == "d/vacio":
        salida = ""
    else:
        salida = "2026-11-03T12:00:00Z\n"
    return subprocess.CompletedProcess(args, 0, salida, "")


def test_pr_share_cuenta_el_grupo(datos, monkeypatch):
    monkeypatch.setattr(pr_share.subprocess, "run", falso_gh)
    (datos / "grupo.json").write_text('["grupo"]')
    (datos / "cong.json").write_text('{"2026-10": 0.25}')
    correr(
        monkeypatch,
        pr_share,
        desde="2026-11-01",
        hasta="2026-11-07",
        grupo=datos / "grupo.json",
        congeladas=datos / "cong.json",
        salida=datos / "p.json",
    )
    salida = json.loads((datos / "p.json").read_text())
    assert salida["2026-11"] == 0.5 and salida["2026-10"] == 0.25


def test_pr_share_falla_si_github_no_responde(monkeypatch):
    monkeypatch.setattr(pr_share.time, "sleep", lambda _: None)
    monkeypatch.setattr(
        pr_share.subprocess,
        "run",
        lambda args, **_: subprocess.CompletedProcess(args, 1, "", "caído"),
    )
    with pytest.raises(SystemExit):
        pr_share.gh(["repo", "list"], None)
