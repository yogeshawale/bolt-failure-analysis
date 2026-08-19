import streamlit as st
import plotly.graph_objects as go
import pandas as pd
from io import BytesIO
from datetime import datetime

# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Bolt Failure Analysis | Mechanical Engineering",
    page_icon="🔩",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ============================================================
# CUSTOM CSS
# ============================================================

st.markdown(
    """
    <style>
    .main {
        background-color: #0e1117;
    }

    .stMetric {
        background-color: #1b1f2a;
        border-radius: 10px;
        padding: 10px;
    }

    .cause-card {
        background-color: #1b1f2a;
        padding: 15px;
        border-radius: 10px;
        border-left: 5px solid #00cc96;
        margin-bottom: 10px;
    }

    .critical {
        color: #ff4b4b;
        font-weight: bold;
    }

    .high {
        color: #ffa15a;
        font-weight: bold;
    }

    .medium {
        color: #f2c94c;
        font-weight: bold;
    }

    .low {
        color: #00cc96;
        font-weight: bold;
    }

    h1, h2, h3 {
        color: #f5f5f5;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ============================================================
# DATA
# ============================================================

CAUSE_DATA = {
    "Man": [
        "Instruction followed",
        "Bolt Tightness: Under",
        "Bolt Tightness: Proper",
        "Bolt Tightness: Over",
        "Inspection",
        "Operator Experience: Trainee",
        "Operator Experience: Intermediate",
        "Operator Experience: Experienced",
        "Incorrect torque applied",
        "Poor maintenance practice",
    ],

    "Machine": [
        "Vibration",
        "Misalignment",
        "Overload",
        "Machine malfunction",
        "Equipment wear & tear",
    ],

    "Material": [
        "Wrong Grade",
        "Heat Treatment Defect",
        "Material Inclusion",
        "Manufacturing Defect",
        "Surface Coating Defect",
        "Thread Damage",
        "Reused Bolt",
    ],

    "Method": [
        "Wrong Assembly Procedure",
        "Incorrect Tightening Sequence",
        "Poor Maintenance",
        "Improper Installation Process",
        "Incorrect Repeated Method",
        "Lack of Standard Operating Procedure",
        "Washer Applied",
        "Thread Locking Component",
    ],

    "Measurement": [
        "Torque Wrench Calibration",
        "Inspection Error",
        "Dimensional Error",
        "Uncalibrated Measuring Tools",
    ],

    "Environment": [
        "Corrosion",
        "Moisture",
        "High Temperature",
        "Humidity",
        "Dust Contamination",
        "Chemical Exposure",
    ],
}

CATEGORY_COLORS = {
    "Man": "#00CC96",
    "Machine": "#636EFA",
    "Material": "#EF553B",
    "Method": "#AB63FA",
    "Measurement": "#FFA15A",
    "Environment": "#19D3F3",
}

# ============================================================
# SESSION STATE
# ============================================================

if "analysis_data" not in st.session_state:
    st.session_state.analysis_data = []

# ============================================================
# HEADER
# ============================================================

st.title("🔩 Bolt Failure Analysis")
st.subheader("Mechanical Engineering Diagnostic Analytics")

st.markdown(
    """
    This application uses the **5M + 1E Ishikawa (Fishbone) methodology**
    to systematically investigate possible causes of bolt failure.
    """
)

st.divider()

# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.header("⚙️ Analysis Settings")

    failure_problem = st.text_input(
        "Failure Problem",
        value="Bolt Failure"
    )

    bolt_id = st.text_input(
        "Bolt / Component ID",
        value="BOLT-001"
    )

    analyst = st.text_input(
        "Analyst",
        value="Mechanical Engineering Team"
    )

    st.divider()

    st.subheader("📊 RPN Thresholds")

    critical_threshold = st.slider(
        "Critical RPN",
        min_value=50,
        max_value=200,
        value=100
    )

    high_threshold = st.slider(
        "High RPN",
        min_value=25,
        max_value=100,
        value=60
    )

    medium_threshold = st.slider(
        "Medium RPN",
        min_value=10,
        max_value=60,
        value=30
    )

# ============================================================
# HELPER FUNCTIONS
# ============================================================

def rpn_level(rpn):
    if rpn >= critical_threshold:
        return "Critical"
    elif rpn >= high_threshold:
        return "High"
    elif rpn >= medium_threshold:
        return "Medium"
    return "Low"


def level_color(level):
    colors = {
        "Critical": "#FF4B4B",
        "High": "#FFA15A",
        "Medium": "#F2C94C",
        "Low": "#00CC96",
    }
    return colors.get(level, "#FFFFFF")


def create_fishbone():

    fig = go.Figure()

    # Main spine
    fig.add_shape(
        type="line",
        x0=0,
        y0=0,
        x1=10,
        y1=0,
        line=dict(color="white", width=5),
    )

    # Arrow head
    fig.add_annotation(
        x=10,
        y=0,
        ax=9.2,
        ay=0,
        xref="x",
        yref="y",
        axref="x",
        ayref="y",
        showarrow=True,
        arrowhead=3,
        arrowsize=2,
        arrowwidth=4,
        arrowcolor="white",
        text="",
    )

    # Problem box
    fig.add_annotation(
        x=10.6,
        y=0,
        text=f"<b>{failure_problem}</b>",
        showarrow=False,
        font=dict(size=15, color="white"),
        bgcolor="#D62728",
        bordercolor="white",
        borderwidth=2,
        borderpad=10,
    )

    # Category positions
    category_positions = {
        "Man": (-3.5, 1),
        "Machine": (-1.2, 1),
        "Material": (1.2, 1),
        "Method": (3.5, 1),
        "Measurement": (-1.2, -1),
        "Environment": (3.5, -1),
    }

    for category, (x, y) in category_positions.items():

        color = CATEGORY_COLORS[category]

        # Main category bone
        if y > 0:
            x_end = x + 0.8
            y_end = 2.1
        else:
            x_end = x + 0.8
            y_end = -2.1

        fig.add_shape(
            type="line",
            x0=x,
            y0=y,
            x1=x_end,
            y1=y_end,
            line=dict(color=color, width=4),
        )

        # Category label
        fig.add_annotation(
            x=x_end,
            y=y_end,
            text=f"<b>{category}</b>",
            showarrow=False,
            font=dict(size=13, color=color),
            bgcolor="#1B1F2A",
            bordercolor=color,
            borderwidth=1,
            borderpad=5,
        )

        # Causes
        causes = CAUSE_DATA[category]

        display_causes = causes[:6]

        for i, cause in enumerate(display_causes):

            if y > 0:
                cy = y_end + 0.25 + (i * 0.25)
                cx = x_end + 0.1
            else:
                cy = y_end - 0.25 - (i * 0.25)
                cx = x_end + 0.1

            fig.add_annotation(
                x=cx,
                y=cy,
                text=cause,
                showarrow=False,
                font=dict(size=8, color="#DDDDDD"),
                align="left",
            )

    fig.update_layout(
        title={
            "text": "5M + 1E Fishbone Diagram – Bolt Failure",
            "font": {"size": 22},
        },
        height=700,
        paper_bgcolor="#0E1117",
        plot_bgcolor="#0E1117",
        font=dict(color="white"),
        xaxis=dict(
            range=[-5, 12],
            visible=False,
        ),
        yaxis=dict(
            range=[-4.5, 4.5],
            visible=False,
        ),
        margin=dict(l=20, r=20, t=80, b=20),
        showlegend=False,
    )

    return fig


# ============================================================
# FISHBONE DIAGRAM
# ============================================================

st.header("🐟 Ishikawa / Fishbone Diagram")

fishbone_fig = create_fishbone()
st.plotly_chart(
    fishbone_fig,
    use_container_width=True,
    config={
        "displayModeBar": True,
        "displaylogo": False,
    }
)

# ============================================================
# CATEGORY OVERVIEW
# ============================================================

st.header("5M + 1E Cause Categories")

category_cols = st.columns(6)

for col, category in zip(category_cols, CAUSE_DATA.keys()):

    with col:
        st.metric(
            label=category,
            value=len(CAUSE_DATA[category]),
        )

# ============================================================
# ROOT CAUSE ANALYSIS
# ============================================================

st.divider()
st.header("🔍 Root Cause Risk Assessment")

col1, col2 = st.columns(2)

with col1:

    selected_category = st.selectbox(
        "Select Cause Category",
        list(CAUSE_DATA.keys())
    )

with col2:

    selected_cause = st.selectbox(
        "Select Potential Cause",
        CAUSE_DATA[selected_category]
    )

st.subheader("Risk Scoring")

c1, c2, c3 = st.columns(3)

with c1:

    severity = st.slider(
        "Severity (S)",
        min_value=1,
        max_value=10,
        value=5,
        help="1 = negligible, 10 = catastrophic failure"
    )

with c2:

    occurrence = st.slider(
        "Occurrence (O)",
        min_value=1,
        max_value=10,
        value=5,
        help="1 = rare, 10 = very frequent"
    )

with c3:

    detection = st.slider(
        "Detection (D)",
        min_value=1,
        max_value=10,
        value=5,
        help="1 = almost certain detection, 10 = difficult to detect"
    )

rpn = severity * occurrence * detection
risk_level = rpn_level(rpn)

st.markdown("### Risk Priority Number")

metric1, metric2, metric3, metric4 = st.columns(4)

with metric1:
    st.metric("Severity", severity)

with metric2:
    st.metric("Occurrence", occurrence)

with metric3:
    st.metric("Detection", detection)

with metric4:
    st.metric("RPN", rpn)

st.markdown(
    f"""
    <div style="
        padding:15px;
        border-radius:10px;
        background-color:{level_color(risk_level)}22;
        border:2px solid {level_color(risk_level)};
        text-align:center;
        margin:10px 0;
    ">
        <h3 style="color:{level_color(risk_level)};">
            Risk Level: {risk_level}
        </h3>
    </div>
    """,
    unsafe_allow_html=True,
)

# ============================================================
# FAILURE EVIDENCE
# ============================================================

st.header("🔬 Failure Evidence")

evidence = st.text_area(
    "Enter inspection evidence / observations",
    placeholder=(
        "Example: Thread deformation observed, excessive preload detected, "
        "corrosion marks present, torque history unavailable..."
    ),
    height=120,
)

inspection_result = st.text_area(
    "Inspection / Test Result",
    placeholder=(
        "Example: Torque test indicates 135% of specified tightening torque."
    ),
    height=100,
)

# ============================================================
# CAPA
# ============================================================

st.header("🛠️ Corrective & Preventive Actions (CAPA)")

capa = st.text_area(
    "Recommended Corrective / Preventive Action",
    placeholder=(
        "Example: Recalibrate torque wrench, establish torque specification, "
        "introduce tightening sequence and operator training."
    ),
    height=120,
)

responsible = st.text_input(
    "Responsible Department / Person",
    value="Maintenance / Quality Engineering"
)

target_date = st.date_input(
    "Target Completion Date"
)

# ============================================================
# SAVE ANALYSIS
# ============================================================

if st.button(
    "➕ Add Cause to Analysis",
    type="primary",
    use_container_width=True,
):

    new_record = {
        "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Bolt ID": bolt_id,
        "Category": selected_category,
        "Potential Cause": selected_cause,
        "Severity": severity,
        "Occurrence": occurrence,
        "Detection": detection,
        "RPN": rpn,
        "Risk Level": risk_level,
        "Evidence": evidence,
        "Inspection Result": inspection_result,
        "Corrective / Preventive Action": capa,
        "Responsible": responsible,
        "Target Date": str(target_date),
    }

    st.session_state.analysis_data.append(new_record)

    st.success(
        f"Cause '{selected_cause}' added with RPN = {rpn} ({risk_level})."
    )

# ============================================================
# ANALYSIS TABLE
# ============================================================

st.divider()
st.header("📋 Failure Cause Register")

if st.session_state.analysis_data:

    df = pd.DataFrame(st.session_state.analysis_data)

    display_columns = [
        "Category",
        "Potential Cause",
        "Severity",
        "Occurrence",
        "Detection",
        "RPN",
        "Risk Level",
        "Responsible",
    ]

    st.dataframe(
        df[display_columns],
        use_container_width=True,
        hide_index=True,
    )

else:

    st.info(
        "No causes have been added yet. Complete the risk assessment above "
        "and click 'Add Cause to Analysis'."
    )

# ============================================================
# ANALYTICS
# ============================================================

if st.session_state.analysis_data:

    df = pd.DataFrame(st.session_state.analysis_data)

    st.divider()
    st.header("📊 Diagnostic Analytics")

    # --------------------------------------------------------
    # KPI
    # --------------------------------------------------------

    total_causes = len(df)
    critical_count = len(df[df["Risk Level"] == "Critical"])
    high_count = len(df[df["Risk Level"] == "High"])
    average_rpn = df["RPN"].mean()

    k1, k2, k3, k4 = st.columns(4)

    with k1:
        st.metric("Potential Causes", total_causes)

    with k2:
        st.metric("Critical Causes", critical_count)

    with k3:
        st.metric("High-Risk Causes", high_count)

    with k4:
        st.metric("Average RPN", f"{average_rpn:.1f}")

    # --------------------------------------------------------
    # RPN BAR CHART
    # --------------------------------------------------------

    st.subheader("RPN by Potential Cause")

    sorted_df = df.sort_values("RPN", ascending=True)

    colors = [
        level_color(level)
        for level in sorted_df["Risk Level"]
    ]

    fig_rpn = go.Figure(
        go.Bar(
            x=sorted_df["RPN"],
            y=sorted_df["Potential Cause"],
            orientation="h",
            marker_color=colors,
            text=sorted_df["RPN"],
            textposition="auto",
            hovertemplate=(
                "<b>%{y}</b><br>"
                "RPN: %{x}<br>"
                "<extra></extra>"
            ),
        )
    )

    fig_rpn.add_vline(
        x=critical_threshold,
        line_dash="dash",
        line_color="#FF4B4B",
        annotation_text="Critical",
    )

    fig_rpn.update_layout(
        height=max(400, len(df) * 45),
        paper_bgcolor="#0E1117",
        plot_bgcolor="#0E1117",
        font=dict(color="white"),
        xaxis_title="Risk Priority Number (RPN)",
        yaxis_title="Potential Cause",
    )

    st.plotly_chart(
        fig_rpn,
        use_container_width=True,
    )

    # --------------------------------------------------------
    # CATEGORY RISK
    # --------------------------------------------------------

    st.subheader("Risk Contribution by Category")

    category_risk = (
        df.groupby("Category")["RPN"]
        .sum()
        .sort_values(ascending=False)
        .reset_index()
    )

    fig_category = go.Figure(
        go.Bar(
            x=category_risk["Category"],
            y=category_risk["RPN"],
            marker_color=[
                CATEGORY_COLORS.get(x, "#636EFA")
                for x in category_risk["Category"]
            ],
            text=category_risk["RPN"],
            textposition="auto",
        )
    )

    fig_category.update_layout(
        height=450,
        paper_bgcolor="#0E1117",
        plot_bgcolor="#0E1117",
        font=dict(color="white"),
        xaxis_title="5M + 1E Category",
        yaxis_title="Total RPN",
    )

    st.plotly_chart(
        fig_category,
        use_container_width=True,
    )

    # --------------------------------------------------------
    # PARETO
    # --------------------------------------------------------

    st.subheader("Pareto Analysis of Potential Causes")

    pareto = (
        df.groupby("Potential Cause")["RPN"]
        .sum()
        .sort_values(ascending=False)
        .reset_index()
    )

    pareto["Cumulative %"] = (
        pareto["RPN"].cumsum()
        / pareto["RPN"].sum()
        * 100
    )

    fig_pareto = go.Figure()

    fig_pareto.add_trace(
        go.Bar(
            x=pareto["Potential Cause"],
            y=pareto["RPN"],
            name="RPN",
            marker_color="#636EFA",
        )
    )

    fig_pareto.add_trace(
        go.Scatter(
            x=pareto["Potential Cause"],
            y=pareto["Cumulative %"],
            name="Cumulative %",
            yaxis="y2",
            mode="lines+markers",
            line=dict(
                color="#EF553B",
                width=3,
            ),
        )
    )

    fig_pareto.update_layout(
        height=500,
        paper_bgcolor="#0E1117",
        plot_bgcolor="#0E1117",
        font=dict(color="white"),
        yaxis=dict(
            title="RPN",
        ),
        yaxis2=dict(
            title="Cumulative %",
            overlaying="y",
            side="right",
            range=[0, 110],
        ),
        xaxis=dict(
            tickangle=-45,
        ),
        legend=dict(
            orientation="h",
            y=1.1,
        ),
    )

    st.plotly_chart(
        fig_pareto,
        use_container_width=True,
    )

# ============================================================
# REPORT GENERATION
# ============================================================

st.divider()
st.header("📄 Generate Failure Analysis Report")

if st.session_state.analysis_data:

    df = pd.DataFrame(st.session_state.analysis_data)

    report_text = f"""
BOLT FAILURE ANALYSIS REPORT
============================

Failure Problem:
{failure_problem}

Bolt / Component ID:
{bolt_id}

Analyst:
{analyst}

Analysis Date:
{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

SUMMARY
-------
Total Potential Causes: {len(df)}
Critical Causes: {len(df[df["Risk Level"] == "Critical"])}
High-Risk Causes: {len(df[df["Risk Level"] == "High"])}
Average RPN: {df["RPN"].mean():.2f}

ROOT CAUSE REGISTER
-------------------

"""

    for _, row in df.iterrows():

        report_text += f"""
Category: {row["Category"]}
Potential Cause: {row["Potential Cause"]}
Severity: {row["Severity"]}
Occurrence: {row["Occurrence"]}
Detection: {row["Detection"]}
RPN: {row["RPN"]}
Risk Level: {row["Risk Level"]}

Evidence:
{row["Evidence"]}

Inspection Result:
{row["Inspection Result"]}

Corrective / Preventive Action:
{row["Corrective / Preventive Action"]}

Responsible:
{row["Responsible"]}

Target Date:
{row["Target Date"]}

----------------------------------------
"""

    st.download_button(
        label="⬇️ Download Analysis Report",
        data=report_text,
        file_name=f"{bolt_id}_bolt_failure_analysis.txt",
        mime="text/plain",
        use_container_width=True,
    )

    # Excel export
    excel_buffer = BytesIO()

    with pd.ExcelWriter(
        excel_buffer,
        engine="openpyxl"
    ) as writer:

        df.to_excel(
            writer,
            sheet_name="Failure Analysis",
            index=False,
        )

        category_summary = (
            df.groupby("Category")
            .agg(
                Total_RPN=("RPN", "sum"),
                Average_RPN=("RPN", "mean"),
                Causes=("Potential Cause", "count"),
            )
            .reset_index()
        )

        category_summary.to_excel(
            writer,
            sheet_name="Category Summary",
            index=False,
        )

    st.download_button(
        label="📊 Download Excel Analysis",
        data=excel_buffer.getvalue(),
        file_name=f"{bolt_id}_failure_analysis.xlsx",
        mime=(
            "application/vnd.openxmlformats-officedocument."
            "spreadsheetml.sheet"
        ),
        use_container_width=True,
    )

else:

    st.info(
        "Add at least one potential cause to generate a report."
    )

# ============================================================
# RESET
# ============================================================

st.divider()

if st.button(
    "🗑️ Clear All Analysis Data",
    use_container_width=True,
):

    st.session_state.analysis_data = []

    st.success("Analysis data cleared.")
    st.rerun()

# ============================================================
# FOOTER
# ============================================================

st.divider()

st.caption(
    "Mechanical Engineering Diagnostic Analytics | "
    "Bolt Failure Analysis | 5M + 1E Ishikawa Method"
)
