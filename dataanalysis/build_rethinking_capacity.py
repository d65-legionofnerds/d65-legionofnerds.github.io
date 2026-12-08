"""Charts for dataanalysis/rethinking-capacity.md.

Reads the CSVs in dataanalysis/data/rethinking_capacity/ (sources are listed in each file)
and writes standalone Plotly charts to dataanalysis/assets/capacity_*.html.
Run from the repo root:  python dataanalysis/build_rethinking_capacity.py
"""
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go

HERE = Path(__file__).resolve().parent
DATA = HERE / "data" / "rethinking_capacity"
OUT = HERE / "assets"

GREY = "#9a9a9a"
LIGHT = "#d4d4d4"
BLUE = "#2f6db5"
BLACK = "#111111"
RED = "#c0392b"
FONT = dict(family="Georgia, serif", size=14, color=BLACK)


def base(fig, title, sub, height):
    fig.update_layout(
        title=dict(text=f"{title}<br><sup>{sub}</sup>", x=0, xanchor="left"),
        font=FONT, height=height, plot_bgcolor="white", paper_bgcolor="white",
        margin=dict(l=60, r=30, t=90, b=70),
        legend=dict(orientation="h", y=-0.18, x=0),
    )
    fig.update_xaxes(showgrid=False, linecolor=BLACK)
    fig.update_yaxes(gridcolor="#eeeeee", zeroline=False)
    return fig


def save(fig, name):
    fig.write_html(OUT / name, include_plotlyjs="cdn", full_html=True,
                   config={"responsive": True, "displaylogo": False})


def iep_chart():
    df = pd.read_csv(DATA / "iep_share_d65_and_peers.csv")
    order = ["2021-22", "2022-23", "2023-24", "2024-25", "2025-26"]
    fig = go.Figure()
    peers = df[~df.district.str.contains("Evanston")]
    for i, (name, g) in enumerate(peers.groupby("district")):
        g = g.set_index("school_year").reindex(order)
        fig.add_trace(go.Scatter(x=order, y=g.pct_iep, mode="lines", line=dict(color=LIGHT, width=1.5),
                                 name="18 peer districts", legendgroup="p", showlegend=(i == 0),
                                 hovertemplate=f"{name}<br>%{{x}}: %{{y}}%<extra></extra>"))
    med = peers.groupby("school_year").pct_iep.median().reindex(order)
    fig.add_trace(go.Scatter(x=order, y=med, mode="lines+markers", line=dict(color=GREY, width=3, dash="dash"),
                             name="Peer median", hovertemplate="Peer median %{x}: %{y:.1f}%<extra></extra>"))
    d65 = df[df.district.str.contains("Evanston")].set_index("school_year").reindex(order)
    fig.add_trace(go.Scatter(x=order, y=d65.pct_iep, mode="lines+markers+text", line=dict(color=BLACK, width=4),
                             text=[f"{v:.1f}%" for v in d65.pct_iep], textposition="top center",
                             name="District 65", hovertemplate="D65 %{x}: %{y}%<extra></extra>"))
    base(fig, "Students with IEPs: D65 vs. 18 peer districts",
         "Share of enrollment. Illinois Report Card, 2021-22 to 2025-26", 520)
    fig.update_yaxes(ticksuffix="%", range=[8, 23])
    save(fig, "capacity_iep_trend.html")


def staff_chart():
    df = pd.read_csv(DATA / "sped_staff_headcount.csv")
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df.school_year, y=df.special_ed_teachers, mode="lines+markers+text",
                             line=dict(color=BLACK, width=3), name="Special ed teachers",
                             text=[str(v) if i in (0, len(df) - 1) else "" for i, v in enumerate(df.special_ed_teachers)],
                             textposition="top center"))
    fig.add_trace(go.Scatter(x=df.school_year, y=df.related_services_staff, mode="lines+markers+text",
                             line=dict(color=GREY, width=3), name="Related services (SW, psych, SLP, OT, PT...)",
                             text=[str(v) if i in (0, len(df) - 1) else "" for i, v in enumerate(df.related_services_staff)],
                             textposition="bottom center"))
    base(fig, "More special education staff need more rooms",
         "D65 headcount from state salary reports (2019-20 and 2024-25 not found)", 480)
    fig.update_yaxes(range=[0, 180])
    save(fig, "capacity_staff_trend.html")


def seats_chart():
    df = pd.read_csv(DATA / "seats_by_rule.csv")
    labels = ["2011 District rule", "2025 District rule (MFA)", "2026 District rule"]
    fig = go.Figure(go.Bar(
        y=labels, x=df.seats, orientation="h", marker_color=[GREY, GREY, GREY],
        text=[f"  {s:,} seats · {p} sq ft of classroom per seat" for s, p in zip(df.seats, df.sf_per_seat)],
        textposition="inside", insidetextanchor="start", textfont=dict(color="white"),
        hovertemplate="%{y}: %{x:,} seats<extra></extra>"))
    fig.add_vline(x=3524, line=dict(color=BLUE, width=3, dash="dot"))
    fig.add_annotation(x=3524, y=1.06, yref="paper", text="3,524 students, 2027-28 (our estimate)",
                       showarrow=False, font=dict(color=BLUE, size=13), xanchor="right")
    base(fig, "Same rooms, more seats",
         "Seats in the same 197 regular classrooms at the 9 schools open in 2027-28", 420)
    fig.update_layout(showlegend=False, margin=dict(l=190))
    fig.update_xaxes(range=[0, 5600], title="Seats")
    fig.update_yaxes(autorange="reversed", gridcolor="white")
    save(fig, "capacity_seats_by_rule.html")


