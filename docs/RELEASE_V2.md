# AFRIE 2.0.0

[Live research workstation](https://lucifer-saksham.github.io/adaptive-financial-risk-engine/) · [Technical report](https://github.com/Lucifer-Saksham/adaptive-financial-risk-engine/blob/v2.0.0/docs/V2_RESEARCH.md) · [Walkthrough](https://github.com/Lucifer-Saksham/adaptive-financial-risk-engine/blob/v2.0.0/docs/V2_GUIDE.md)

- React and TypeScript interface with ten analytical workspaces. V1 Streamlit retained.
- Three ECB FX quotes, four horizons, ten point specifications, empirical and quantile intervals, filtered states and seven management policies.
- EUR-based portfolio risk, tail backtests, attribution and 500 paired stress paths.
- Public demo uses screened transformed results. No private data or model downloads needed.

Thirty tests passed locally. The financial sample is retrospective and partially overlaps previous research. GJR-t led nine comparisons. Adaptive policies did not consistently improve forecasts. No equity coverage or point-in-time claims.

Source: European Central Bank reference rates, modified by AFRIE. See DATA_SOURCES.md. Preserve V1 with tag v1.0.0.
