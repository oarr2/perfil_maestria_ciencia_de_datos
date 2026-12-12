"""Construcción y comprobación de casos hipotéticos. Python 3.10+."""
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
            assert t < det <= start and det < restored and (not end or start < end)
            assert len(set(candidates)) == len(candidates) >= 2
            assert set(affected + first) <= set(candidates) <= set("GADRPN")
            assert not first or len(first) == 1
            assert (roots == "?") == (contrib == "?")
            if roots != "?":
                assert roots and set(roots + contrib.replace("-", "")) <= set(candidates)
                assert not set(roots).intersection(contrib)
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
                # Los síntomas dependen de las alertas del guion, nunca del grado de relevancia.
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
                late.append(dict(incident_id=i, service_id=s, incident_type=case["tipo"],
                                 severity=case["severidad"], diagnosis_start=start.isoformat(),
                                 diagnosis_end=end.isoformat() if end else "",
                                 resolution_time=restored.isoformat(), incident_end=restored.isoformat(),
                                 initial_diagnosis=first, validated_root_cause="", evidence_type="ilustrativo",
                                 scenario_roots="" if roots == "?" else roots,
                                 diagnosis_correct=int(first in roots) if first and roots != "?" else "",
                                 causal_relevance=grade))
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
    date = datetime.fromisoformat
    diag, errors, affected, candidates, recent, recovery = [], [], [], [], [], []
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
    # Verificar también las cantidades citadas en la interpretación de la tabla.
    assert months == {1: 6, 2: 8, 3: 7} and sum(candidates) == 84
    assert len(diag) == 18 and round(mean(diag), 2) == 31.78 and median(diag) == 27.5
    assert (sum(errors), len(errors)) == (6, 17) and mean(recovery) == 65
    assert (sum(recent), len(recent)) == (9, 19)
    assert sum(a > 1 for a in affected) == 18 and sum(affected) == 48
    assert sum(c > 3 for c in candidates) == 15

    def add(name, data, value, unit):
        result.append(f"{name} & {len(data)} & {value} & {unit} " + r"\\")
    def number(x):
        return f"{x:.2f}".replace(".", "{,}")
    def proportion(xs):
        return number(100 * mean(xs)) + f" ({sum(xs)}/{len(xs)})"
    add("Frecuencia de enero, febrero y marzo", keys, ", ".join(str(months[m]) for m in (1, 2, 3)), "casos/mes")
    add("Diagnóstico medio", diag, number(mean(diag)), "min")
    add("Mediana del diagnóstico", diag, number(median(diag)), "min")
    add("Error inicial", errors, proportion(errors), r"\%")
    add("Servicios con alertas, media", affected, number(mean(affected)), "por caso")
    add("Despliegue previo", recent, proportion(recent), r"\%")
    add("Recuperación media", recovery, number(mean(recovery)), "min")
    add("Candidatos, media", candidates, number(mean(candidates)), "por caso")
    print("\n".join(result))
    print(len(early), "pares.", sum(a > 1 for a in affected), "con varias alertas.",
          sum(c > 3 for c in candidates), "con más de tres candidatos.")
    return "\\newcommand{\\filasDiagnostico}{%\n" + "\n".join(result) + "\n}\n"


def ndcg(grades, order):
    assert set(grades) == set(order) and len(order) == len(grades)
    def dcg(values):
        return sum((2**y - 1) / log2(r + 1) for r, y in enumerate(values[:3], 1))
    ideal = dcg(sorted(grades.values(), reverse=True))
    if not ideal:
        raise ValueError("Sin relevancia positiva")
    return dcg([grades[s] for s in order]) / ideal


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="comparar sin escribir")
    args = parser.parse_args()
    early, late, changes = build()
    summary = summarize(early, late, changes)
    example = {r["service_id"]: r["causal_relevance"] for r in late if r["incident_id"] == "E01"}
    assert example == dict(G=0, R=1, P=2, D=0)
    assert ndcg(example, "PRGD") == 1 and isclose(ndcg({"G": 0, "R": 2}, "GR"), 1/log2(3))
    assert ndcg({"G": 2, "R": 2, "D": 1}, "RGD") == 1
    assert round(ndcg(example, "GRDP"), 4) == .1738
    assert round(ndcg(example, "PGRD"), 4) == .9639
    try:
        ndcg({"G": 0, "R": 0}, "GR")
    except ValueError:
        pass
    else:
        raise AssertionError("Se admitió una lista sin relevancia positiva")
    print("E01, listas hipotéticas:", [(o, round(ndcg(example, o), 4)) for o in ("GRDP", "PGRD")])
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
