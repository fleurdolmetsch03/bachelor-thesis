# Brings the current results of the code repository into the thesis:
#   - writes every result table as LaTeX (tabular only) to Tabellen/generated/,
#     from the CSV files in <code repo>/results/tables/;
#   - copies the result figures (PDF) to Figures/results/.
# Caption, label and note of each table stay in Tabellen/tabNN_*.tex, so the
# numbers can be refreshed without touching the wording.
#
# Needs in the preamble:  booktabs, and xcolor with the table option.
#
# Usage (from this folder):  python3 scripts/update_results.py [path to code repo]
#                            default: ../03_Submission_Repo
# Then commit and push; Overleaf takes the new files from GitHub.

import shutil
import sys
from pathlib import Path

import pandas as pd

THESIS = Path(__file__).resolve().parents[1]
CODE = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else THESIS.parent / "03_Submission_Repo"
TABLES = CODE / "results" / "tables"
FIGURES = CODE / "results" / "figures"
OUT = THESIS / "Tabellen" / "generated"
FIG_OUT = THESIS / "Figures" / "results"

HEADER = "% Written by scripts/update_results.py from results/tables/{name}.csv of the code repository; do not edit by hand.\n"
COLOURS = ("\\definecolor{heatBlue}{HTML}{1F4E8C}\\definecolor{heatGreen}{HTML}{2E7D32}"
           "\\definecolor{heatRed}{HTML}{B71C1C}%\n")

# Short detector labels for the wide tables, grouped by what the detector monitors
GROUPS = [("Feature", ["KS", "Wasserstein"]), ("Projection", ["PCA + KS", "SRP + KS"]),
          ("Distance", ["MMD", "IBDD"]), ("Classifier", ["C2ST", "D3"]), ("Density", ["SPLL"]),
          ("Model output", ["BBSDs", "BBSDh", "Margin Density"])]
SHORT = {"Wasserstein": "WS", "PCA + KS": "PCA", "SRP + KS": "SRP", "Margin Density": "MD"}
MECHANISMS = ["location", "scale", "dependency", "mixture"]


def read(name):
    return pd.read_csv(TABLES / f"{name}.csv", dtype=str, keep_default_na=False)


def num(x):
    """Typeset a number: proper minus sign, thousands separator kept."""
    return x.replace("-", "$-$").replace("+", "$+$")


def ci(x):
    """'0.46 [0.39, 0.52]' -> '0.46 [0.39; 0.52]' with proper minus signs."""
    return num(x.replace(", ", "; "))


def write(name, body, source=None):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{name}.tex").write_text(HEADER.format(name=source or name) + body)
    print(f"  Tabellen/generated/{name}.tex")


def tabular(spec, head, rows):
    lines = [f"\\begin{{tabular}}{{{spec}}}", "\\toprule", *head, "\\midrule", *rows, "\\bottomrule",
             "\\end{tabular}"]
    return "\n".join(lines) + "\n"


def tabular_full(spec, head, rows, sep=None):
    """Like tabular(), but stretched to the full text width (2026-12-08). sep: smaller column
    padding (e.g. "3pt") for tables that are naturally a little wider than the text."""
    lines = [f"\\begin{{tabular*}}{{\\textwidth}}{{@{{\\extracolsep{{\\fill}}}}{spec}@{{}}}}", "\\toprule", *head,
             "\\midrule", *rows, "\\bottomrule", "\\end{tabular*}"]
    body = "\n".join(lines) + "\n"
    return f"{{\\setlength{{\\tabcolsep}}{{{sep}}}" + body + "}\n" if sep else body


def tabularx(spec, head, rows):
    """Like tabular(), but spread over the full text width (needs tabularx)."""
    lines = [f"\\begin{{tabularx}}{{\\textwidth}}{{{spec}}}", "\\toprule", *head, "\\midrule", *rows,
             "\\bottomrule", "\\end{tabularx}"]
    return "\n".join(lines) + "\n"


def grouped_head(first):
    """Two header rows: detector group with cmidrule, then the detector labels."""
    top, rules, col = [first and ""], [], 2
    for group, members in GROUPS:
        top.append(f"\\multicolumn{{{len(members)}}}{{c}}{{{group}}}")
        rules.append(f"\\cmidrule(lr){{{col}-{col + len(members) - 1}}}")
        col += len(members)
    labels = [first] + [SHORT.get(n, n) for _, m in GROUPS for n in m]
    return [" & ".join(top) + " \\\\", "".join(rules), " & ".join(labels) + " \\\\"]


