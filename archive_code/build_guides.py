"""Build output/HACKATHON_2Page_Summary.pdf, a two-page overview of the results.

All numbers come from output/results_data/*.json and the full report.
"""
from __future__ import annotations

import json
from pathlib import Path

from reportlab.lib.colors import HexColor, white
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.platypus import (Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate,
                                Spacer, Table, TableStyle)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output"
VIS = OUT / "visualisations"
DATA = OUT / "results_data"

TEXT_W = 180  # mm: letter width (216 mm) minus 18 mm margins each side
GREEN = HexColor("#2a5a3a")
LIGHT = HexColor("#f4f6f4")
GRID = HexColor("#c9cfc9")
NOTE_BG = HexColor("#eef4ef")
WARN_BG = HexColor("#fdf3e3")
WARN_EDGE = HexColor("#c9832b")

base = getSampleStyleSheet()
S = {
    "title": ParagraphStyle("title", parent=base["Title"], fontSize=20, leading=24, spaceAfter=2 * mm,
                            textColor=HexColor("#1a1a1a")),
    "sub": ParagraphStyle("sub", parent=base["Normal"], fontSize=10.5, leading=14, alignment=TA_CENTER,
                          textColor=HexColor("#555555"), spaceAfter=4 * mm),
    "h1": ParagraphStyle("h1", parent=base["Heading2"], fontSize=14, leading=17, textColor=GREEN,
                         spaceBefore=4 * mm, spaceAfter=2 * mm, keepWithNext=1),
    "h2": ParagraphStyle("h2", parent=base["Heading3"], fontSize=11, leading=14, textColor=GREEN,
                         spaceBefore=2.5 * mm, spaceAfter=1.5 * mm, keepWithNext=1),
    "body": ParagraphStyle("body", parent=base["Normal"], fontSize=9.8, leading=13.5, spaceAfter=2.2 * mm,
                           textColor=HexColor("#2b2b2b")),
    "bullet": ParagraphStyle("bullet", parent=base["Normal"], fontSize=9.8, leading=13.5, leftIndent=5 * mm,
                             bulletIndent=1 * mm, spaceAfter=1.2 * mm, textColor=HexColor("#2b2b2b")),
    "cell": ParagraphStyle("cell", parent=base["Normal"], fontSize=8.8, leading=11.2),
    "head": ParagraphStyle("head", parent=base["Normal"], fontSize=8.8, leading=11.2, textColor=white,
                           fontName="Helvetica-Bold"),
    "cap": ParagraphStyle("cap", parent=base["Normal"], fontSize=8.5, leading=11, textColor=HexColor("#555555"),
                          alignment=TA_CENTER, spaceAfter=3 * mm),
    "box": ParagraphStyle("box", parent=base["Normal"], fontSize=9.5, leading=13),
}


def P(text, style="body"):
    return Paragraph(text, S[style])


def B(text):
    return Paragraph(text, S["bullet"], bulletText="\u2022")


def table(rows, widths_mm):
    """Every cell is a Paragraph so long text wraps inside its column."""
    assert abs(sum(widths_mm) - TEXT_W) < 0.5, f"columns sum to {sum(widths_mm)} mm, not {TEXT_W}"
    data = [[Paragraph(str(c), S["head"]) for c in rows[0]]]
    data += [[Paragraph(str(c), S["cell"]) for c in r] for r in rows[1:]]
    t = Table(data, colWidths=[w * mm for w in widths_mm], repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), GREEN),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [white, LIGHT]),
        ("GRID", (0, 0), (-1, -1), 0.4, GRID),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    return [t, Spacer(1, 3 * mm)]


def box(title, text, bg=NOTE_BG, edge=GREEN):
    t = Table([[Paragraph(f"<b>{title}</b><br/>{text}", S["box"])]], colWidths=[TEXT_W * mm])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), bg), ("BOX", (0, 0), (-1, -1), 0.8, edge),
                           ("LEFTPADDING", (0, 0), (-1, -1), 7), ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                           ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    return [t, Spacer(1, 3 * mm)]


def figure(name, caption, width_mm=TEXT_W):
    path = VIS / name
    w, h = ImageReader(str(path)).getSize()
    width = width_mm * mm
    return [KeepTogether([Image(str(path), width=width, height=width * h / w), Spacer(1, 1.5 * mm),
                          P(caption, "cap")])]


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(HexColor("#888888"))
    canvas.drawString(18 * mm, 10 * mm, "Microscopy Hackathon 3 \u00b7 Challenge 3.6 \u00b7 Autonomous TEM CNT characterisation")
    canvas.drawRightString(198 * mm, 10 * mm, f"Page {doc.page}")
    canvas.restoreState()


