import plotly.graph_objects as go
import streamlit as st


def skin():
    st.markdown(
        """<style>
 [data-testid="stHeader"]{background:transparent;height:2.2rem}
 [data-testid="stToolbarActions"],[data-testid="stAppDeployButton"],#MainMenu,footer{display:none}
 .block-container{padding:3.1rem 3.4rem 3rem;max-width:1520px}
 [data-testid=stSidebarHeader]{height:2.5rem!important;padding:0!important} [data-testid=stSidebar] hr{margin:6px 0} [data-testid=stSidebar]{min-width:260px; max-width:260px;border-right:1px solid #89938f33}
 [data-testid=stSidebarUserContent]{padding:0 1rem!important}
 [data-testid=stRadio] [role=radiogroup]{gap:2px}
 [data-testid=stRadio] label{padding:6px 10px;width:100%;border-radius:5px;cursor:pointer}
 [data-testid=stRadio] label>div:nth-child(2)>div:first-child{display:none}
 [data-testid=stRadio] label:has(input:checked){background:#15946d21;color:#15946d;font-weight:600;box-shadow:inset 3px 0 #15946d}
 [data-testid=stRadio] label:hover{background:#81908a19}
 [data-testid=stRadio] p{font-size:14px}
 [data-testid=stMetric]{border-top:1px solid #89938f55;padding:14px 0 6px}
 [data-testid=stMetricValue]{font:550 25px/1.35 -apple-system,BlinkMacSystemFont,sans-serif;letter-spacing:-.7px;font-variant-numeric:tabular-nums}
 [data-testid=stMetricLabel] p{font-size:12px;opacity:.75}
 h1{font-size:28px!important;letter-spacing:-.9px;padding:.2rem 0!important}
 h3{font-size:16px!important;letter-spacing:-.25px;padding:0!important}
 .brand{font:700 23px -apple-system,sans-serif;letter-spacing:3px;margin-bottom:10px}
 .bars{display:inline-block;color:#169972;letter-spacing:-4px;font-size:15px;margin-right:10px}
 .eyebrow{font:600 11px ui-monospace,monospace;letter-spacing:1px;color:#15946d}
 .desk{display:flex;justify-content:space-between;border-bottom:1px solid #89938f40;padding-bottom:13px;flex-wrap:wrap;gap:6px;font-size:12px}
 [data-testid=stVerticalBlockBorderWrapper]{border-radius:6px}
 @media(max-width:750px){.block-container{padding:3.3rem 1rem 2rem}}
 </style>""",
        unsafe_allow_html=True,
    )


def chart(df, title, percent=True, shift=False):
    with st.container(border=True):
        st.subheader(title)
        fig = go.Figure()
        for (name, v), color in zip(
            df.items(),
            [
                "#94a19e",
                "#14966f",
                "#bf7454",
                "#b79c54",
                "#638591",
                "#ad7681",
                "#78817b",
            ],
        ):
            fig.add_scatter(
                x=df.index,
                y=v,
                name=name.title(),
                mode="lines",
                line={"color": color, "width": 1.65},
                hovertemplate="%{y:.2%}<extra>%{fullData.name}</extra>"
                if percent
                else "%{y:.3f}<extra>%{fullData.name}</extra>",
            )
        if shift:
            fig.add_vline(
                x=350,
                line_color="#bc685b",
                line_dash="dot",
                annotation_text="Shift",
                annotation_position="top left",
            )
        fig.update_layout(
            height=335,
            margin={"l": 0, "r": 14, "t": 8, "b": 0},
            hovermode="x unified",
            legend={"orientation": "h", "y": 1.16, "x": 0},
            font={"size": 12},
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
        )
        fig.update_yaxes(
            tickformat=".0%" if percent else ".2f",
            gridcolor="rgba(129,143,137,.18)",
            zeroline=False,
            side="right",
        )
        fig.update_xaxes(showgrid=False, nticks=7)
        st.plotly_chart(
            fig,
            width="stretch",
            config={
                "displaylogo": False,
                "displayModeBar": "hover",
                "scrollZoom": False,
            },
        )


def metrics(items):
    for col, (k, v) in zip(st.columns(len(items)), items.items()):
        col.metric(k, v)


def table(df):
    st.dataframe(df.round(5), width="stretch")