def heat(value, colour, cap, text):
    """Cell shaded in proportion to |value| / cap; white text on dark cells."""
    share = min(abs(value) / cap, 1.0)
    shade = round(85 * share)
    cell = f"\\cellcolor{{{colour}!{shade}}}"
    return cell + (f"\\textcolor{{white}}{{{text}}}" if share > 0.6 else text)


# ----------------------------------------------------------------- tables

def detectors():
    df = read("detectors")
    score = {
        "-log10 min_j p_j (KS test)": r"$-\log_{10}\min_j p_j^{\mathrm{KS}}$",
        "max_j W1_j": r"$\max_j W_1^{(j)}$",
        "m * MMD^2 (RBF kernel)": r"$m\cdot\widehat{\mathrm{MMD}}^2$ (RBF kernel)",
        "-log10 p of k-NN accuracy": r"$-\log_{10} p$ of $k$-NN accuracy",
        "AUC of logistic regression": "AUC of logistic regression",
        "mean Mahalanobis^2 to nearest cluster": r"mean Mahalanobis$^2$ to nearest cluster",
        "-log10 min_k p_k (KS test)": r"$-\log_{10}\min_k p_k$ (KS test)",
        "-log10 p (KS test)": r"$-\log_{10} p$ (KS test)",
        "-log10 p (chi-squared test)": r"$-\log_{10} p$ ($\chi^2$ test)",
    }
    rep = {"predicted probability": r"predicted probability $\hat p$",
           "share with 0.25 <= p <= 0.75": r"share with $0.25 \le \hat p \le 0.75$"}
    rows, group = [], None
    for r in df.itertuples():
        if r.group != group:
            if group is not None:
                rows.append("\\addlinespace")
            rows.append(f"\\multicolumn{{3}}{{l}}{{\\textit{{{r.group}}}}} \\\\")
            group = r.group
        rows.append(f"{r.detector} & {rep.get(r.monitored_representation, r.monitored_representation)} & "
                    f"{score.get(r.detection_score, r.detection_score)} \\\\")
    write("detectors", tabular("lll", ["Detector & Monitored representation & Detection score \\\\"], rows))


def control_scenarios():
    df = read("control_scenarios")
    order = [n for _, m in GROUPS for n in m]
    rows = []
    for i, r in df.iterrows():
        if r.scenario.startswith(("Coupled V", "Separated V")):
            rows.append("\\addlinespace")
        label = r.scenario.replace("theta", r"$\theta$")
        rows.append(" & ".join([label] + [r[n] for n in order]) + " \\\\")
    write("control_scenarios", tabular("l" + "r" * 12, grouped_head("Scenario"), rows))


def mechanism_rates(target):
    df = read(f"mechanism_rates_{target}")
    head = [" & " + " & ".join(f"\\multicolumn{{3}}{{c}}{{{m}}}" for m in MECHANISMS) + " \\\\",
            "".join(f"\\cmidrule(lr){{{2 + 3 * i}-{4 + 3 * i}}}" for i in range(4)),
            "Strength & " + " & ".join(f"s{s}" for _ in MECHANISMS for s in (1, 2, 3)) + " \\\\"]
    rows = []
    for r in df.itertuples(index=False):
        name, values = r[0], r[1:]
        if name.startswith("Delta"):
            rows += ["\\midrule", r"$\Delta$ ELL ($\times 10^{-3}$) & " + " & ".join(values) + " \\\\"]
            continue
        if name == "BBSDs":
            rows.append("\\addlinespace")
        cells = [heat(float(v), "heatBlue", 1.0, v.lstrip("0") if v.startswith("0.") else v) for v in values]
        rows.append(f"{name} & " + " & ".join(cells) + " \\\\")
    # full text width: 12 equal centred X columns (2026-12-08)
    body = ("{\\setlength{\\tabcolsep}{3.5pt}" + COLOURS
            + tabularx("@{}l" + "*{12}{>{\\centering\\arraybackslash}X}", head, rows) + "}\n")
    write(f"mechanism_rates_{target}", body)


