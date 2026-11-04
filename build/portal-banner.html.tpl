<meta charset="utf-8">
<style>
  @font-face{font-family:'Space Grotesk';font-weight:700;src:url('space-grotesk-700.woff2') format('woff2')}
  @font-face{font-family:'Manrope';font-weight:400;src:url('manrope-400.woff2') format('woff2')}
  @font-face{font-family:'JetBrains Mono';font-weight:500;src:url('jetbrains-mono-500.woff2') format('woff2')}

  *{margin:0;padding:0;box-sizing:border-box}
  html,body{width:1920px;height:250px}
  body{
    background:__BG__;
    font-family:'Manrope',sans-serif;
    position:relative;
    overflow:hidden;
    display:flex;
    align-items:center;
    justify-content:flex-end;
  }

  /* same signature as the LinkedIn cover: mint rule on the right edge */
  .edge{position:absolute;right:0;top:0;bottom:0;width:6px;background:#5DBE8E}

  /* the portal may stretch or crop the banner on narrower screens, so
     the text keeps a wide margin from the edge instead of hugging it */
  .content{padding-right:160px;text-align:right;z-index:2}

  .eyebrow{
    font-family:'JetBrains Mono',monospace;font-weight:500;
    font-size:16px;letter-spacing:.14em;text-transform:uppercase;
    color:#AFF1D0;margin-bottom:16px;
  }

  .payoff{
    font-family:'Space Grotesk',sans-serif;font-weight:700;
    font-size:40px;line-height:1.18;letter-spacing:-.015em;
    color:#FFFFFF;
  }
  .payoff em{font-style:normal;color:#AFF1D0}

  /* no page avatar covers this banner, so the graph uses the full height;
     flush left so the line enters from the edge instead of starting mid-air */
  .graph{position:absolute;left:0;top:0;height:250px;width:940px;opacity:.9}
</style>

<body>

<div class="edge"></div>

<div class="content">
  <div class="eyebrow">__EYEBROW__</div>
  <div class="payoff">__PAYOFF__</div>
</div>

<svg class="graph" viewBox="-40 0 940 250" fill="none" xmlns="http://www.w3.org/2000/svg">
  <path d="M-60 199 L130 182 L265 200 L380 132 L490 150 L600 76 L715 96 L920 30"
        stroke="#5DBE8E" stroke-opacity=".38" stroke-width="4"
        stroke-linecap="round" stroke-linejoin="round"/>
  <g fill="__BG__" stroke="#5DBE8E" stroke-width="4">
    <circle cx="380" cy="132" r="12"/>
    <circle cx="600" cy="76" r="12"/>
  </g>
  <circle cx="380" cy="132" r="5.5" fill="#5DBE8E"/>
  <circle cx="600" cy="76" r="5.5" fill="#5DBE8E"/>
  <g fill="#5DBE8E" fill-opacity=".16">
    <circle cx="130" cy="182" r="5"/>
    <circle cx="265" cy="200" r="5"/>
    <circle cx="490" cy="150" r="5"/>
    <circle cx="715" cy="96" r="5"/>
  </g>
</svg>
