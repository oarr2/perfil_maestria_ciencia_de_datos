"""Audita el extracto y publica únicamente agregados. No ajusta modelos."""

import argparse
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
import hashlib
import json
from pathlib import Path
import os
import tempfile

import pandas as pd

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[1] / "datos_anonimizados"
OUT = HERE / "operacional"
ZONE = "America/La_Paz"
ID = "incident_id"
KEY = [ID, "service_id"]
EVENT = ["deployment_service", "deployment_timestamp", "deployment_version"]
Y = ["causal_relevance", "recovery_intervention"]
STATES = ["revisión cerrada", "revisión incompleta", "causa indeterminada"]
MONTHS = ["Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
STRATA = ["Entrenamiento", "Validación", "Prueba"]
START, END = (pd.Timestamp(d, tz=ZONE) for d in ("2025-04-01", "2026-01-01"))
CUTS = [START + (END - START) * p for p in (0, 0.6, 0.8, 1)]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def load(name, key, audit):
    path = DATA / (name + ".csv")
    df = pd.read_csv(path, dtype=str, keep_default_na=False)
    audit[name] = dict(
        filas=len(df),
        episodios=df[key[0]].nunique(),
        duplicados=int(df.duplicated().sum()),
        claves_repetidas=int(df.duplicated(key).sum()),
        vacios=df.eq("").sum().to_dict(),
        sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
    )
    require(
        not df[key].eq("").any().any() and not df.duplicated(key).any(),
        "Clave incompleta o repetida en " + name,
    )
    return df


def dates(s):
    require(s[s.ne("")].str.contains(r"(?:Z|[+-]\d\d:\d\d)$").all(), "Falta zona horaria")
    return pd.to_datetime(s.replace("", None), utc=True, errors="raise").dt.tz_convert(ZONE)


def members(s):
    return set() if s in ("", "-", "?") else set(s)


def recent(start, times):
    return times.ge(start - pd.Timedelta(hours=1)) & times.lt(start)


def inspect():
    audit = {}
    e = load("escenarios", ["id"], audit).rename(columns={"id": ID}).set_index(ID)
    o = load("observacion", KEY, audit)
    r = load("revision", KEY, audit)
    d = load("despliegues", [ID] + EVENT, audit)
    require(set(e.index) == set(o[ID]) == set(r[ID]), "Episodios sin correspondencia")
    pairs = o.merge(r, on=KEY, how="outer", validate="one_to_one", indicator=True)
    require(pairs.pop("_merge").eq("both").all(), "Pares huérfanos")
    require(
        set(zip(d[ID], d.deployment_service)) <= set(zip(o[ID], o.service_id)),
        "Despliegue fuera del inventario del episodio",
    )
    fixed = [
        c
        for c in pairs
        if c not in KEY + Y + ["alert", "latency_p95_ms", "error_rate", "request_count"]
    ]
    require(pairs.groupby(ID)[fixed].nunique().le(1).all().all(), "Campos de episodio variables")
    ep = e.join(pairs.groupby(ID)[fixed].first(), validate="one_to_one")
    for x, y in [
        ("tipo", "incident_type"),
        ("severidad", "severity"),
        ("inicial", "initial_diagnosis"),
        ("candidatos", "candidate_services"),
        ("alertas", "affected_services"),
    ]:
        require(ep[x].replace("-", "").eq(ep[y]).all(), "Discrepancia de " + x)
    for c, values in {
        "alert": "01",
        "deployment_history_available": "01",
        "causal_relevance": "012",
        "recovery_intervention": "01",
        "diagnosis_correct": "01",
    }.items():
        allowed = list(values) + ([""] if c in Y + ["diagnosis_correct"] else [])
        require(pairs[c].isin(allowed).all(), "Código inválido en " + c)
    for c in ("latency_p95_ms", "error_rate", "request_count"):
        v = pd.to_numeric(pairs[c])
        require(v.ge(0).all() and v.lt(float("inf")).all(), "Métrica inválida")
        if c == "error_rate":
            require(v.le(1).all(), "Fracción fuera de rango")
        if c == "request_count":
            require(v.mod(1).eq(0).all(), "Conteo no entero")
    for c in (
        "incident_start",
        "detection_time",
        "diagnosis_start",
        "diagnosis_end",
        "resolution_time",
        "incident_end",
    ):
        ep[c] = dates(ep[c])
    t = ep.incident_start
    require(
        (t.ge(START) & t.lt(END)).all() and t.dt.strftime("%m-%d %H:%M").eq(ep.inicio).all(),
        "Inicio local inconsistente",
    )
    for col, then, now in [
        ("det", t, ep.detection_time),
        ("inv", t, ep.diagnosis_start),
        ("dur", ep.diagnosis_start, ep.diagnosis_end),
        ("rec", t, ep.resolution_time),
    ]:
        delta = (now - then).dt.total_seconds() / 60
        require(
            delta.dropna().ge(0).all()
            and delta.astype("Int64").astype("string").fillna("").eq(ep[col]).all(),
            "Duración inconsistente en " + col,
        )
        ep[col] = delta
    require(ep.resolution_time.equals(ep.incident_end), "Cierre y restauración difieren")
    require(
        ep.evidence_type.isin([*STATES, "operación sin incidente", "alerta sin incidente"]).all(),
        "Estado no reconocido",
    )
    require(
        ep.severity.isin(["ninguna", "baja", "media", "alta", "crítica"]).all(),
        "Severidad no reconocida",
    )
    require(
        set(t.dt.month) == set(range(4, 13)),
        "Mes sin datos. Revisar la cobertura antes de resumir.",
    )
    inc = ep.evidence_type.isin(STATES)
    require(
        inc.eq(ep.severity.ne("ninguna")).all()
        and ep.evidence_type.eq("operación sin incidente").eq(ep.tipo.eq("operación normal")).all()
        and ep.evidence_type.eq("alerta sin incidente")
        .eq(ep.tipo.str.startswith("advertencia"))
        .all(),
        "Clasificación inconsistente",
    )
    require(
        ep.loc[inc, "detection_time"].le(ep.loc[inc, "diagnosis_start"]).all()
        and ep.loc[inc, "rec"].notna().all(),
        "Secuencia de atención no evaluable",
    )
    d["deployment_timestamp"] = dates(d.deployment_timestamp)
    d["inicio"] = d[ID].map(t)
    d["minutos"] = (d.inicio - d.deployment_timestamp).dt.total_seconds() / 60
    require(
        d.minutos.between(1, 120).all() and d.minutos.mod(1).eq(0).all(), "Antigüedades inesperadas"
    )
    d["resumen"] = d.deployment_service + d.minutos.astype(int).astype(str)
    grouped = d.groupby(ID).resumen.agg(Counter).to_dict()
    for i, encoded in ep.despliegues.items():
        expected = Counter() if encoded in ("-", "?") else Counter(encoded.split("|"))
        require(grouped.get(i, Counter()) == expected, "Historial y asociaciones difieren")
    ep["hist"] = ep.deployment_history_available.eq("1")
    require(ep["hist"].eq(ep.despliegues.ne("?")).all(), "Cobertura contradictoria")
    # La agregación de las asociaciones precede a cualquier unión a nivel de episodio.
    counts = d[recent(d.inicio, d.deployment_timestamp)].groupby(ID).size()
    ep["changes"] = counts.reindex(ep.index, fill_value=0).where(ep["hist"])
    audit["eventos"] = dict(
        activaciones=len(d.drop_duplicates(EVENT)),
        episodios_con_asociaciones=d[ID].nunique(),
        limite_inferior=int(d.minutos.eq(60).sum()),
        desconocidos=int((~ep["hist"]).sum()),
    )
    ep["m"] = ep.candidatos.str.len()
    ep["a"] = ep.affected_services.str.len()
    ep["P"] = ep.validated_root_cause.map(members)
    ep["K"] = ep.intervenidos.map(lambda s: members(s.split("?")[0]))
    ep["complete"] = pairs[Y].ne("").all(axis=1).groupby(pairs[ID]).all()
    ep["covered"] = False
    for i, block in pairs.groupby(ID, sort=False):
        row = ep.loc[i]

        def services(col, value):
            return set(block.loc[block[col].eq(value), "service_id"])

        cand = set(block.service_id)
        require(cand == set(row.candidatos) and len(cand) == row.m, "Inventario inconsistente")
        require(
            services("alert", "1") == set(row.affected_services)
            and row.a == len(set(row.affected_services)),
            "Alertas inconsistentes",
        )
        require(not row.inicial or row.inicial in cand, "Hipótesis externa")
        if not inc[i]:
            continue
        p, b = services(Y[0], "2"), services(Y[0], "1")
        require(
            p == members(row.principales) == members(row.scenario_roots)
            and b == members(row.contribuyen),
            "Grados y resumen difieren",
        )
        if row.P:
            require(row.P == p, "Referencia y etiquetas causales difieren")
        missing = cand if row.intervenidos == "?" else set(row.intervenidos.partition("?")[2])
        require(
            services(Y[1], "1") == row.K and services(Y[1], "") == missing,
            "Intervenciones inconsistentes",
        )
        ep.at[i, "covered"] = (
            row.P.union(b, row.K) <= cand and row.m >= 2 and len(block[Y].drop_duplicates()) > 1
        )
    audit["integridad"] = dict(
        huerfanos=0,
        discordancias_entre_tablas=0,
        nota="Coherencia de campos contrastados, sin corroboración externa.",
    )
    return ep, pairs, audit


def joint(rows):
    data = {}
    for a in "012":
        for b in "01":
            sample = rows[rows[Y[0]].eq(a) & rows[Y[1]].eq(b)]
            data[a + b] = dict(pares=len(sample), incidentes=sample[ID].nunique())
    return data


def percent(n, d):
    return round(100 * n / d, 2) if d else None


def summarize(ep, pairs, audit):
    a = ep[ep.evidence_type.isin(STATES)].copy()
    x = pairs[pairs[ID].isin(a.index)]
    audit["faltantes_incidentes"] = (
        a[["initial_diagnosis", "validated_root_cause", "diagnosis_correct", "scenario_roots"]]
        .eq("")
        .sum()
        .to_dict()
    )
    audit["faltantes_pares"] = x[Y].eq("").sum().to_dict()
    audit["faltantes_tiempos"] = a[["diagnosis_end", "resolution_time"]].isna().sum().to_dict()
    valid = a.evidence_type.eq("revisión cerrada") & a.P.map(bool)
    diag = a.dur.notna() & valid
    comparable = valid & a.inicial.ne("")
    errors = [row.inicial not in row.P for row in a[comparable].itertuples()]
    require(
        [str(int(not err)) for err in errors] == a.loc[comparable, "diagnosis_correct"].tolist(),
        "Acierto inicial inconsistente",
    )
    closed = a[valid & a.complete]
    complete = a.complete & valid
    eligible = diag & complete & a["hist"] & a.covered
    possible = a[eligible]
    reviewed = x[x[ID].isin(closed.index)]
    j = joint(reviewed)
    flow = [
        len(ep),
        len(a),
        int(a.dur.notna().sum()),
        int(diag.sum()),
        int((diag & complete).sum()),
        int((diag & complete & a["hist"]).sum()),
        int(eligible.sum()),
    ]
    require(
        len(closed) == int(a.evidence_type.eq("revisión cerrada").sum()) == int(diag.sum()),
        "Revisión cerrada sin referencia, duración o marcas. Separar denominadores.",
    )
    require(
        a.loc[a.diagnosis_correct.ne("") & ~valid, "evidence_type"].eq("revisión incompleta").all(),
        "Revisar la procedencia de los aciertos sin referencia",
    )
    counts = a.incident_start.dt.month.value_counts().reindex(range(4, 13), fill_value=0)
    sev = a.severidad.value_counts().reindex(["baja", "media", "alta", "crítica"], fill_value=0)
    tab = pd.crosstab(reviewed[Y[0]], reviewed[Y[1]])
    require(tab.shape == (3, 2), "Falta una categoría marginal. Revisar la asociación.")
    expected = (
        tab.sum(axis=1).to_numpy()[:, None] * tab.sum(axis=0).to_numpy()[None, :] / len(reviewed)
    )
    cramer = (((tab.to_numpy() - expected) ** 2 / expected).sum() / len(reviewed)) ** 0.5
    discord = closed.P.ne(closed.K)
    result = dict(
        auditoria=audit,
        estados=ep.evidence_type.value_counts().to_dict(),
        primer_inicio=ep.incident_start.min().isoformat(),
        ultimo_inicio=ep.incident_start.max().isoformat(),
        episodios=len(ep),
        incidentes=len(a),
        pares=len(x),
        frecuencia=dict(zip(MONTHS, counts.tolist())),
        severidad=sev.to_dict(),
        porcentaje_severidad={k: percent(v, len(a)) for k, v in sev.items()},
        altas=int(sev.iloc[2:].sum()),
        mensual=round(counts.mean(), 2),
        diagnostico_posterior=int(a.diagnosis_end.gt(a.resolution_time).sum()),
        sin_referencia_con_acierto=int((a.diagnosis_correct.ne("") & ~valid).sum()),
        sin_inicial_cerrada=int((valid & a.inicial.eq("")).sum()),
        multiples=int(closed.P.map(len).gt(1).sum()),
        sin_historial=int(a["changes"].isna().sum()),
        cerradas=len(closed),
        pares_cerrados=len(reviewed),
        conjunta=j,
        v_cramer=round(cramer, 3),
        pares_posibles=int(possible.m.sum()),
        flujo=flow,
        varias_alertas=int(a.a.gt(1).sum()),
        mas_de_tres=int(a.m.gt(3).sum()),
        discordancia_con_principales=int(sum(p < k for p, k in zip(closed.P, closed.K))),
        incidentes_con_marca_positiva=int(closed.K.map(bool).sum()),
        con_ambas_marcas=int(a.complete.sum()),
        cortes=[t.date().isoformat() for t in CUTS],
        tramos={},
    )
    result["porcentajes"] = {
        name: percent(result[name], len(a)) for name in ("altas", "varias_alertas", "mas_de_tres")
    }
    for key, s in [("T", a.loc[diag, "dur"]), ("L", a.rec.dropna()), ("A", a.a), ("M", a.m)]:
        result[key] = dict(
            n=len(s),
            media=float(Decimal(str(s.mean())).quantize(Decimal(".01"), rounding=ROUND_HALF_UP)),
            mediana=float(s.median()),
            q1=float(s.quantile(0.25)),
            q3=float(s.quantile(0.75)),
            suma=int(s.sum()),
        )
    for key, s in [("E", errors), ("U", a.changes.dropna().gt(0)), ("Psi", discord)]:
        result[key] = dict(n=len(s), casos=int(sum(s)), porcentaje=percent(sum(s), len(s)))
    for name, low, high in zip(STRATA, CUTS, CUTS[1:]):
        mask = (a.incident_start >= low) & (a.incident_start < high)
        subset = a[mask & eligible]
        sub = x[x[ID].isin(subset.index)]
        result["tramos"][name] = dict(
            incidentes=int(mask.sum()),
            cerrados=int((mask & complete).sum()),
            posibles=len(subset),
            pares=len(sub),
            con_cambios=int(subset.changes.gt(0).sum()),
            invaden_inicio=int((subset.incident_start - pd.Timedelta(hours=1) < low).sum()),
            conjunta=joint(sub),
            conjunta_cerrados=joint(reviewed[reviewed[ID].isin(a[mask].index)]),
        )
    require(
        sum(t["posibles"] for t in result["tramos"].values()) == len(possible)
        and sum(t["pares"] for t in result["tramos"].values()) == result["pares_posibles"]
        and sum(cell["pares"] for cell in j.values()) == len(reviewed),
        "Partición incompatible con el total",
    )
    return result, a.loc[diag, "dur"], a.rec.dropna()


def fmt(n, digits=2):
    if isinstance(n, int):
        return f"{n:,}".replace(",", r"\,")
    return f"{n:.{digits}f}".replace(".", "{,}")


def latex(r):
    data = {key: fmt(val) for key, val in r.items() if isinstance(val, (float, int))}
    data.update(
        {
            key: fmt(r["estados"][state])
            for key, state in zip(
                ["normal", "alerta", "cerrada", "incompleta", "incierta"],
                ["operación sin incidente", "alerta sin incidente", *STATES],
            )
        }
    )
    data.update({k + "Pct": fmt(v) for k, v in r["porcentajes"].items()})
    for k in ("T", "L", "A", "M", "U", "E", "Psi"):
        data.update({k + field: fmt(value) for field, value in r[k].items()})
    for name in ["observacion", "despliegues"]:
        data[name] = fmt(r["auditoria"][name]["filas"])
    data["activaciones"] = fmt(r["auditoria"]["eventos"]["activaciones"])
    data["faltanYuno"], data["faltanYdos"] = map(fmt, r["auditoria"]["faltantes_pares"].values())
    data["sin_cambio"] = fmt(r["U"]["n"] - r["U"]["casos"])
    data["sin_cierre"] = fmt(r["incidentes"] - r["cerradas"])
    data["sin_hist_cerrados"] = fmt(r["flujo"][4] - r["flujo"][5])
    data["posibles"] = fmt(r["flujo"][-1])
    data["v_cramer"] = fmt(r["v_cramer"], 3)
    data["nmes"] = str(len(r["frecuencia"]))
    data["maxmensual"] = str(max(r["frecuencia"].values()))
    data["minmensual"] = str(min(r["frecuencia"].values()))
    data["tramos"] = ", ".join(str(t["posibles"]) for t in r["tramos"].values())
    data["prueba"] = str(r["tramos"]["Prueba"]["posibles"])
    data["sinP"] = fmt(r["Psi"]["casos"] - r["discordancia_con_principales"])
    cells = r["conjunta"]

    def cell(a, b):
        return cells[str(a) + str(b)]["pares"]

    for a in range(3):
        data["marginal" + str(a)] = fmt(sum(cell(a, b) for b in range(2)))
    for b in range(2):
        total = sum(cell(a, b) for a in range(3))
        data["interv" + str(b)] = fmt(total)
        data["intervPct" + str(b)] = fmt(percent(total, r["pares_cerrados"]))
    lines = [
        r"% Generado por analizar.py a partir del extracto anonimizado.",
        r"\newcommand{\dato}[1]{\ifcsname op:#1\endcsname\csname op:#1\endcsname\else\errmessage{Falta indicador #1}\fi}",
    ]
    for key, value in sorted(data.items()):
        lines.append(r"\expandafter\def\csname op:" + key + r"\endcsname{" + value + "}")

    def table(macro, rows):
        lines.append(r"\newcommand{" + macro + "}{%")
        for row in rows:
            lines.append(" & ".join(str(v) for v in row) + r" \\")
        lines.append("}")

    table(
        r"\filasSeveridad",
        [(s.capitalize(), n, fmt(r["porcentaje_severidad"][s])) for s, n in r["severidad"].items()],
    )
    labels = ["Descartado", "Contribuyente", "Principal"]
    table(
        r"\filasConjunta",
        [
            (
                label,
                cell(a, 0),
                cell(a, 1),
                data["marginal" + str(a)],
                fmt(percent(cell(a, 1), cell(a, 0) + cell(a, 1))),
            )
            for a, label in enumerate(labels)
        ],
    )
    table(
        r"\filasCombinadas",
        [
            (
                f"$({k[0]},{k[1]})$",
                h,
                v["pares"],
                v["incidentes"],
                *[t["conjunta"][k]["pares"] for t in r["tramos"].values()],
            )
            for h, (k, v) in enumerate(cells.items())
        ],
    )
    table(
        r"\filasTramos",
        [
            (name, t["incidentes"], t["cerrados"], t["posibles"], t["pares"], t["con_cambios"])
            for name, t in r["tramos"].items()
        ],
    )
    table(
        r"\filasFlujo",
        [
            (label, fmt(n), fmt(r["flujo"][i - 1] - n) if i else "---")
            for i, (label, n) in enumerate(
                zip(
                    [
                        "Episodios disponibles",
                        "Incidentes registrados",
                        "Investigación con ambas marcas de diagnóstico",
                        "Referencia principal con revisión cerrada",
                        "Dos campos de respuesta completos por lista",
                        "Historial de despliegues disponible",
                        "Listas coherentes con perfiles distintos (posibles)",
                    ],
                    r["flujo"],
                )
            )
        ],
    )
    return "\n".join(lines) + "\n"


def plots(r, diag, rec, directory):
    with tempfile.TemporaryDirectory() as cache:
        os.environ.setdefault("MPLCONFIGDIR", cache)
        os.environ.setdefault("XDG_CACHE_HOME", cache)
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        plt.rcParams.update({"font.size": 11, "pdf.fonttype": 42, "axes.axisbelow": True})
        for chart in ("frecuencia", "tiempos"):
            fig, ax = plt.subplots(figsize=(6.15, 2.55), layout="constrained")
            ax.spines[["top", "right", "left"]].set_visible(False)
            ax.tick_params(length=0, pad=5)
            if chart == "frecuencia":
                ax.grid(axis="y", color="#e0e6ea")
                bars = ax.bar(MONTHS, r["frecuencia"].values(), width=0.66, color="#21516a")
                ax.bar_label(bars, padding=3)
                ax.set(ylim=(0, 33), yticks=[0, 10, 20, 30], ylabel="Incidentes")
            else:
                ax.grid(axis="x", color="#e0e6ea")
                ax.set(
                    yticks=[1, 0],
                    yticklabels=[
                        f"Diagnóstico\n(n = {len(diag)})",
                        f"Recuperación\n(n = {len(rec)})",
                    ],
                    ylim=(-0.55, 1.65),
                    xlim=(0, 163),
                    xlabel="Minutos",
                )
                for y, s, color in [(1, diag, "#21516a"), (0, rec, "#995123")]:
                    q1, med, q3 = s.quantile([0.25, 0.5, 0.75])
                    ax.hlines(y, s.min(), s.max(), color=color, lw=1.4)
                    ax.vlines([s.min(), s.max()], y - 0.09, y + 0.09, color=color)
                    ax.barh(y, q3 - q1, left=q1, height=0.35, color=color)
                    ax.vlines(med, y - 0.175, y + 0.175, color="white", lw=2.5)
                    for val in (q1, med, q3):
                        ax.text(
                            val,
                            y + 0.22,
                            f"{val:g}".replace(".", ","),
                            ha="center",
                            color=color,
                            fontsize=10,
                        )
            fig.savefig(
                directory / (chart + ".pdf"), metadata={"CreationDate": None, "ModDate": None}
            )
            plt.close(fig)


def generate(directory):
    r, diag, rec = summarize(*inspect())
    (directory / "indicadores.json").write_text(
        json.dumps(r, ensure_ascii=False, indent=2, default=float) + "\n", encoding="utf8"
    )
    (directory / "resumen.tex").write_text(latex(r), encoding="utf8")
    plots(r, diag, rec, directory)
    print(r["flujo"], r["E"], r["U"], r["Psi"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check", action="store_true", help="Recalcular y comparar sin sobrescribir"
    )
    if parser.parse_args().check:
        with tempfile.TemporaryDirectory() as tmp:
            generate(Path(tmp))
            for p in Path(tmp).iterdir():
                require(p.read_bytes() == (OUT / p.name).read_bytes(), "Diferencias en " + p.name)
    else:
        OUT.mkdir(exist_ok=True)
        generate(OUT)