def twin_pairs_harm():
    df = read("twin_pairs_harm")
    head = [r"& $P(Y \mid X)$ & $\Delta$ excess log loss & $\Delta$ AUC & Window alarm rate \\",
            r"Scenario & changed & ($\times 10^{-3}$) & ($\times 10^{-2}$) & (\%, 12 detectors) \\"]
    rows = []
    for i, r in enumerate(df.itertuples(index=False)):
        if i == 2:
            rows.append("\\addlinespace")
        rows.append(" & ".join([r[0], r[1], ci(r[2]), ci(r[3]), r[4]]) + " \\\\")
    write("twin_pairs_harm", tabular_full("llccc", head, rows, sep="2pt"))


def side_by_side(cells, head1, head2):
    """Two blocks of rows side by side over the full text width (2026-12-08).
    cells: rows of [name, value, value]; head1/head2: the two header lines of one block."""
    half = (len(cells) + 1) // 2
    left, right = cells[:half], cells[half:] + [["", "", ""]] * (2 * half - len(cells))
    # tabcolsep 2pt, fixed 1em gap between the blocks: the fill spacing supplies the gaps; avoids overflow with long headers
    lines = [r"{\setlength{\tabcolsep}{2pt}\begin{tabular*}{\textwidth}{@{\extracolsep{\fill}}lcc@{\hspace{1em}}lcc@{}}",
             "\\toprule",
             f"{head1} & {head1} \\\\",
             f"{head2} & {head2} \\\\",
             r"\cmidrule(r){1-3}\cmidrule(l){4-6}",
             *[" & ".join(a + b) + r" \\" for a, b in zip(left, right)],
             "\\bottomrule", "\\end{tabular*}}"]
    return "\n".join(lines) + "\n"


def alarm_harm_spearman(name):
    df = read(name)
    # 2026-12-09: 95 % cluster-bootstrap CIs added, so one block instead of two side by side
    head = [r"& All 30 drift scenarios & 24 $P(X)$ mechanisms \\",
            r"Detector & $\rho$ [95\,\% CI] & $\rho$ [95\,\% CI] \\"]
    rows = [" & ".join([r[0], ci(r[1]), ci(r[2])]) + " \\\\" for r in df.itertuples(index=False)]
    write(name, tabular_full("lcc", head, rows, sep="3pt"))


def stream_level_fpr():
    df = read("stream_level_fpr")
    head = [r"Detector & Threshold [95\,\% CI] & False alarms & Stream FPR (\%) [Wilson 95\,\% CI] \\"]
    rows = [" & ".join([r[0], num(r[1]), r[2].replace(",", "{,}").replace(" / ", "\\,/\\,"), num(r[3])]) + " \\\\"
            for r in df.itertuples(index=False)]
    write("stream_level_fpr", tabular_full("lccc", head, rows, sep="3pt"))


def window_thresholds_on_streams():
    df = read("window_thresholds_on_streams")
    head = [r"& Per-window rate (\%) & \multicolumn{2}{c}{Streams with $\geq 1$ false alarm (\%)} \\",
            r"\cmidrule(lr){3-4}",
            r"Detector & (validation) & Validation [Wilson 95\,\% CI] & Evaluation (C00) \\"]
    rows = [" & ".join(r) + " \\\\" for r in df.itertuples(index=False)]
    write("window_thresholds_on_streams", tabular_full("lccc", head, rows, sep="3pt"))


def pre_drift_rates():
    df = read("pre_drift_rates")
    cells = [list(r) for r in df.itertuples(index=False)]
    write("pre_drift_rates", side_by_side(cells, r"Detector & Window & Streams", r" & rate (\%) & $\geq 1$ alarm (\%) "))