def build(path, story):
    doc = SimpleDocTemplate(str(path), pagesize=letter, leftMargin=18 * mm, rightMargin=18 * mm,
                            topMargin=15 * mm, bottomMargin=17 * mm)
    doc.build(story, onFirstPage=footer, onLaterPages=footer)


# ------------------------------------------------------------------ numbers
ms = json.load(open(DATA / "multiseed_eval.json"))
det = json.load(open(DATA / "detector_calibration.json"))
pa = json.load(open(DATA / "multiseed_paired_analysis.json"))
pv = json.load(open(DATA / "protocol_validation.json"))
agg = ms["aggregates"]
seeds = ", ".join(str(s) for s in ms["seeds"])
prior_w1 = agg["prior"]["mean_w1_nm"]
post_w1 = agg["active_posterior"]["mean_w1_nm"]
cdf_w1 = agg["active_cdf"]["mean_w1_nm"]
fixed_w1 = agg["fixed"]["mean_w1_nm"]
pp = pa["posterior_minus_prior"]
cp = pa["cdf_minus_prior"]
pc = pa["posterior_minus_cdf"]
rec = det["recall_by_diameter"]
bias = det["width_bias_by_diameter"]
recall_pct = 100 * det["overall_recall"]
leg_v, prot_v = pv["legacy"], pv["protocol"]