def rooms_chart():
    df = pd.read_csv(DATA / "rooms_short_nov6.csv")
    rules = ["Staff-based, tightest", "Simple rule (ours)", "Staff-based, ideal"]
    fig = go.Figure()
    for meas, color, lab in [("2026 District", BLUE, "Seats counted the District's 2026 way"), ("2011 District", GREY, "Seats counted the District's 2011 way")]:
        g = df[df.seat_measure == meas].set_index("pullout_rule").reindex(rules)
        fig.add_trace(go.Bar(x=rules, y=g.rooms_short, name=lab, marker_color=color,
                             text=[f"{v} short<br>({s} of 9 schools)" for v, s in zip(g.rooms_short, g.schools_short)],
                             textposition="outside", hovertemplate="%{x}: %{y} rooms short<extra></extra>"))
    base(fig, "Rooms short in 2027-28 under the Nov. 6 plan",
         "Our estimate, 9 open K-5/K-8 schools, by how much space special education gets", 520)
    fig.update_layout(barmode="group")
    fig.update_yaxes(title="Rooms short", range=[0, 110])
    save(fig, "capacity_rooms_short.html")


def outplacement_chart():
    df = pd.read_csv(DATA / "outplacement_cost.csv")
    # In-district comparison bar (OUR ESTIMATE): 1 teacher + 2 aides + 0.5 social worker at District FY28
    # plan rates ($83K certified, $53K classified) = $230,500 per classroom of 8 students. Excludes space and busing.
    in_district = (83000 + 2 * 53000 + 0.5 * 83000) / 8
    x = [f"FY{int(y) % 100}" for y in df.fiscal_year] + ["In district<br>(our estimate)"]
    y = list(df.per_student_2025_dollars) + [in_district]
    # FY2020 is the only ESSA year with a whole-number count (88); the others are fractional (68.15, 68.5, 61.3),
    # which suggests partial-year counting. FY20 total dollars ($4.25M) are in line with FY19/FY21, so the low
    # per-student figure comes from the larger count. Fall 2019 snapshot was 47 (Opening of Schools SY20, IG 4318).
    # Our reading, not a District statement: FY20 likely counts every student placed at any point in the year.
    odd = [int(y) == 2020 for y in df.fiscal_year]
    txt = [f"${v/1000:.0f}K<br>{s:g} students" + ("*" if o else "")
           for v, s, o in zip(df.per_student_2025_dollars, df.outplaced_students, odd)]
    txt += [f"${in_district/1000:.0f}K<br>8 per class"]
    fig = go.Figure(go.Bar(x=x, y=y, marker_color=[RED] * len(df) + [BLUE], text=txt, textposition="outside",
                           marker_pattern_shape=["/" if o else "" for o in odd] + [""],
                           marker_pattern_fgcolor="white",
                           hovertemplate="%{x}: $%{y:,.0f} per student<extra></extra>"))
    fig.add_annotation(xref="paper", yref="paper", x=0, y=-0.2, xanchor="left", yanchor="top", showarrow=False,
                       align="left", font=dict(size=11, color="#555555"),
                       text="*FY20 likely counts a different way: 88 is the only whole-number count (other years 61.3-80),<br>"
                            "while total spending was similar. So FY20's per-student cost is probably too low.")
    base(fig, "Outside placement vs. serving students in district",
         "Per student, 2025 dollars. Outside: District ESSA reports (tuition + transport)", 480)
    fig.update_layout(showlegend=False, margin=dict(b=95))
    fig.update_yaxes(tickprefix="$", range=[0, 120000])
    # Net-savings bracket: latest outside-placement bar (FY23) vs. in-district bar (staff only, our estimate)
    n = len(df)
    top, low = float(df.per_student_2025_dollars.iloc[-1]), in_district
    GREEN = BLACK  # house style: no green; bracket in ink
    bx = n + 0.5
    for x0, y0, x1, y1 in [(n - 1 + 0.4, top, bx, top), (n + 0.4, low, bx, low), (bx, low, bx, top)]:
        fig.add_shape(type="line", x0=x0, y0=y0, x1=x1, y1=y1, line=dict(color=GREEN, width=2,
                      dash="dot" if y0 == y1 else "solid"))
    fig.add_annotation(x=bx, y=(top + low) / 2, xanchor="left", xshift=6, showarrow=False, align="left",
                       text=f"<b>Net savings</b><br>up to ${(top - low)/1000:.0f}K<br>per student",
                       font=dict(color=GREEN, size=13))
    fig.update_xaxes(range=[-0.5, n + 1.6])
    save(fig, "capacity_outplacement.html")


if __name__ == "__main__":
    iep_chart()
    seats_chart()
    rooms_chart()
    outplacement_chart()
    print("wrote", sorted(p.name for p in OUT.glob("capacity_*.html")))
