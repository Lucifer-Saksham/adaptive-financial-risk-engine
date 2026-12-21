# AFRIE 2.1 · Visual review

[Before · hosted V2](v2.1/b0.jpg) · [After · V2.1](v2.1/d0.jpg)

The market strip puts three quotes in reach without leaving the current horizon. A serif heading identifies each research question, while monospaced figures align rates and dates. Fine rules separate controls from evidence. Ink blue and burnt orange distinguish series on warm paper, with a separate low-light palette.

## Browser gallery

Each link opens a full-page browser capture. The dimensions describe the viewport before scrolling. The mobile layout keeps wide data tables independently scrollable.

|Workspace|Desktop · 1440×960|Dark tablet · 820×1080|Phone · 390×844|
|---|---|---|---|
|Market intelligence|[Desktop](v2.1/d0.jpg)|[Tablet](v2.1/l0.jpg)|[Phone](v2.1/m0.jpg)|
|Volatility forecasts|[Desktop](v2.1/d1.jpg)|[Tablet](v2.1/l1.jpg)|[Phone](v2.1/m1.jpg)|
|Probability bands|[Desktop](v2.1/d2.jpg)|[Tablet](v2.1/l2.jpg)|[Phone](v2.1/m2.jpg)|
|Market regimes|[Desktop](v2.1/d3.jpg)|[Tablet](v2.1/l3.jpg)|[Phone](v2.1/m3.jpg)|
|Crisis replay|[Desktop](v2.1/d4.jpg)|[Tablet](v2.1/l4.jpg)|[Phone](v2.1/m4.jpg)|
|Model reliability|[Desktop](v2.1/d5.jpg)|[Tablet](v2.1/l5.jpg)|[Phone](v2.1/m5.jpg)|
|Adaptive policies|[Desktop](v2.1/d6.jpg)|[Tablet](v2.1/l6.jpg)|[Phone](v2.1/m6.jpg)|
|Portfolio risk|[Desktop](v2.1/d7.jpg)|[Tablet](v2.1/l7.jpg)|[Phone](v2.1/m7.jpg)|
|Stress testing|[Desktop](v2.1/d8.jpg)|[Tablet](v2.1/l8.jpg)|[Phone](v2.1/m8.jpg)|
|Research audit|[Desktop](v2.1/d9.jpg)|[Tablet](v2.1/l9.jpg)|[Phone](v2.1/m9.jpg)|

## Reading the charts

Use the arrow keys on a focused time series and the plus and minus controls for zoom. Corresponding plots share the inspection date. A date label denotes the last origin in a five-origin group. The distribution summarises grouped realised volatility, so its bins cannot reproduce individual-origin coverage. The historical replay has its own weekly time axis. Rotate a surface with the keyboard or use its numeric table. Use Cmd/Ctrl+K for navigation and Escape to dismiss the palette.

The browser review covered all ten views at three widths. Follow-up adjustments kept table labels visible during narrow-screen scrolling and removed chart entrance motion during replay. Keyboard spot checks do not constitute a formal accessibility audit.

## Design and implementation choices

[TradingView](https://www.tradingview.com/support/solutions/43000629992-how-to-sync-the-charts-of-my-layout/) informed linked inspection and [Koyfin](https://www.koyfin.com/help/charts-and-graphs/) informed the placement of chart controls. [Linear](https://linear.app/now/how-we-redesigned-the-linear-ui) and [Vercel](https://vercel.com/geist/introduction) informed the compact navigation and spacing hierarchy.

React owns the SVG plots, keyboard state and accessible tables. [D3 array](https://d3js.org/d3-array) supplies binning and tick utilities. Lightweight Charts would suit price series and ECharts would supply a larger catalogue, but both would duplicate existing plot state for this bounded snapshot. Fonts are served locally.

## Research boundary

The Python engine, tests and published data are unchanged from v2.0.0. SHA-256 of research.json is `42c056ea1051b3e14815f616436177b5d0fe9ec65bc3ec5609bd0200c109b851`. See the [retrospective study](V2_RESEARCH.md), [protocol](V2_PROTOCOL.md) and [V2 acceptance record](V2_ACCEPTANCE.md).
