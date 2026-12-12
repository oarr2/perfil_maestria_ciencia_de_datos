"""Construcción y comprobación de casos hipotéticos de un escenario ilustrativo. Python 3.10+.

Ningún valor procede de registros de la empresa. Las fechas ISO son convencionales.
"""
import argparse
import csv
from collections import Counter
from datetime import datetime, timedelta, timezone
from io import StringIO
from math import isclose, log2
from pathlib import Path
from random import Random
from statistics import mean, median

HERE = Path(__file__).resolve().parent
MIN = timedelta(minutes=1)
# Ganancias de la relevancia combinada r = 2*y1 + y2 y de cada componente por separado.
GAIN_R = {r: 2**r - 1 for r in range(6)}
GAIN_Y1 = {0: 0, 1: 1, 2: 3}
GAIN_Y2 = {0: 0, 1: 1}


def parse_interventions(field, candidates):
    """Devuelve (intervenidos, sin determinar).

    Las letras antes de `?` valen 1, las posteriores quedan sin determinar y el resto vale 0.
    `-` indica que se revisaron todos y ninguno fue intervenido. `?` solo deja todo sin determinar.
    """
    if field == "-":
        return "", ""
    acted, _, unknown = field.partition("?")
    if field == "?":
        unknown = candidates
    assert acted or unknown
    assert set(acted + unknown) <= set(candidates) and not set(acted) & set(unknown)
    return acted, unknown


def combined(y1, y2):
    """Agregación lexicográfica fijada de antemano: el papel causal domina y la intervención desempata."""
    assert y1 in (0, 1, 2) and y2 in (0, 1)
    return 2 * y1 + y2