def relevance_difference_matching():
    df = read("relevance_difference_matching")
    head = [r"& \multicolumn{3}{c}{(a) KL matching} & \multicolumn{3}{c}{(b) Marginal matching} \\",
            r"\cmidrule(lr){2-4}\cmidrule(lr){5-7}",
            r"Detector & Location & Scale & Mixture & Location & Scale & Mixture \\"]
    rows = []
    for r in df.itertuples(index=False):
        cells = []
        for v in r[1:]:
            significant, value = v.endswith("*"), v.rstrip("*")
            text = num(value)
            text = f"\\textbf{{{text}}}" if significant else text
            cells.append(heat(float(value), "heatGreen" if float(value) > 0 else "heatRed", 30, text))
        rows.append(f"{r[0]} & " + " & ".join(cells) + " \\\\")
    # full text width: 6 equal centred X columns (2026-12-08); no @{} on the right, so that the cell
    # colours end with the rules (2026-12-12, same in mechanism_rates)
    write("relevance_difference_matching",
          "{" + COLOURS + tabularx("@{}l*{6}{>{\\centering\\arraybackslash}X}", head, rows) + "}\n")


def twin_stream_level():
    df = read("twin_stream_level")
    head = [r"& & \multicolumn{2}{c}{Coupled (V = M)} & \multicolumn{2}{c}{Separated (V = M)} \\",
            r"\cmidrule(lr){3-4}\cmidrule(lr){5-6}",
            r"Detector & Stream FPR (\%) & Recall & Delay & Recall & Delay \\"]
    rows = [" & ".join(x.replace(",", "{,}") for x in r) + " \\\\" for r in df.itertuples(index=False)]
    write("twin_stream_level", tabular_full("lccrcr", head, rows))


def stream_key_results():
    """Temporal analysis (Appendix): episode recall (%) and median detection delay at s3 for
    the relevant feature, plus the highest recall over the 12 irrelevant-feature scenarios."""
    df = read("stream_key_results")
    head = [r" & \multicolumn{8}{c}{Heart rate (relevant), strength s3} & Height \\",
            r"\cmidrule(lr){2-9}\cmidrule(lr){10-10}",
            r" & \multicolumn{2}{c}{Location} & \multicolumn{2}{c}{Scale} & \multicolumn{2}{c}{Dependency}"
            r" & \multicolumn{2}{c}{Mixture} & (irrelevant) \\",
            "".join(f"\\cmidrule(lr){{{2 + 2 * i}-{3 + 2 * i}}}" for i in range(4)) + r"\cmidrule(lr){10-10}",
            r"Detector & Recall & Delay & Recall & Delay & Recall & Delay & Recall & Delay & max.\ recall \\"]
    rows = []
    for r in df.itertuples(index=False):
        name, values = r[0], list(r[1:])
        if name == "BBSDs":
            rows.append("\\addlinespace")
        cells = [("--" if v == "-" else f"{int(v):,}".replace(",", "{,}")) if i % 2 and i < 8 else v
                 for i, v in enumerate(values)]
        rows.append(f"{name} & " + " & ".join(cells) + " \\\\")
    write("stream_key_results", tabular_full("l" + "rr" * 4 + "r", head, rows, sep="3pt"))

def drift_parameters_matching():
    df = read("drift_parameters_matching")
    head = [r"Mechanism & Matching & Heart rate & Height & Latent KL (HR) & Latent KL (H) \\"]
    rows, last = [], None
    for r in df.itertuples(index=False):
        if r[0] != last and last is not None:
            rows.append("\\addlinespace")
        params = [p.replace("x ", r"$\times$\,") for p in (r[2], r[3])]
        rows.append(" & ".join([r[0] if r[0] != last else "", r[1], *params, r[4], r[5]]) + " \\\\")
        last = r[0]
    write("drift_parameters_matching", tabular_full("llrrrr", head, rows))


def copy_figures():
    FIG_OUT.mkdir(parents=True, exist_ok=True)
    for pdf in sorted(FIGURES.glob("*.pdf")):
        shutil.copy2(pdf, FIG_OUT / pdf.name)
        print(f"  Figures/results/{pdf.name}")


if __name__ == "__main__":
    print(f"Reading results from {CODE}")
    copy_figures()
    detectors()
    control_scenarios()
    for target in ("relevant", "irrelevant"):
        mechanism_rates(target)
    twin_pairs_harm()
    for name in ("alarm_harm_spearman_excess_log_loss", "alarm_harm_spearman_auc"):
        alarm_harm_spearman(name)
    stream_level_fpr()
    window_thresholds_on_streams()
    pre_drift_rates()
    relevance_difference_matching()
    twin_stream_level()
    stream_key_results()
    drift_parameters_matching()