# ------------------------------------------------------------------ 2-page summary
def summary_story():
    st = [
        P("Autonomous TEM Carbon Nanotube Characterisation", "title"),
        P("Microscopy Hackathon 3 \u00b7 Challenge 3.6 \u00b7 Dinesh Krishna Kumar, Sritej K", "sub"),
        P("The task", "h1"),
        P("Estimate each specimen's distribution of carbon-nanotube outer diameters with at most <b>12 camera "
          "frames</b> on the organisers' simulated transmission electron microscope (temtwin). Before imaging, the "
          "agent receives the reactor log: catalyst size, temperature, feed rate and growth time. The score is the "
          "Wasserstein-1 distance (W1) between estimated and true distributions, in nanometres; lower is better. "
          "All results are on the 25 public evaluation specimens, which come from different syntheses than the 33 "
          "training specimens."),
        P("Headline outcomes", "h1"),
    ]
    st += table([
        ["#", "Outcome", "Evidence"],
        ["1", "<b>The reactor log is the biggest win.</b> A prior built on the rule \u201cdiameter = 0.85 \u00d7 "
              "catalyst size\u201d cuts the error by three-quarters before a single frame is taken.",
         f"Mean W1 1.70 \u2192 <b>{prior_w1:.3f} nm</b> (\u221274%), zero instrument time. The rule holds to "
         "within 0.5% in all 58 public specimens."],
        ["2", "<b>With the legacy detector, imaging added no significant gain.</b> The old detector locked onto "
              "the strongest dark fringes \u2014 the inner walls of multiwall tubes \u2014 and under-read outer "
              "widths by up to ~1.9 nm.",
         f"Legacy 3-seed run: Bayesian {0.417:.3f} vs prior {prior_w1:.3f} nm (CI \u22120.074 to +0.025); outer "
         f"MAE {leg_v['outer']['mae_nm']:.2f} nm with recall {leg_v['segment_recall']*100:.1f}%."],
        ["3", "<b>The literature protocol fixes the width error.</b> Outer diameter is read at the wall edge "
              "next to the bright Fresnel fringe at Scherzer defocus; straight, FFT and suspended checks are "
              "recorded.",
         f"Same 99 frames: outer MAE <b>{leg_v['outer']['mae_nm']:.2f} \u2192 {prot_v['outer']['mae_nm']:.2f} nm</b>, "
         f"inner MAE {leg_v['inner']['mae_nm']:.2f} \u2192 {prot_v['inner']['mae_nm']:.2f} nm; matched tubes "
         f"{leg_v['matched']} \u2192 {prot_v['matched']} (recall {leg_v['segment_recall']*100:.1f}% \u2192 "
         f"{prot_v['segment_recall']*100:.1f}%)."],
        ["4", "<b>With the protocol detector, Bayesian imaging now beats the prior.</b> The CDF blend still "
              "hurts, and fixed imaging is much worse.",
         f"3 seeds ({seeds}) \u00d7 25 specimens: Bayesian <b>{post_w1:.3f}</b> vs prior {prior_w1:.3f} nm, "
         f"paired {pp['mean_delta_nm']:+.3f} nm (95% CI {pp['ci95_nm'][0]:+.3f} to {pp['ci95_nm'][1]:+.3f}; "
         f"better on {pp['better']}/25). CDF {cdf_w1:.3f} nm (worse by {cp['mean_delta_nm']:+.3f}); fixed "
         f"{fixed_w1:.3f} nm."],
    ], [8, 82, 90])
    st += figure("rec_06_multiseed.png",
                 "Outcome 4. Left: mean W1 with 95% bootstrap intervals over three seeds for the protocol run; the "
                 "dashed line is the prior. Right: mean W1 against instrument time for the imaging strategies.",
                 width_mm=172)
    st += [PageBreak(), P("How the agent works", "h1")]
    st += table([
        ["Step", "What it does", "What happened in the live run (protocol detector, 25 specimens)"],
        ["1. Prior", "Predicts the full diameter distribution from the reactor log: a main log-normal "
                     "population at 0.85 \u00d7 catalyst, plus a double-wall population for thin tubes.",
         "No instrument time. Fitted on the 33 training specimens only."],
        ["2. Survey", "Low-magnification frame (3.3 nm per pixel); finds long, dark, line-like features.",
         "Most of the 12-frame budget goes to surveys; about 1 in 3 surveys nominates a target."],
        ["3. Target", "Shifts the beam onto a feature; picks one of three zoom settings "
                      "(0.12\u20130.24 nm per pixel) from the current estimate.",
         "Measurement frames use Scherzer defocus (\u221277.5 nm at 80 kV) and 85\u2013170k\u00d7."],
        ["4. Measure", "Literature protocol: inner diameter from wall minima, outer diameter from the wall edge "
                       "next to the Fresnel fringe, plus straight, FFT and suspended checks.",
         "Mean 3.7 tubes found per active run; 18 of 75 active runs (24%) found none."],
        ["5. Update", "Bayesian update holds the main peak from the reactor log and updates only its spread and "
                      "second-population weight; stops when the estimate settles.",
         "Now beats the prior: 0.383 vs 0.437 nm; CDF blend 0.527 nm, fixed 0.748 nm."],
    ], [20, 86, 74])
    st += [
        P("Why the protocol changed the answer", "h1"),
        P("The old detector picked the strongest dark fringes \u2014 the inner walls of multiwall tubes \u2014 so it "
          "reported inner diameters and under-read outer widths (outer MAE 1.47 nm, bias \u22121.44 nm). The protocol "
          "reads the outer wall edge next to the Fresnel fringe at Scherzer defocus, cutting outer MAE to "
          f"{prot_v['outer']['mae_nm']:.2f} nm and inner MAE to {prot_v['inner']['mae_nm']:.2f} nm on the same frames. "
          "The Bayesian update's small corrections now help: \u22120.054 nm vs the prior (95% CI \u22120.111 to "
          "\u22120.012), while the CDF blend (+0.090 nm) and fixed imaging (0.748 nm) still lose. The gain is modest: "
          "3.7 tubes per run, a quarter of runs find none, and recall is slightly lower (21.9% vs 24.1%)."),
        P("What we contribute", "h1"),
        B("A physically motivated reactor-log prior that removes about three-quarters of the error at no cost."),
        B("A literature TEM diameter protocol (outer wall edge, inner wall minima, Scherzer defocus, straight/FFT/"
          "suspended checks) as the default detector, with the legacy detector preserved."),
        B("A complete autonomous survey \u2192 target \u2192 measure \u2192 update loop, with no ground-truth access "
          "during runs, evaluated on 3 seeds \u00d7 25 held-out specimens with paired bootstrap intervals."),
        B("Detector validation on identical frames (bias/MAE by diameter, recall, check pass rates)."),
        P("Next steps (untested)", "h1"),
        B("Weight each measured tube by 1 / (detection probability at its size) to undo selection bias."),
        B("Improve recall: 24% of active runs find no tube, and recall is slightly lower than legacy."),
        B("Test a strong fixed survey-and-target protocol, and validate on real microscope data."),
        P("Deliverables", "h1"),
        P("Code: <b>github.com/sqldinosaur/CNT_TEM_1</b> \u00b7 reports: <b>output/CNT_3_6_Full_Report.pdf</b>, "
          "<b>output/TEM_Diameter_Protocol_Report.pdf</b> \u00b7 results: <b>output/results_data/</b> \u00b7 "
          "43 tests: <b>~/temenv/bin/python -m pytest tests/ -q</b>."),
    ]
    return st


if __name__ == "__main__":
    build(OUT / "HACKATHON_2Page_Summary.pdf", summary_story())
    print("wrote", OUT / "HACKATHON_2Page_Summary.pdf")