def build():
    early, late, changes = [], [], []
    versions = Counter()
    with (HERE / "escenarios.csv").open(encoding="utf8") as f:
        for case in csv.DictReader(f):
            i = case["id"]
            t = datetime.strptime("2025-" + case["inicio"], "%Y-%m-%d %H:%M")
            t = t.replace(tzinfo=timezone(timedelta(hours=-4)))
            det = t + int(case["det"]) * MIN
            start = t + int(case["inv"]) * MIN
            end = start + int(case["dur"]) * MIN if case["dur"] else None
            restored = t + int(case["rec"]) * MIN
            candidates, affected = case["candidatos"], case["alertas"]
            roots, contrib = case["principales"], case["contribuyen"]
            first, history = case["inicial"], case["despliegues"]
            acted, unknown = parse_interventions(case["intervenidos"], candidates)
            assert t < det <= start and det < restored and (not end or start < end)
            assert len(set(candidates)) == len(candidates) >= 2
            assert set(affected + first) <= set(candidates) <= set("GADRPN")
            assert not first or len(first) == 1
            assert (roots == "?") == (contrib == "?")
            if roots != "?":
                assert roots and set(roots + contrib.replace("-", "")) <= set(candidates)
                assert not set(roots).intersection(contrib)
                # En los guiones resueltos la intervención queda determinada para todos los candidatos.
                assert not unknown
            else:
                assert end is None
            if history not in ("-", "?"):
                for event in sorted(history.split("|"), key=lambda x: -int(x[1:])):
                    s, age = event[0], int(event[1:])
                    assert s in candidates and 0 < age <= 120
                    versions[s] += 1
                    changes.append(dict(incident_id=i, deployment_timestamp=(t - age * MIN).isoformat(),
                                        deployment_service=s, deployment_version=f"{s}-v{versions[s]}"))
            for s in candidates:
                # Los síntomas dependen de las alertas del guion, nunca de las respuestas.
                rng = Random(i + s)
                n = rng.randint(65, 1800)
                ms = rng.randint(32, 243)
                errors = rng.randint(0, n // 100)
                if s in affected:
                    if "lenta" in case["tipo"] or "saturación" in case["tipo"] or rng.random() < .45:
                        ms = rng.randint(510, 2880)
                    else:
                        errors = rng.randint(n // 20 + 1, n // 3)
                if i == "E01":
                    ms, errors, n = {"G": (2220, 180, 1000), "R": (2060, 144, 800),
                                     "P": (970, 90, 900), "D": (90, 3, 600)}[s]
                early.append(dict(incident_id=i, service_id=s, incident_start=t.isoformat(),
                                  detection_time=det.isoformat(), candidate_services=candidates,
                                  affected_services=affected, alert=int(s in affected),
                                  latency_p95_ms=ms, error_rate=f"{errors / n:.6f}", request_count=n,
                                  deployment_history_available=int(history != "?")))
                grade = "" if roots == "?" else 2 if s in roots else 1 if s in contrib else 0
                intervention = "" if s in unknown else int(s in acted)
                late.append(dict(incident_id=i, service_id=s, incident_type=case["tipo"],
                                 severity=case["severidad"], diagnosis_start=start.isoformat(),
                                 diagnosis_end=end.isoformat() if end else "",
                                 resolution_time=restored.isoformat(), incident_end=restored.isoformat(),
                                 initial_diagnosis=first, validated_root_cause="", evidence_type="ilustrativo",
                                 scenario_roots="" if roots == "?" else roots,
                                 diagnosis_correct=int(first in roots) if first and roots != "?" else "",
                                 causal_relevance=grade, recovery_intervention=intervention))
    return early, late, changes


def table(rows):
    buf = StringIO()
    writer = csv.DictWriter(buf, fieldnames=rows[0].keys(), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue()


def summarize(early, late, changes):
    result = []
    # No debe haber pérdida o duplicación al unir por las dos claves.
    pairs = {(row["incident_id"], row["service_id"]) for row in early}
    assert pairs == {(row["incident_id"], row["service_id"]) for row in late}
    assert len(pairs) == len(early) == len(late)
    assert all(not r["validated_root_cause"] for r in late)
    assert all(0 <= float(r["error_rate"]) <= 1 and r["request_count"] > 0 for r in early)
    # Una observación por incidente, independientemente del número de servicios.
    keys = {r["incident_id"]: r for r in early}
    last = {r["incident_id"]: r for r in late}
    assert len(keys) == 21 and keys.keys() == last.keys()
    assert len(early) == sum(len(r["candidate_services"]) for r in keys.values())
    by_incident = {}
    for r in late:
        by_incident.setdefault(r["incident_id"], []).append(r)
    date = datetime.fromisoformat
    diag, errors, affected, candidates, recent, recovery, offset, documented = [], [], [], [], [], [], [], []
    months = Counter()
    for i, row in keys.items():
        ref = last[i]
        t = date(row["incident_start"])
        months[t.month] += 1
        if ref["diagnosis_end"]:
            diag.append((date(ref["diagnosis_end"]) - date(ref["diagnosis_start"])) / MIN)
        if ref["diagnosis_correct"] != "":
            errors.append(1 - ref["diagnosis_correct"])
        affected.append(len(row["affected_services"]))
        candidates.append(len(row["candidate_services"]))
        if row["deployment_history_available"]:
            recent.append(any(e["incident_id"] == i and t - 60 * MIN <= date(e["deployment_timestamp"]) < t
                              for e in changes))
        recovery.append((date(ref["resolution_time"]) - t) / MIN)
        rows = by_incident[i]
        known = all(r["recovery_intervention"] != "" for r in rows)
        documented.append(int(known))
        # Indicador de la ecuación de discordancia: intervención documentada y origen resuelto.
        if known and ref["scenario_roots"]:
            acted = {r["service_id"] for r in rows if r["recovery_intervention"] == 1}
            assert acted, "Un caso resuelto debe documentar al menos una intervención"
            offset.append(int(acted != set(ref["scenario_roots"])))
    # Verificar también las cantidades citadas en la interpretación de la tabla.
    assert months == {1: 6, 2: 8, 3: 7} and sum(candidates) == 84
    assert len(diag) == 18 and round(mean(diag), 2) == 31.78 and median(diag) == 27.5
    assert (sum(errors), len(errors)) == (6, 17) and mean(recovery) == 65
    assert (sum(recent), len(recent)) == (9, 19)
    assert sum(a > 1 for a in affected) == 18 and sum(affected) == 48
    assert sum(c > 3 for c in candidates) == 15
    assert (sum(offset), len(offset)) == (4, 19) and sum(documented) == 19
    discordant = sorted(i for i in keys if last[i]["scenario_roots"]
                        and all(r["recovery_intervention"] != "" for r in by_incident[i])
                        and {r["service_id"] for r in by_incident[i] if r["recovery_intervention"] == 1}
                        != set(last[i]["scenario_roots"]))
    assert discordant == ["E01", "E08", "E11", "E19"], discordant
    y2_pairs = [r["recovery_intervention"] for r in late if r["recovery_intervention"] != ""]
    off_root = [r for r in late if r["recovery_intervention"] == 1 and r["causal_relevance"] == 0]
    root_left = [r for r in late if r["recovery_intervention"] == 0 and r["causal_relevance"] in (1, 2)]
    assert (sum(y2_pairs), len(y2_pairs)) == (23, 79)
    assert [(r["incident_id"], r["service_id"]) for r in off_root] == [("E08", "G")]
    assert [(r["incident_id"], r["service_id"]) for r in root_left] == [("E07", "R"), ("E11", "R")]

    def add(name, data, value, unit):
        result.append(f"{name} & {len(data)} & {value} & {unit} " + r"\\")
    def number(x):
        return f"{x:.2f}".replace(".", "{,}")
    def proportion(xs):
        return number(100 * mean(xs)) + f" ({sum(xs)}/{len(xs)})"
    add("Frecuencia en los meses 1, 2 y 3", keys, ", ".join(str(months[m]) for m in (1, 2, 3)), "casos/mes")
    add("Diagnóstico medio", diag, number(mean(diag)), "min")
    add("Mediana del diagnóstico", diag, number(median(diag)), "min")
    add("Error inicial", errors, proportion(errors), r"\%")
    add("Servicios con alertas, media", affected, number(mean(affected)), "por caso")
    add("Despliegue previo", recent, proportion(recent), r"\%")
    add("Recuperación media", recovery, number(mean(recovery)), "min")
    add("Candidatos, media", candidates, number(mean(candidates)), "por caso")
    add("Intervención distinta del origen", offset, proportion(offset), r"\%")
    print("\n".join(result))
    print(len(early), "pares.", sum(a > 1 for a in affected), "con varias alertas.",
          sum(c > 3 for c in candidates), "con más de tres candidatos.",
          f"Intervención documentada en {sum(documented)} de 21 casos; discordantes: {discordant}.")
    return "\\newcommand{\\filasDiagnostico}{%\n" + "\n".join(result) + "\n}\n"


def ndcg(labels, order, gain=GAIN_R, k=3):
    """NDCG@k con ganancias tabuladas; exige ganancia ideal positiva."""
    assert set(labels) == set(order) and len(order) == len(labels)
    def dcg(values):
        return sum(gain[y] / log2(r + 1) for r, y in enumerate(values[:k], 1))
    ideal = dcg(sorted(labels.values(), key=lambda y: gain[y], reverse=True))
    if not ideal:
        raise ValueError("Sin relevancia positiva")
    return dcg([labels[s] for s in order]) / ideal


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="comparar sin escribir")
    args = parser.parse_args()
    early, late, changes = build()
    summary = summarize(early, late, changes)
    rows = [r for r in late if r["incident_id"] == "E01"]
    assert "".join(r["service_id"] for r in rows) == "GRPD"
    Y = {r["service_id"]: (r["causal_relevance"], r["recovery_intervention"]) for r in rows}
    assert Y == dict(G=(0, 0), R=(1, 1), P=(2, 1), D=(0, 0))
    r = {s: combined(*y) for s, y in Y.items()}
    y1 = {s: y[0] for s, y in Y.items()}
    y2 = {s: y[1] for s, y in Y.items()}
    assert r == dict(G=0, R=3, P=5, D=0)
    # El orden de r es lexicográfico: ningún contribuyente supera a un principal.
    assert max(combined(1, b) for b in (0, 1)) < min(combined(2, b) for b in (0, 1))
    assert max(combined(0, b) for b in (0, 1)) < min(combined(1, b) for b in (0, 1))
    ideal = 31 + 7 / log2(3)
    assert round(ideal, 4) == 35.4165
    lists = ("GRDP", "PGRD")
    main_values = [round(ndcg(r, o), 4) for o in lists]
    assert main_values == [.1247, .9741], main_values
    assert [round(ndcg(y1, o, GAIN_Y1), 4) for o in lists] == [.1738, .9639]
    assert [round(ndcg(y2, o, GAIN_Y2), 4) for o in lists] == [.3869, .9197]
    assert ndcg(r, "PRGD") == 1 and isclose(ndcg({"G": 0, "R": 4}, "GR"), 1 / log2(3))
    assert ndcg({"G": 4, "R": 4, "D": 2}, "RGD") == 1
    for bad, gain in (({"G": 0, "R": 0}, GAIN_R), ({"G": 0, "R": 0}, GAIN_Y2)):
        try:
            ndcg(bad, "GR", gain)
        except ValueError:
            pass
        else:
            raise AssertionError("Se admitió una lista sin relevancia positiva")
    # Ejemplo de Random Forest de salida múltiple: z = 2 E[y1] + P(y2 = 1) = E[phi(y)].
    p1, p2 = (0.2, 0.5, 0.3), 0.6
    assert isclose(2 * sum(j * p for j, p in enumerate(p1)) + p2, 2.8)
    print("E01, Y =", Y, "r =", r)
    for o in lists:
        print(f"  {o}: NDCG@3(r) = {ndcg(r, o):.4f}; solo y1 = {ndcg(y1, o, GAIN_Y1):.4f};"
              f" solo y2 = {ndcg(y2, o, GAIN_Y2):.4f}")
    for name, content in {"observacion.csv": table(early), "revision.csv": table(late),
                          "despliegues.csv": table(changes), "resumen.tex": summary}.items():
        path = HERE / name
        if args.check:
            if path.read_text(encoding="utf8") != content:
                raise SystemExit(f"No coincide {name}")
        else:
            path.write_text(content, encoding="utf8")


if __name__ == "__main__":
    main()
