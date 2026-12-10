#!/usr/bin/env python3
"""Builds the Capital website: writes complete pages into site/ (for hosting)
and an artifact/ copy whose index.html has no outer document tags (for the Claude artifact viewer)."""
import os, re, html, datetime, json

ROOT = os.path.dirname(os.path.abspath(__file__))
# When this script lives in tools/, the finished pages go into the folder above it (the repository root).
IN_TOOLS = os.path.basename(ROOT) == "tools"
SITE = os.path.dirname(ROOT) if IN_TOOLS else os.path.join(ROOT, "site")
ART = os.path.join(os.path.dirname(ROOT), ".artifact") if IN_TOOLS else os.path.join(ROOT, "artifact")
DOMAIN = "https://www.capitaloffsetservices.com"
YEAR = datetime.date.today().year
EMAIL = "stephen.lewis@capitaloffsetservices.com"
PHONE = "+44 (0)7776 226656"
EMAIL_WBR = EMAIL.replace("@", "@<wbr>")  # lets the long address break after @ on small phones

# The site icon (navy square, brass diamond) is kept as real files at the site's root - favicon.ico, favicon-192.png and
# apple-touch-icon.png - because Google Search needs an icon file it can fetch (an icon written inside the page is not used).
# Keep these file names: Google asks for a stable icon address.
ICON_LINKS = (f'<link rel="icon" href="{DOMAIN}/favicon.ico" sizes="48x48">\n'
              f'<link rel="icon" href="{DOMAIN}/favicon-192.png" type="image/png" sizes="192x192">\n'
              f'<link rel="apple-touch-icon" href="{DOMAIN}/apple-touch-icon.png">')

CSS = r"""
/* Capital Offset Services — site styles.
   Layout: left-aligned editorial grid (max 1280px). Navy page heads carrying a generated engineering-drawing
   texture; alternating white / stone sections; navy call-to-action band; deep-navy footer. One committed light look. */
:root{
  --navy:#0B1F3A; --navy-deep:#071527; --navy-mid:#13305A;
  --brass:#A4834B; --brass-light:#C9A96A; --brass-pale:#EADFC8;
  --paper:#FFFFFF; --stone:#EEF1F5; --ink:#15202E; --ink-soft:#364152; --rule:#D5DBE3;
  --on-navy:#F3F5F8; --on-navy-soft:#B9C3D1;
  --display:"Libre Caslon Text","Iowan Old Style","Palatino Linotype",Georgia,serif;
  --body:"IBM Plex Sans","Segoe UI",Helvetica,Arial,sans-serif;
  --max:1280px; --gutter:clamp(16px,4vw,40px);
  color-scheme:light;
}
*,*::before,*::after{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
body{margin:0;background:var(--paper);color:var(--ink);font-family:var(--body);font-size:17px;line-height:1.6}
img,svg,canvas{max-width:100%}
a{color:inherit}
h1,h2,h3{font-family:var(--display);font-weight:400;margin:0;text-wrap:balance;letter-spacing:-0.005em}
p{margin:0}
.wrap{max-width:var(--max);margin-inline:auto;padding-inline:var(--gutter)}
:focus-visible{outline:2px solid var(--brass);outline-offset:3px}
[id]{scroll-margin-top:96px}
.nowrap{white-space:nowrap}
[hidden]{display:none!important}
.skip{position:absolute;left:-999px;top:8px;background:var(--brass);color:var(--navy);padding:8px 12px;border-radius:2px;z-index:50}
.skip:focus{left:8px}

/* ---------- Navigation ---------- */
.nav{position:sticky;top:env(safe-area-inset-top,0px);z-index:20;background:var(--paper);border-bottom:1px solid var(--rule)}
.nav .wrap{display:flex;align-items:center;justify-content:space-between;gap:24px;min-height:76px;position:relative}
.brand{display:flex;align-items:center;gap:14px;text-decoration:none;color:var(--navy)}
.brand .mark{width:13px;height:13px;background:var(--brass);transform:rotate(45deg);flex:none}
.brand .word{font-family:var(--display);font-size:33px;line-height:1;letter-spacing:.005em;font-weight:700}
.brand .desc{font-size:13.5px;line-height:1.2;color:var(--ink-soft);padding-left:14px;border-left:1px solid var(--rule);max-width:120px}
.menu{display:flex;align-items:center;gap:22px;list-style:none;margin:0;padding:0}
.menu a{text-decoration:none;font-size:15px;font-weight:500;color:var(--ink);padding-block:6px;border-bottom:2px solid transparent;white-space:nowrap}
.menu a:hover,.menu a[aria-current="page"]{border-bottom-color:var(--brass)}
.menu .cta a{border:1.5px solid var(--brass);color:var(--navy);padding:9px 16px;border-radius:2px}
.menu .cta a:hover,.menu .cta a[aria-current="page"]{background:var(--brass);border-color:var(--brass);color:var(--navy)}
.navtoggle{display:none;background:none;border:1.5px solid var(--rule);border-radius:2px;padding:8px 10px;font:inherit;font-size:14px;color:var(--ink);cursor:pointer}
/* the header descriptor needs 1280px or more alongside the eight menu items */
@media (max-width:1279px){.nav .brand .desc{display:none}}
@media (max-width:1160px){
  .brand .desc{display:none}
  .navtoggle{display:inline-block}
  .menu{display:none;position:absolute;left:0;right:0;top:100%;flex-direction:column;align-items:stretch;gap:0;background:var(--paper);border-bottom:1px solid var(--rule);padding:8px var(--gutter) 16px;box-shadow:0 20px 30px -20px rgba(0,0,0,.3)}
  .menu.open{display:flex}
  .menu li a{display:block;padding:12px 0;border-bottom:1px solid var(--rule);white-space:normal}
  .menu .cta{margin-top:12px}
  .menu .cta a{text-align:center;border-bottom:1.5px solid var(--brass)}
}

/* ---------- Buttons ---------- */
.btn{display:inline-flex;align-items:center;justify-content:center;gap:10px;font:inherit;font-size:15.5px;font-weight:600;text-decoration:none;padding:14px 22px;border-radius:2px;border:1.5px solid transparent;cursor:pointer;transition:background-color .15s,color .15s,border-color .15s}
.btn-brass{background:var(--brass);color:var(--navy);border-color:var(--brass)}
.btn-brass:hover{background:var(--brass-light);border-color:var(--brass-light)}
.btn-ghost{background:transparent;color:#fff;border-color:rgba(255,255,255,.55)}
.btn-ghost:hover{border-color:#fff;background:rgba(255,255,255,.06)}
.btn-navy{background:var(--navy);color:#fff;border-color:var(--navy)}
.btn-navy:hover{background:var(--navy-mid);border-color:var(--navy-mid)}
.btn-outline{background:transparent;color:var(--navy);border-color:var(--navy)}
.btn-outline:hover{background:var(--navy);color:#fff}
.actions{display:flex;flex-wrap:wrap;gap:14px;margin-top:34px}

/* ---------- Hero (home) and page heads ---------- */
.hero,.pagehead{position:relative;background:linear-gradient(118deg,var(--navy-mid) 0%,var(--navy) 48%,var(--navy-deep) 100%);color:var(--on-navy);overflow:hidden;isolation:isolate}
.hero canvas,.pagehead canvas{position:absolute;inset:0;width:100%;height:100%;z-index:-1;pointer-events:none}
.hero .wrap{display:grid;grid-template-columns:minmax(0,7fr) minmax(0,5fr);gap:clamp(32px,5vw,72px);align-items:center;padding-block:clamp(56px,8vw,104px)}
.hero h1{font-size:clamp(34px,4.6vw,58px);line-height:1.12;color:#fff;max-width:15ch}
.hero .lede{margin-top:22px;font-size:clamp(17px,1.4vw,19.5px);line-height:1.6;color:var(--on-navy-soft);max-width:52ch}
.audience{margin-top:26px;font-size:14px;color:var(--on-navy-soft);display:flex;gap:10px;align-items:center}
.audience::before{content:"";width:28px;height:1px;background:var(--brass-light);flex:none}
.pagehead .wrap{padding-block:clamp(44px,6vw,80px)}
.pagehead .crumb{font-size:13.5px;color:var(--on-navy-soft);margin-bottom:18px;display:flex;gap:10px;align-items:center;flex-wrap:wrap}
.pagehead .crumb a{color:var(--on-navy-soft);text-decoration:none}
.pagehead .crumb a:hover{color:#fff}
.pagehead .crumb span::before{content:"";display:inline-block;width:14px;height:1px;background:var(--brass-light);vertical-align:middle;margin-right:10px}
.pagehead h1{font-size:clamp(32px,4vw,50px);line-height:1.12;color:#fff;max-width:18ch}
.pagehead .lede{margin-top:18px;font-size:clamp(17px,1.35vw,19px);line-height:1.6;color:var(--on-navy-soft);max-width:60ch}

/* Shortlist card (home): the one focal object */
.card{background:var(--paper);color:var(--ink);border-radius:3px;box-shadow:0 30px 60px -24px rgba(0,0,0,.55),0 0 0 1px rgba(255,255,255,.06);overflow:hidden;font-size:14px}
.card-top{display:flex;justify-content:space-between;align-items:center;padding:12px 18px;background:var(--stone);border-bottom:1px solid var(--rule);font-size:12.5px;color:var(--ink-soft);font-variant-numeric:tabular-nums}
.card-top b{font-weight:600;color:var(--navy)}
.part{padding:16px 18px 14px;border-bottom:1px solid var(--rule)}
.part-name{font-family:var(--display);font-size:19px;line-height:1.3;color:var(--navy)}
.part-meta{margin-top:6px;font-size:13px;color:var(--ink-soft)}
.cands{list-style:none;margin:0;padding:0}
.cands li{display:grid;grid-template-columns:16px 1fr auto;grid-template-areas:"mark name status" "mark why why" "mark checks checks";column-gap:12px;row-gap:3px;padding:13px 18px;border-bottom:1px solid var(--rule);align-items:start}
.cands li:last-child{border-bottom:0}
.mark{display:block;width:12px;height:12px;margin-top:5px;border:1.5px solid var(--brass);background:var(--brass);border-radius:1px;flex:none}
.cands .mark{grid-area:mark}
.mark.support{background:transparent}
.mark.partial{background:linear-gradient(90deg,var(--brass) 50%,transparent 50%)}
.mark.none{background:transparent;border-style:dashed;border-color:var(--ink-soft)}
.c-name{grid-area:name;font-weight:600;color:var(--ink)}
.c-name span{font-weight:500;color:var(--ink-soft)}
.c-name em,.sme{font-style:normal;font-size:11px;font-weight:600;color:var(--navy);background:var(--brass-pale);padding:1px 6px;border-radius:2px;margin-left:6px;vertical-align:1px}
.c-status{grid-area:status;font-size:12.5px;font-weight:500;color:var(--navy);white-space:nowrap}
.c-why{grid-area:why;font-size:13px;color:var(--ink-soft)}
.c-checks{grid-area:checks;display:flex;flex-wrap:wrap;gap:5px;margin-top:5px}
.c-checks span{font-size:11.5px;line-height:1.5;font-weight:500;color:var(--navy);background:var(--stone);border:1px solid var(--rule);padding:1px 7px;border-radius:2px;white-space:nowrap}
.c-checks .ok::before{content:"\2713";color:var(--brass);font-weight:700;margin-right:4px}
.c-checks .gap{background:transparent;border-style:dashed;border-color:var(--ink-soft);color:var(--ink-soft)}
.card-foot{padding:11px 18px;background:var(--stone);border-top:1px solid var(--rule);font-size:12px;color:var(--ink-soft);display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap}
.card-foot a{color:var(--navy);text-decoration:none;font-weight:500;border-bottom:1px solid var(--brass)}
.card .facts{margin:0;padding:4px 18px}
.card .facts div{display:grid;grid-template-columns:minmax(0,4fr) minmax(0,7fr);gap:14px;padding:14px 0;border-bottom:1px solid var(--rule);align-items:baseline}
.card .facts div:last-child{border-bottom:0}
.card .facts dt{font-weight:600;color:var(--navy);font-size:16px}
.card .facts dd{margin:0;color:var(--ink-soft);line-height:1.5}
@media (prefers-reduced-motion:no-preference){
  .cands li{opacity:0;transform:translateY(6px);animation:rise .5s ease forwards}
  .cands li:nth-child(1){animation-delay:.35s}.cands li:nth-child(2){animation-delay:.6s}.cands li:nth-child(3){animation-delay:.85s}
  @keyframes rise{to{opacity:1;transform:none}}
}
@media (max-width:900px){
  .hero .wrap{grid-template-columns:1fr}
  .hero h1{max-width:none}
  .cands li{grid-template-columns:16px 1fr;grid-template-areas:"mark name" "mark status" "mark why" "mark checks"}
  .c-status{white-space:normal}
}

/* ---------- Sections ---------- */
.section{padding-block:clamp(56px,7vw,96px)}
.section.stone{background:var(--stone)}
.section.tight{padding-block:clamp(40px,5vw,64px)}
.two{display:grid;grid-template-columns:minmax(0,4fr) minmax(0,7fr);gap:clamp(28px,5vw,80px);align-items:start}
.two h2,.h2{font-size:clamp(28px,3vw,38px);line-height:1.15;color:var(--navy)}
.h3{font-family:var(--display);font-size:24px;line-height:1.25;color:var(--navy)}
.prose{display:grid;gap:18px;max-width:64ch;font-size:17.5px;overflow-wrap:anywhere}
.prose ul,.prose ol{margin:0;padding-left:22px;display:grid;gap:10px}
.prose li::marker{color:var(--brass)}
.prose strong{font-weight:600;color:var(--navy)}
.prose .h3{margin-top:10px}
.kicker{display:block;width:44px;height:3px;background:var(--brass);margin-bottom:20px}
.sub{margin-top:14px;max-width:62ch;color:var(--ink-soft);font-size:18px}
.cols{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:clamp(24px,4vw,56px);margin-top:clamp(32px,4vw,48px)}
.cols.two-up{grid-template-columns:repeat(2,minmax(0,1fr))}
.cols.four-up{grid-template-columns:repeat(4,minmax(0,1fr))}
.col{border-top:1px solid var(--rule);padding-top:22px;min-width:0}
.col h3{font-size:23px;line-height:1.25;color:var(--navy)}
.col p{margin-top:12px;color:var(--ink-soft);font-size:17px}
.col p+p{margin-top:10px}
.steps{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:clamp(22px,3vw,40px) clamp(24px,4vw,56px);margin-top:clamp(32px,4vw,48px);counter-reset:step;list-style:none;padding:0;margin-inline:0}
.steps.two-up{grid-template-columns:repeat(2,minmax(0,1fr))}
.steps li{counter-increment:step;display:grid;grid-template-columns:auto 1fr;gap:16px;align-items:start;min-width:0}
.steps li::before{content:counter(step,decimal-leading-zero);font-family:var(--display);font-size:30px;line-height:1;color:var(--brass);padding-top:2px;min-width:2ch;font-variant-numeric:tabular-nums}
.steps b{display:block;font-weight:600;color:var(--navy);font-size:18px}
.steps p{margin-top:6px;color:var(--ink-soft);font-size:17px}
.scale{list-style:none;margin:0;padding:0;border-top:1px solid var(--rule)}
.scale li{display:grid;grid-template-columns:16px 1fr;gap:14px;padding:16px 0;border-bottom:1px solid var(--rule);align-items:start}
.scale .mark{margin-top:6px}
.scale b{display:block;font-weight:600;color:var(--navy)}
.scale span{display:block;color:var(--ink-soft);font-size:16.5px;margin-top:2px}
.note{border-left:3px solid var(--brass);background:var(--stone);padding:18px 22px;max-width:64ch;font-size:16px;color:var(--ink)}
.note b{color:var(--navy);font-weight:600}
.section.stone .note{background:var(--paper)}
.facts{list-style:none;margin:0;padding:0;border-top:1px solid var(--rule)}
.prose .facts{padding-left:0;display:block}
.facts li{display:grid;grid-template-columns:minmax(120px,180px) 1fr;gap:16px;padding:16px 0;border-bottom:1px solid var(--rule)}
.facts b{font:600 13px/1.4 var(--body);letter-spacing:.06em;text-transform:uppercase;color:var(--brass);padding-top:3px}
.exp{list-style:none;margin:clamp(28px,4vw,40px) 0 0;padding:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:28px clamp(24px,3vw,44px)}
.exp li{border-top:1px solid var(--rule);padding-top:18px;min-width:0}
.exp b{display:block;font:600 13px/1.4 var(--body);letter-spacing:.06em;text-transform:uppercase;color:var(--brass);margin-bottom:8px}
.exp span{display:block;color:var(--ink);font-size:16.5px;line-height:1.6}
@media (max-width:1100px){.exp{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:700px){.exp{grid-template-columns:1fr}}
.facts span{color:var(--ink);font-size:16.5px}
.panel{background:var(--paper);border:1px solid var(--rule);border-top:3px solid var(--brass);padding:28px;border-radius:2px}
.section.stone .panel{border-color:var(--rule);border-top-color:var(--brass)}
.panel h3{font-size:22px;color:var(--navy)}
.panel p{margin-top:10px;color:var(--ink-soft);font-size:15.5px}
.panel .big{font-family:var(--display);font-size:clamp(18px,1.6vw,21px);color:var(--navy);margin-top:16px;word-break:break-word;user-select:all}
.panel .btn{margin-top:18px}
label.pick{display:block;font:600 15px/1.4 var(--body);color:var(--navy);margin-top:18px}
select.pick{display:block;width:100%;margin-top:8px;font:500 16px/1.4 var(--body);color:var(--ink);background:#fff;border:1px solid var(--rule);border-radius:2px;padding:11px 12px;min-height:46px}
.copyrow{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin-top:16px}
.copyrow code{font:500 15px/1.4 var(--body);background:var(--stone);border:1px solid var(--rule);padding:8px 12px;border-radius:2px;user-select:all;word-break:break-all}
.copybtn{font:600 13px var(--body);background:var(--navy);color:#fff;border:0;border-radius:2px;padding:9px 12px;cursor:pointer}
.copybtn:hover{background:var(--navy-mid)}
.countries{display:flex;flex-wrap:wrap;gap:8px;margin-top:18px}
.countries span{font-size:13.5px;color:var(--navy);border:1px solid var(--rule);background:var(--paper);padding:5px 10px;border-radius:2px}
.section.stone .countries span{background:var(--paper)}
/* Offset alerts: a calm dated list of new defence sales (sources are not shown) */
.vh{position:absolute!important;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.sechead{display:flex;justify-content:space-between;align-items:flex-end;gap:16px 32px;flex-wrap:wrap}
.sechead .more{font-size:15px;font-weight:600;color:var(--navy);text-decoration:none;border-bottom:1.5px solid var(--brass);padding-bottom:2px;white-space:nowrap}
.sechead .more:hover{color:var(--brass)}
.updated{margin-top:10px;font-size:13.5px;color:var(--ink-soft)}
.alerts{list-style:none;margin:clamp(28px,4vw,40px) 0 0;padding:0;border-top:1px solid var(--rule)}
.alerts li{display:grid;grid-template-columns:minmax(140px,180px) minmax(0,1fr);gap:6px 36px;padding:22px 0;border-bottom:1px solid var(--rule)}
.a-meta{display:flex;flex-direction:column;gap:3px;padding-top:4px}
.a-meta b{font-size:12.5px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;color:var(--brass)}
.a-meta time{font-size:13.5px;color:var(--ink-soft);font-variant-numeric:tabular-nums}
.a-title{font-family:var(--display);font-size:clamp(19px,1.6vw,21px);line-height:1.32;color:var(--navy)}
.a-title a{text-decoration:none;background-image:linear-gradient(var(--brass),var(--brass));background-repeat:no-repeat;background-position:0 100%;background-size:0 1px;transition:background-size .2s}
.a-title a:hover,.a-title a:focus-visible{background-size:100% 1px}
.a-sum{margin-top:8px;color:var(--ink-soft);font-size:16.5px;max-width:72ch}
.a-src{margin-top:10px;font-size:13.5px;color:var(--ink-soft)}
.a-src a{color:var(--navy);font-weight:500;text-decoration:none;border-bottom:1px solid var(--brass)}
.a-src a:hover{color:var(--brass)}
.arrow{display:inline-block;margin-left:3px;font-family:var(--body);font-size:.85em;color:var(--brass)}
@media (max-width:700px){
  .alerts li{grid-template-columns:1fr}
  .a-meta{flex-direction:row;gap:10px;align-items:baseline;padding-top:0}
  .a-meta time::before{content:"·";margin-right:10px;color:var(--rule)}
}
@media (max-width:900px){
  .two{grid-template-columns:1fr}
  .cols,.cols.two-up,.cols.four-up,.steps,.steps.two-up{grid-template-columns:1fr}
  .facts li{grid-template-columns:1fr;gap:4px}
}
@media (min-width:901px) and (max-width:1100px){
  .cols,.cols.four-up,.steps{grid-template-columns:repeat(2,minmax(0,1fr))}
}
.col .meta{display:block;font:600 12.5px/1.3 var(--body);letter-spacing:.09em;text-transform:uppercase;color:var(--brass);margin-bottom:10px}
.panel .actions{margin-top:22px;gap:12px}
.panel .actions .btn{margin-top:0}
.pagehead .actions{margin-top:30px}

/* ---------- Training page ---------- */
.figs{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:24px clamp(16px,2.4vw,32px)}
.figs li{border-top:1px solid var(--rule);padding-top:16px;min-width:0}
.figs b{display:block;font-family:var(--display);font-weight:400;font-size:clamp(38px,3.6vw,50px);line-height:1;color:var(--navy);font-variant-numeric:lining-nums}
.figs span{display:block;margin-top:10px;font-size:15.5px;line-height:1.45;color:var(--ink-soft)}
@media (max-width:1100px){.figs{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media (max-width:560px){.figs{grid-template-columns:repeat(2,minmax(0,1fr))}}
.steps.four-up{grid-template-columns:repeat(4,minmax(0,1fr))}
@media (min-width:901px) and (max-width:1100px){.steps.four-up{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:900px){.steps.four-up{grid-template-columns:1fr}}
.dlist{list-style:none;margin:0;padding:0;display:grid;gap:10px}
.dlist li{position:relative;padding-left:22px;font-size:16.5px;line-height:1.55;color:var(--ink)}
.dlist li::before{content:"";position:absolute;left:2px;top:.62em;width:7px;height:7px;background:var(--brass);transform:rotate(45deg)}
.col .dlist{margin-top:16px}
/* the offset life cycle, module by module */
.path{list-style:none;margin:clamp(32px,4vw,44px) 0 0;padding:0;display:grid;grid-template-columns:repeat(7,minmax(0,1fr))}
.path li{position:relative;padding:30px 14px 0 0;min-width:0}
.path li::before{content:"";position:absolute;left:1px;top:3px;width:12px;height:12px;background:var(--brass);transform:rotate(45deg)}
.path li::after{content:"";position:absolute;left:26px;right:10px;top:9px;height:1px;background:var(--brass-light)}
.path li:last-child::after{display:none}
.path .pm{display:block;font:600 12px/1.3 var(--body);letter-spacing:.08em;text-transform:uppercase;color:var(--brass)}
.path b{display:block;margin-top:6px;font-family:var(--display);font-weight:400;font-size:19px;line-height:1.25;color:var(--navy)}
@media (max-width:1000px){
  .path{grid-template-columns:1fr}
  .path li{padding:0 0 18px 34px}
  .path li::before{top:5px}
  .path li::after{left:7px;right:auto;top:24px;bottom:2px;width:1px;height:auto}
  .path b{margin-top:2px}
}
/* modules: one card each, opened for detail */
.modhead{display:flex;justify-content:space-between;align-items:baseline;gap:12px 24px;flex-wrap:wrap;margin-top:clamp(36px,4.5vw,52px)}
.modnote{font-size:15.5px;color:var(--ink-soft)}
.linkbtn{font:600 15px var(--body);color:var(--navy);background:none;border:0;border-bottom:1.5px solid var(--brass);padding:0 0 2px;cursor:pointer}
.linkbtn:hover{color:var(--brass)}
.mods{display:grid;gap:10px;margin-top:16px}
.mod{background:var(--paper);border:1px solid var(--rule);border-radius:2px}
.mod[open]{box-shadow:inset 3px 0 0 var(--brass)}
.mod summary{list-style:none;cursor:pointer;display:grid;grid-template-columns:150px minmax(0,1fr) 22px;gap:4px 24px;align-items:start;padding:22px clamp(18px,2.6vw,30px)}
.mod summary::-webkit-details-marker{display:none}
.mod summary:hover .mtitle{color:var(--navy-mid)}
.mnum{font:600 12.5px/1.3 var(--body);letter-spacing:.09em;text-transform:uppercase;color:var(--brass);padding-top:7px}
.mhead{min-width:0}
.mtitle{font-size:clamp(21px,2vw,25px);line-height:1.25;color:var(--navy)}
.mq{display:block;margin-top:6px;font-size:16.5px;color:var(--ink-soft)}
.mtog{position:relative;width:22px;height:22px;margin-top:5px}
.mtog::before,.mtog::after{content:"";position:absolute;left:4px;right:4px;top:10px;height:2px;background:var(--brass);transition:transform .2s}
.mtog::after{transform:rotate(90deg)}
.mod[open] .mtog::after{transform:rotate(0deg)}
.mbody{display:grid;grid-template-columns:minmax(0,7fr) minmax(0,5fr);gap:22px clamp(24px,4vw,56px);padding:0 clamp(18px,2.6vw,30px) 26px calc(174px + clamp(18px,2.6vw,30px))}
.mbody h4{margin:0 0 12px;font:600 12.5px/1.3 var(--body);letter-spacing:.09em;text-transform:uppercase;color:var(--ink-soft)}
.mfacts{margin:0;display:grid;gap:12px}
.mfacts div{border-top:1px solid var(--rule);padding-top:10px}
.mfacts dt{font:600 12.5px/1.3 var(--body);letter-spacing:.09em;text-transform:uppercase;color:var(--brass)}
.mfacts dd{margin:4px 0 0;font-size:16.5px;line-height:1.5;color:var(--navy)}
@media (max-width:900px){
  .mod summary{grid-template-columns:minmax(0,1fr) 22px;row-gap:8px}
  .mnum{grid-column:1;grid-row:1;padding-top:2px}
  .mtog{grid-column:2;grid-row:1;margin-top:0}
  .mhead{grid-column:1 / -1;grid-row:2}
  .mbody{grid-template-columns:1fr;padding-left:clamp(18px,2.6vw,30px)}
}
/* the capstone: a navy feature section */
.section.navy{background:linear-gradient(118deg,var(--navy-mid) 0%,var(--navy) 50%,var(--navy-deep) 100%);color:var(--on-navy)}
.section.navy h2{color:#fff}
.section.navy .sub{color:var(--on-navy-soft)}
.section.navy .prose{color:var(--on-navy)}
.section.navy .facts{border-top-color:rgba(255,255,255,.18);margin-top:8px}
.section.navy .facts li{border-bottom-color:rgba(255,255,255,.18)}
.section.navy .facts b{color:var(--brass-light)}
.section.navy .facts span{color:var(--on-navy)}
/* the two formats */
.sched{list-style:none;margin:18px 0 0;padding:0;border-top:1px solid var(--rule)}
.sched li{display:grid;grid-template-columns:minmax(92px,120px) minmax(0,1fr);gap:12px;padding:10px 0;border-bottom:1px solid var(--rule);font-size:16px}
.sched b{font-weight:600;color:var(--navy)}
.sched span{color:var(--ink-soft)}
/* the self-test: one question at a time once the script runs; all questions with answers if it does not */
.quiz{background:var(--paper);border:1px solid var(--rule);border-top:3px solid var(--brass);border-radius:2px;padding:clamp(20px,3vw,32px);min-width:0}
.qtop{display:flex;justify-content:space-between;gap:12px;font:600 12.5px/1.3 var(--body);letter-spacing:.09em;text-transform:uppercase;color:var(--brass);margin-bottom:16px}
.qtally{color:var(--ink-soft)}
.qlist{list-style:none;margin:0;padding:0}
.q+.q{margin-top:28px;padding-top:24px;border-top:1px solid var(--rule)}
.quiz.js .q{display:none}
.quiz.js .q.current{display:block;margin-top:0;padding-top:0;border-top:0}
.qtext{font-family:var(--display);font-size:clamp(19px,1.7vw,22px);line-height:1.38;color:var(--navy)}
.qtext:focus{outline:none}
.opts{list-style:none;margin:18px 0 0;padding:0;display:grid;gap:10px}
.opt{display:grid;grid-template-columns:28px minmax(0,1fr);gap:12px;align-items:center;width:100%;text-align:left;font:inherit;font-size:16.5px;line-height:1.45;color:var(--ink);background:var(--paper);border:1.5px solid var(--rule);border-radius:2px;padding:11px 14px;cursor:pointer;transition:border-color .15s,background-color .15s}
.opt:hover:not(:disabled){border-color:var(--navy)}
.opt:disabled{cursor:default;color:var(--ink)}
.opt .ol{display:flex;align-items:center;justify-content:center;width:28px;height:28px;border:1.5px solid var(--rule);border-radius:50%;font:600 13px/1 var(--body);color:var(--navy);background:var(--paper)}
.opt.right{border-color:#2E6B4F;background:#EEF5F1}
.opt.right .ol{background:#2E6B4F;border-color:#2E6B4F;color:#fff}
.opt.wrong{border-color:#A33D2F;background:#FBEFEC}
.opt.wrong .ol{background:#A33D2F;border-color:#A33D2F;color:#fff}
.why{margin-top:16px;padding:14px 16px;background:var(--stone);border-left:3px solid var(--brass);font-size:16px;line-height:1.55;color:var(--ink)}
.why b{color:var(--navy);font-weight:600}
.quiz.js .why{display:none}
.quiz.js .q.answered .why{display:block}
.qnav{margin-top:20px;display:flex;justify-content:flex-end}
.qbig{font-family:var(--display);font-size:clamp(26px,2.6vw,32px);line-height:1.2;color:var(--navy)}
.qmsg{margin-top:10px;font-size:17px;color:var(--ink-soft)}
.qresult .actions{margin-top:22px}
.qresult:focus{outline:none}
/* New-page notice: a navy strip under the header on the home page, above the sales wire (added 8 Dec 2026 for the Early Market Engagement guide) */
.notice{background:var(--navy);border-bottom:1px solid var(--navy-deep)}
.notice a{display:block;text-decoration:none;color:var(--on-navy)}
.notice .wrap{display:flex;align-items:center;flex-wrap:wrap;gap:6px 18px;min-height:54px;padding-block:11px}
.notice .label{font:600 12px/1.3 var(--body);letter-spacing:.1em;text-transform:uppercase;color:var(--brass-light);white-space:nowrap;display:flex;align-items:center;gap:9px}
.notice .label::before{content:"";width:7px;height:7px;background:var(--brass-light);transform:rotate(45deg)}
.notice .text{font-size:16px;line-height:1.4;font-weight:500;color:var(--on-navy)}
.notice .go{font-size:15px;font-weight:600;color:var(--brass-light);white-space:nowrap}
.notice a:hover .text,.notice a:focus-visible .text{text-decoration:underline;text-decoration-color:var(--brass-light);text-underline-offset:3px}
/* Offset wire: a thin strip under the header on the home page. One item at a time, fading to the next; pauses on hover; still with reduced motion */
.wire{background:var(--stone);border-bottom:1px solid var(--rule)}
.wire .wrap{display:grid;grid-template-columns:auto minmax(0,1fr) auto;align-items:center;gap:18px;min-height:46px;padding-block:7px}
.wire .label{font:600 12px/1.3 var(--body);letter-spacing:.1em;text-transform:uppercase;color:var(--brass);white-space:nowrap;display:flex;align-items:center;gap:9px}
.wire .label::before{content:"";width:7px;height:7px;background:var(--brass);transform:rotate(45deg)}
.wire .item{min-width:0;font-size:15px;line-height:1.4;color:var(--ink);transition:opacity .45s ease}
.wire .item.out{opacity:0}
.wire .item a{display:block;text-decoration:none;color:inherit;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.wire .item a:hover .w-title{border-bottom-color:var(--brass)}
.wire .w-country{font-weight:600;letter-spacing:.06em;text-transform:uppercase;font-size:12.5px;color:var(--navy)}
.wire .w-date{color:var(--ink-soft);font-size:13.5px;font-variant-numeric:tabular-nums;margin:0 10px}
.wire .w-date::before{content:"·";margin-right:10px;color:var(--brass)}
.wire .w-title{border-bottom:1px solid transparent;transition:border-color .15s}
.wire .ctl{display:flex;align-items:center;gap:4px;white-space:nowrap}
.wire .ctl button{font:inherit;font-size:15px;line-height:1;color:var(--navy);background:transparent;border:1px solid var(--rule);border-radius:2px;width:30px;height:30px;cursor:pointer}
.wire .ctl button:hover{border-color:var(--brass);color:var(--brass)}
.wire .ctl .count{font-size:12.5px;color:var(--ink-soft);font-variant-numeric:tabular-nums;margin:0 8px}
.wire .ctl .all{font-size:13.5px;font-weight:600;color:var(--navy);text-decoration:none;border-bottom:1.5px solid var(--brass);margin-left:10px;padding-bottom:1px}
.wire .ctl .all:hover{color:var(--brass)}
@media (max-width:700px){
  .wire .wrap{grid-template-columns:minmax(0,1fr) auto;row-gap:4px}
  .wire .label{display:none}
  .wire .item a{white-space:normal;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical}
  .wire .ctl .all,.wire .ctl .count{display:none}
}
/* Home panel: the newest alerts as cards, three across */
.agrid{list-style:none;margin:clamp(28px,4vw,40px) 0 0;padding:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:0 clamp(24px,3vw,44px)}
.agrid li{border-top:1px solid var(--rule);padding:20px 0 26px;min-width:0;display:flex;flex-direction:column}
.agrid .a-eyebrow{display:flex;align-items:baseline;flex-wrap:wrap;gap:4px 10px;font-size:12.5px}
.agrid .a-eyebrow b{font-weight:600;letter-spacing:.06em;text-transform:uppercase;color:var(--brass)}
.agrid .a-eyebrow time{color:var(--ink-soft);font-size:13.5px;font-variant-numeric:tabular-nums}
.agrid .a-title{margin-top:10px;font-size:clamp(18px,1.5vw,20px);line-height:1.32}
.agrid .a-sum{margin-top:8px;font-size:15.5px;line-height:1.55;display:-webkit-box;-webkit-line-clamp:4;-webkit-box-orient:vertical;overflow:hidden}
.agrid .a-src{margin-top:auto;padding-top:12px;font-size:13px}
.tag{display:inline-block;font:600 11px/1.5 var(--body);letter-spacing:.06em;text-transform:uppercase;color:var(--navy);background:var(--brass-pale);padding:0 7px;border-radius:2px;vertical-align:1px}
@media (max-width:1100px){.agrid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:700px){.agrid{grid-template-columns:1fr}}
/* Alerts page: items grouped by the week they were added */
.week{margin-top:clamp(32px,4vw,48px)}
.week:first-of-type{margin-top:clamp(24px,3vw,32px)}
.week>h3{font:600 13px/1.4 var(--body);letter-spacing:.09em;text-transform:uppercase;color:var(--brass);padding-bottom:12px;border-bottom:2px solid var(--brass);display:flex;justify-content:space-between;gap:16px;flex-wrap:wrap}
.week>h3 span{font-weight:500;letter-spacing:0;text-transform:none;color:var(--ink-soft)}
.week .alerts{margin-top:0;border-top:0}
.retain{margin-top:28px;max-width:72ch;font-size:15px;color:var(--ink-soft)}

/* ---------- Course modules (training page) ---------- */
.modules{list-style:none;margin:clamp(32px,4vw,48px) 0 0;padding:0;border-top:1px solid var(--rule)}
.modules>li{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,7fr);gap:16px clamp(24px,5vw,80px);padding:clamp(26px,3vw,36px) 0;border-bottom:1px solid var(--rule)}
.modules .num{display:block;font:600 12.5px/1.3 var(--body);letter-spacing:.09em;text-transform:uppercase;color:var(--brass);margin-bottom:12px}
.modules h3{font-size:clamp(22px,2.1vw,26px);line-height:1.25;color:var(--navy)}
.modules .focus{margin-top:10px;color:var(--ink-soft);font-size:16px;max-width:44ch}
.modules ul{list-style:none;margin:0;padding:0;display:grid;gap:14px}
.modules ul li{position:relative;padding-left:22px;font-size:16px;color:var(--ink-soft)}
.modules ul li::before{content:"";position:absolute;left:2px;top:.62em;width:7px;height:7px;background:var(--brass);transform:rotate(45deg)}
.modules ul b{font-weight:600;color:var(--navy)}
@media (max-width:900px){.modules>li{grid-template-columns:1fr}}

/* ---------- Call to action band ---------- */
.band{background:var(--navy);color:var(--on-navy);border-top:4px solid var(--brass)}
.band .wrap{display:grid;grid-template-columns:minmax(0,7fr) minmax(0,5fr);gap:32px;align-items:center;padding-block:clamp(48px,6vw,80px)}
.band h2{font-size:clamp(26px,2.8vw,36px);line-height:1.2;color:#fff}
.band p{margin-top:12px;color:var(--on-navy-soft);max-width:54ch}
.band .actions{margin-top:0;justify-content:flex-end}
@media (max-width:900px){.band .wrap{grid-template-columns:1fr}.band .actions{justify-content:flex-start}}

/* ---------- Footer ---------- */
.foot{background:var(--navy-deep);color:var(--on-navy-soft);font-size:14px}
.foot .wrap{display:grid;grid-template-columns:minmax(0,5fr) repeat(3,minmax(0,2fr));gap:32px;padding-block:48px 28px}
.foot .brand{color:#fff}
.foot .brand .desc{color:var(--on-navy-soft);border-left-color:rgba(255,255,255,.2)}
.foot h4{margin:0 0 12px;font:600 13px/1.4 var(--body);color:#fff;letter-spacing:.02em}
.foot ul{list-style:none;margin:0;padding:0;display:grid;gap:8px}
.foot a{text-decoration:none;color:var(--on-navy-soft)}
.foot a:hover{color:#fff}
.foot .contact{margin-top:18px;max-width:38ch;line-height:1.7}
.foot .contact span{display:block;color:#fff;user-select:all}
.foot .contact a.li{display:inline-block;margin-top:6px;color:var(--brass-light)}
.legal{border-top:1px solid rgba(255,255,255,.12)}
.legal .wrap{display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px 24px;padding-block:18px;font-size:13px}
@media (max-width:900px){.foot .wrap{grid-template-columns:1fr 1fr}.foot .wrap>:first-child{grid-column:1/-1}}
@media (max-width:520px){.foot .wrap{grid-template-columns:1fr}}
"""

JS = r"""
(function(){
  // Menu
  var t=document.getElementById('navtoggle'),m=document.getElementById('menu');
  if(t&&m){t.addEventListener('click',function(){var o=m.classList.toggle('open');t.setAttribute('aria-expanded',o?'true':'false');});
    m.addEventListener('click',function(e){if(e.target.tagName==='A'){m.classList.remove('open');t.setAttribute('aria-expanded','false');}});}

  // Copy buttons
  Array.prototype.forEach.call(document.querySelectorAll('[data-copy]'),function(b){
    b.addEventListener('click',function(){
      var v=b.getAttribute('data-copy'),label=b.textContent;
      function done(ok){b.textContent=ok?'Copied':'Select and copy';setTimeout(function(){b.textContent=label;},1800);}
      if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(v).then(function(){done(true)},function(){done(false)});}
      else{done(false);}
    });
  });


  // Training page: open or close every module at once, and open a module named in the address
  var ea=document.getElementById('expandall'),mods=document.querySelectorAll('details.mod');
  if(ea&&mods.length){
    ea.hidden=false;
    ea.addEventListener('click',function(){
      var o=ea.getAttribute('aria-expanded')!=='true';
      Array.prototype.forEach.call(mods,function(d){d.open=o;});
      ea.setAttribute('aria-expanded',o?'true':'false');
      ea.textContent=o?'Close all modules':'Open all modules';
    });
  }
  if(/^#module-\d$/.test(location.hash)){var md=document.querySelector(location.hash);if(md)md.open=true;}

  // Training page: the self-test, one question at a time (in its own scope, so its names cannot clash with other page scripts)
  (function(){
    var qz=document.getElementById('quiz');
    if(!qz)return;
    var each=Array.prototype.forEach,qs=qz.querySelectorAll('.q'),total=qs.length,cur=0,score=0,
        list=qz.querySelector('.qlist'),nav=qz.querySelector('.qnav'),next=qz.querySelector('.qnext'),
        res=qz.querySelector('.qresult'),cnt=qz.querySelector('.qcount'),tally=qz.querySelector('.qtally'),
        live=qz.querySelector('.qlive');
    qz.classList.add('js');
    // Bring the top of the quiz into view below the sticky header, then move focus without a second jump
    var nb=document.querySelector('.nav');
    var bring=function(el){
      var off=(nb?nb.getBoundingClientRect().bottom:0)+16,top=qz.getBoundingClientRect().top;
      if(top<off||top>window.innerHeight/3)window.scrollBy(0,top-off);
      try{el.focus({preventScroll:true});}catch(e){el.focus();}
    };
    var show=function(i){
      each.call(qs,function(q,k){q.classList.toggle('current',k===i);});
      cnt.textContent='Question '+(i+1)+' of '+total;nav.hidden=true;
    };
    var reset=function(){
      cur=0;score=0;tally.textContent='';res.hidden=true;list.hidden=false;
      each.call(qs,function(q){
        q.classList.remove('answered');
        var v=q.querySelector('.verdict');v.textContent=v.getAttribute('data-label');
        each.call(q.querySelectorAll('.opt'),function(b){b.disabled=false;b.classList.remove('right','wrong');});
      });
      show(0);
    };
    each.call(qs,function(q){
      var ans=+q.getAttribute('data-answer'),v=q.querySelector('.verdict'),ex=q.querySelector('.expl');
      v.setAttribute('data-label',v.textContent);
      q.addEventListener('click',function(e){
        var b=e.target.closest?e.target.closest('.opt'):null;
        if(!b||q.classList.contains('answered'))return;
        var ok=(+b.getAttribute('data-i'))===ans;
        q.classList.add('answered');
        each.call(q.querySelectorAll('.opt'),function(x,k){x.disabled=true;if(k===ans)x.classList.add('right');});
        if(ok){score++;}else{b.classList.add('wrong');}
        v.textContent=ok?'Correct.':'Not quite. '+v.getAttribute('data-label');
        tally.textContent=score+' correct';
        live.textContent=v.textContent+' '+ex.textContent;
        next.textContent=cur===total-1?'See your score':'Next question';
        nav.hidden=false;next.focus();
      });
    });
    next.addEventListener('click',function(){
      if(cur<total-1){cur++;show(cur);bring(qs[cur].querySelector('.qtext'));return;}
      list.hidden=true;nav.hidden=true;cnt.textContent='Your result';
      var band=score===total?'top':(score>=total-2?'mid':'low');
      res.querySelector('.qbig').textContent='You scored '+score+' out of '+total+'.';
      each.call(res.querySelectorAll('.qmsg'),function(p){p.hidden=p.getAttribute('data-band')!==band;});
      res.hidden=false;bring(res);
    });
    qz.querySelector('.qagain').addEventListener('click',function(){reset();bring(qs[0].querySelector('.qtext'));});
    reset();
  })();
  // Offset wire: one headline at a time. Fades to the next every 7 seconds; pauses while hovered or focused;
  // with reduced motion it stays on the newest item and the arrows still work.
  var wire=document.getElementById('wire');
  if(wire){
    var data=[];try{data=JSON.parse(wire.getAttribute('data-items')||'[]');}catch(e){}
    var slot=wire.querySelector('.item'),cnt=wire.querySelector('.count'),i=0,timer=null,paused=false;
    var still=window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    function render(){var d=data[i];if(!d)return;
      slot.innerHTML='<a href="'+d.href+'"><span class="w-country">'+d.country+'</span><span class="w-date">'+d.date+'</span><span class="w-title">'+d.title+'</span></a>';
      if(cnt)cnt.textContent=(i+1)+' / '+data.length;}
    function show(n){i=(n+data.length)%data.length;
      if(still){render();return;}
      slot.classList.add('out');setTimeout(function(){render();slot.classList.remove('out');},450);}
    function start(){if(still||data.length<2)return;stop();timer=setInterval(function(){if(!paused)show(i+1);},7000);}
    function stop(){if(timer){clearInterval(timer);timer=null;}}
    if(data.length){render();start();}
    var prev=wire.querySelector('[data-prev]'),next=wire.querySelector('[data-next]');
    if(prev)prev.addEventListener('click',function(){show(i-1);start();});
    if(next)next.addEventListener('click',function(){show(i+1);start();});
    wire.addEventListener('mouseenter',function(){paused=true;});wire.addEventListener('mouseleave',function(){paused=false;});
    wire.addEventListener('focusin',function(){paused=true;});wire.addEventListener('focusout',function(){paused=false;});
    document.addEventListener('visibilitychange',function(){if(document.hidden)stop();else start();});
  }

  // Engineering-drawing texture behind navy heads (generated, deterministic)
  var c=document.getElementById('drawing');if(!c)return;
  var hero=c.parentNode,light=hero.classList.contains('pagehead');
  function draw(){
    var W=hero.clientWidth,H=hero.clientHeight,dpr=Math.min(window.devicePixelRatio||1,2);
    c.width=Math.round(W*dpr);c.height=Math.round(H*dpr);
    var g=c.getContext('2d');g.setTransform(dpr,0,0,dpr,0,0);g.clearRect(0,0,W,H);
    var brass='201,169,106',white='255,255,255',k=light?0.7:1;
    var minor=24,major=120;
    g.lineWidth=1;
    for(var x=0.5;x<W;x+=minor){g.strokeStyle='rgba('+white+','+(((x-0.5)%major)<1?0.075:0.032)+')';g.beginPath();g.moveTo(x,0);g.lineTo(x,H);g.stroke();}
    for(var y=0.5;y<H;y+=minor){g.strokeStyle='rgba('+white+','+(((y-0.5)%major)<1?0.075:0.032)+')';g.beginPath();g.moveTo(0,y);g.lineTo(W,y);g.stroke();}
    var s=Math.max(0.6,Math.min(1,W/1200))*(light?0.75:1);
    var cx=W*(W>900?(light?0.82:0.74):0.5),cy=H*(W>900?0.5:0.3);
    function ring(r,a,w){g.strokeStyle='rgba('+brass+','+(a*k)+')';g.lineWidth=w||1;g.beginPath();g.arc(cx,cy,r*s,0,Math.PI*2);g.stroke();}
    ring(112,0.3,1.2);ring(180,0.2);ring(262,0.16);ring(348,0.13);ring(440,0.08);
    g.strokeStyle='rgba('+brass+','+(0.16*k)+')';g.lineWidth=1;
    for(var i=0;i<36;i++){var ang=i*Math.PI/18,r1=(i%3?338:326)*s,r2=348*s;g.beginPath();g.moveTo(cx+Math.cos(ang)*r1,cy+Math.sin(ang)*r1);g.lineTo(cx+Math.cos(ang)*r2,cy+Math.sin(ang)*r2);g.stroke();}
    for(var j=0;j<12;j++){var a2=j*Math.PI/6,bx=cx+Math.cos(a2)*220*s,by=cy+Math.sin(a2)*220*s;g.strokeStyle='rgba('+brass+','+(0.2*k)+')';g.beginPath();g.arc(bx,by,9*s,0,Math.PI*2);g.stroke();g.beginPath();g.moveTo(bx-13*s,by);g.lineTo(bx+13*s,by);g.moveTo(bx,by-13*s);g.lineTo(bx,by+13*s);g.strokeStyle='rgba('+brass+','+(0.12*k)+')';g.stroke();}
    g.setLineDash([22,6,4,6]);g.strokeStyle='rgba('+brass+','+(0.18*k)+')';g.lineWidth=1;
    g.beginPath();g.moveTo(cx-470*s,cy+0.5);g.lineTo(cx+470*s,cy+0.5);g.stroke();
    g.beginPath();g.moveTo(cx+0.5,Math.max(0,cy-470*s));g.lineTo(cx+0.5,Math.min(H,cy+470*s));g.stroke();
    g.setLineDash([]);
    if(light)return;
    var dy=cy+392*s,x1=cx-262*s,x2=cx+262*s;
    g.strokeStyle='rgba('+brass+',0.3)';g.lineWidth=1;
    g.beginPath();g.moveTo(x1,cy);g.lineTo(x1,dy+10);g.moveTo(x2,cy);g.lineTo(x2,dy+10);g.stroke();
    g.beginPath();g.moveTo(x1,dy+0.5);g.lineTo(x2,dy+0.5);g.stroke();
    function arrow(x,dir){g.fillStyle='rgba('+brass+',0.35)';g.beginPath();g.moveTo(x,dy+0.5);g.lineTo(x+dir*11,dy-3);g.lineTo(x+dir*11,dy+4);g.closePath();g.fill();}
    arrow(x1,1);arrow(x2,-1);
    g.fillStyle='rgba('+brass+',0.42)';g.font='500 11px "IBM Plex Sans", Helvetica, Arial, sans-serif';g.textAlign='center';g.fillText('Ø 524',cx,dy-6);
    g.save();g.beginPath();g.moveTo(cx,cy);g.arc(cx,cy,180*s,Math.PI,Math.PI*1.5);g.closePath();g.clip();
    g.strokeStyle='rgba('+brass+',0.1)';g.lineWidth=1;
    for(var q=-400;q<400;q+=11){g.beginPath();g.moveTo(cx+q*s,cy-200*s);g.lineTo(cx+(q+200)*s,cy);g.stroke();}
    g.restore();
    if(W<900)return;
    var tbx=Math.max(16,W*0.04),tby=H-58;
    g.strokeStyle='rgba('+brass+',0.22)';g.lineWidth=1;g.strokeRect(tbx+0.5,tby+0.5,176,40);
    g.beginPath();g.moveTo(tbx+0.5,tby+20.5);g.lineTo(tbx+176.5,tby+20.5);g.moveTo(tbx+88.5,tby+0.5);g.lineTo(tbx+88.5,tby+40.5);g.stroke();
    g.fillStyle='rgba('+brass+',0.4)';g.font='500 9.5px "IBM Plex Sans", Helvetica, Arial, sans-serif';g.textAlign='left';
    g.fillText('SHEET 1 OF 1',tbx+8,tby+14);g.fillText('SCALE 1:2',tbx+96,tby+14);g.fillText('GIMBAL ASSY',tbx+8,tby+34);g.fillText('REV B',tbx+96,tby+34);
  }
  var tm;function onresize(){clearTimeout(tm);tm=setTimeout(draw,120);}
  draw();window.addEventListener('resize',onresize);
  if(document.fonts&&document.fonts.ready){document.fonts.ready.then(draw);}
})();
"""

# ---------------------------------------------------------------- navigation
# Menu in order of earning power (8 Dec 2026): paid services first, then the course, then free guidance.
NAV = [
    ("services.html", "Services"),
    ("early-market-engagement.html", "For UK suppliers"),
    ("uk-offset-policy.html", "UK Offset Policy"),
    ("training.html", "Training"),
    ("policy-papers.html", "Policy papers"),
    ("offset-alerts.html", "Defence sales alerts"),
    ("about.html", "About"),
]

def brand(cls=""):
    return (f'<a class="brand{cls}" href="index.html" aria-label="Capital Services, home">'
            '<span class="mark" aria-hidden="true"></span><span class="word">Capital</span>'
            '<span class="desc">Services</span></a>')

def nav(current):
    items = []
    for href, label in NAV:
        cur = ' aria-current="page"' if href == current else ""
        items.append(f'<li><a href="{href}"{cur}>{label}</a></li>')
    cur = ' aria-current="page"' if current == "contact.html" else ""
    items.append(f'<li class="cta"><a href="contact.html"{cur}>Contact</a></li>')
    return ('<a class="skip" href="#main">Skip to content</a>\n<header class="nav"><div class="wrap">' + brand() +
            '<button class="navtoggle" id="navtoggle" type="button" aria-expanded="false" aria-controls="menu">Menu</button>'
            '<ul class="menu" id="menu">' + "".join(items) + '</ul></div></header>')

FOOTER = f"""
<footer class="foot" id="contact">
  <div class="wrap">
    <div>
      {brand()}
      <p class="contact">Based in London, United Kingdom. Meetings by appointment.<br><span>{EMAIL}</span><span>{PHONE}</span><a class="li" href="https://www.linkedin.com/in/stephen-lewis-b9716413" rel="noopener">Stephen Lewis on LinkedIn</a></p>
    </div>
    <div><h4>Guidance and alerts</h4><ul><li><a href="uk-offset-policy.html">UK Offset Policy</a></li><li><a href="industrial-participation.html">About UK offset</a></li><li><a href="defence-finance-strategy.html">Defence Finance and Investment Strategy</a></li><li><a href="early-market-engagement.html">Early Market Engagement Playbook</a></li><li><a href="uk-defence-spending.html">UK defence spending</a></li><li><a href="policy-papers.html">Policy papers</a></li><li><a href="official-updates.html">Official updates</a></li><li><a href="offset-alerts.html">Defence sales alerts</a></li></ul></div>
    <div><h4>Course</h4><ul><li><a href="training.html">Industrial participation course</a></li></ul></div>
    <div><h4>Company</h4><ul><li><a href="services.html">Services</a></li><li><a href="about.html">About Capital Services</a></li><li><a href="advisory.html">Offset advisory (Constructive Edge)</a></li><li><a href="compliance.html">Compliance and ethics</a></li><li><a href="contact.html">Contact</a></li></ul></div>
  </div>
  <div class="legal"><div class="wrap">
    <span>Capital Services is a trading name of Capital Offset Services Limited, registered in England and Wales, company number 08803140.</span>
    <span>© {YEAR} Capital Offset Services Limited</span>
  </div></div>
</footer>"""

def band(title="Talk to Capital",
         text="Get in touch about a UK partnership, a Ministry of Defence procurement, a bid or contract, a new programme you want to join, or finance. Offset advisory work is delivered through Constructive Edge. We reply within two working days.",
         label="Contact us", href="contact.html"):
    return f"""
<section class="band" aria-labelledby="cta-title"><div class="wrap">
  <div><h2 id="cta-title">{title}</h2><p>{text}</p></div>
  <div class="actions"><a class="btn btn-brass" href="{href}">{label}</a></div>
</div></section>"""

def pagehead(title, lede, crumb=None, extra=""):
    crumb_html = ""
    if crumb:
        crumb_html = '<div class="crumb"><a href="index.html">Home</a>' + "".join(
            f'<span>{html.escape(c) if isinstance(c,str) else f"<a href=\"{c[0]}\">{c[1]}</a>"}</span>' for c in crumb) + "</div>"
    return f"""
<section class="pagehead"><canvas id="drawing" aria-hidden="true"></canvas><div class="wrap">
  {crumb_html}<h1>{title}</h1><p class="lede">{lede}</p>{extra}
</div></section>"""

def head(title, desc, path, extra_css=""):
    full = "UK defence partnerships, procurement and finance · Capital Services" if path == "index.html" else f"{title} · Capital Services"
    return f"""<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{html.escape(full)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{DOMAIN}/{'' if path=='index.html' else path}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Capital Services">
<meta property="og:title" content="{html.escape(full)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{DOMAIN}/{'' if path=='index.html' else path}">
<meta property="og:image" content="{DOMAIN}/share.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="627">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0B1F3A">
{ICON_LINKS}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Libre+Caslon+Text:ital,wght@0,400;0,700;1,400&family=IBM+Plex+Sans:wght@400;500;600&display=swap">
<link rel="stylesheet" href="styles.css">{extra_css}"""

_TAG = re.compile(r"(<script\b.*?</script>|<style\b.*?</style>|<[^>]+>)", re.S)
def _cap_text(t):
    t = re.sub(r"\bindustrial participation\b", "Industrial Participation", t, flags=re.I)
    t = re.sub(r"\boffset(s?)\b", lambda m: "Offset" + m.group(1), t)
    return t
def cap_terms(doc):
    """Capitalise the key terms Industrial Participation and Offset in visible text and page descriptions."""
    out = []
    for part in _TAG.split(doc):
        if not part:
            continue
        if part.startswith("<script") or part.startswith("<style"):
            out.append(part)
        elif part.startswith("<"):
            if part.startswith("<meta") and ('name="description"' in part or 'property="og:' in part):
                part = re.sub(r'content="([^"]*)"', lambda m: 'content="' + _cap_text(m.group(1)) + '"', part)
            out.append(part)
        else:
            out.append(_cap_text(part))
    return "".join(out)

def page(path, title, desc, body, current=None):
    doc = f"""<!doctype html>
<html lang="en-GB">
<head>
{head(title, desc, path)}
</head>
<body>
{nav(current or path)}
<main id="main">
{body}
</main>
{FOOTER}
<script src="site.js"></script>
</body>
</html>
"""
    return cap_terms(doc)

# ---------------------------------------------------------------- offset alerts (data in tools/alerts.json)
# alerts.json is the permanent record: items are never deleted there. The site shows the items added in the last
# three weeks (WINDOW_DAYS before "updated"); if that leaves fewer than MIN_SHOWN, the newest older items make up the number.
_alerts_file = os.path.join(ROOT, "alerts.json")
with open(_alerts_file) as f:
    _AL = json.load(f)
_upd = datetime.date.fromisoformat(_AL["updated"])
ALERTS_UPDATED = f"{_upd.day} {_upd.strftime('%B %Y')}"
WINDOW_DAYS, MIN_SHOWN, MAX_SHOWN, HOME_CARDS, WIRE_ITEMS = 21, 8, 30, 9, 10

def _d(ym):
    """A full date for sorting: 'YYYY-MM-DD' as is, 'YYYY-MM' as the first of that month."""
    return datetime.date.fromisoformat(ym if len(ym) == 10 else ym + "-01")

def when(ym):
    """Shown date: '5 October 2026' for a full date, 'October 2026' when only the month is known."""
    d = _d(ym)
    return f"{d.day} {d.strftime('%B %Y')}" if len(ym) == 10 else d.strftime("%B %Y")

def when_short(ym):
    d = _d(ym)
    return f"{d.day} {d.strftime('%b')}" if len(ym) == 10 else d.strftime("%b %Y")

for _n, _a in enumerate(_AL["items"]):
    _a.setdefault("added", _AL["updated"])
    _a["id"] = "a" + _d(_a["added"]).strftime("%Y%m%d") + "-" + str(_n)
# newest first: by the week added, then by event date; items with the same dates keep the order they have in the file
_all = sorted(_AL["items"], key=lambda a: (_d(a["added"]), _d(a["date"])), reverse=True)
_cutoff = _upd - datetime.timedelta(days=WINDOW_DAYS)
ALERTS = [a for a in _all if _d(a["added"]) >= _cutoff]
if len(ALERTS) < MIN_SHOWN:
    ALERTS = _all[:MIN_SHOWN]
ALERTS = ALERTS[:MAX_SHOWN]

def _esc(a):
    return {k: html.escape(str(v)) for k, v in a.items()}

def _tag(a):
    return f' <span class="tag">{html.escape(a["tag"])}</span>' if a.get("tag") else ""

def alert_list(items):
    rows = []
    for a in items:
        e = _esc(a)
        rows.append(f"""<li id="{e['id']}">
      <div class="a-meta"><b>{e['country']}{_tag(a)}</b><time datetime="{e['date']}">{when(a['date'])}</time></div>
      <div>
        <h3 class="a-title">{e['title']}</h3>
        <p class="a-sum">{e['summary']}</p>
      </div>
    </li>""")
    return '<ul class="alerts">' + "\n    ".join(rows) + "</ul>"

def alert_cards(items):
    rows = []
    for a in items:
        e = _esc(a)
        rows.append(f"""<li>
      <div class="a-eyebrow"><b>{e['country']}</b>{_tag(a)}<time datetime="{e['date']}">{when(a['date'])}</time></div>
      <h3 class="a-title"><a href="offset-alerts.html#{e['id']}">{e['title']}</a></h3>
      <p class="a-sum">{e['summary']}</p>
    </li>""")
    return '<ul class="agrid">' + "\n    ".join(rows) + "</ul>"

def alert_weeks(items):
    """The alerts page: items grouped under the Monday of the week they were added."""
    groups, order = {}, []
    for a in items:
        d = _d(a["added"]); monday = d - datetime.timedelta(days=d.weekday())
        if monday not in groups:
            groups[monday] = []; order.append(monday)
        groups[monday].append(a)
    out = []
    for monday in order:
        n = len(groups[monday])
        out.append(f'<div class="week"><h3>Week of {monday.day} {monday.strftime("%B %Y")}<span>{n} alert{"s" if n != 1 else ""}</span></h3>{alert_list(groups[monday])}</div>')
    return "\n".join(out)

def wire(items):
    data = [dict(country=a["country"], date=when_short(a["date"]), title=_cap_text(a["title"]), href="offset-alerts.html#" + a["id"]) for a in items]
    first = data[0]
    return f"""
<div class="wire" id="wire" data-items="{html.escape(json.dumps(data), quote=True)}" aria-label="Sales wire: latest defence sales alerts">
  <div class="wrap">
    <span class="label">Sales wire</span>
    <div class="item"><a href="{first['href']}"><span class="w-country">{html.escape(first['country'])}</span><span class="w-date">{first['date']}</span><span class="w-title">{html.escape(first['title'])}</span></a></div>
    <div class="ctl"><button type="button" data-prev aria-label="Previous alert">&#8249;</button><span class="count" aria-hidden="true">1 / {len(data)}</span><button type="button" data-next aria-label="Next alert">&#8250;</button><a class="all" href="offset-alerts.html">All alerts</a></div>
  </div>
</div>"""

HOME_WIRE = wire(ALERTS[:WIRE_ITEMS])

# Navy notice at the top of the home page for the Early Market Engagement guide (Stephen, 8 Dec 2026: "make it important, make it easy to find")
HOME_NOTICE = """
<div class="notice" aria-label="New on this site"><a href="early-market-engagement.html"><div class="wrap">
  <span class="label">New for UK suppliers</span>
  <span class="text">The Ministry of Defence's Early Market Engagement Playbook: what it means for UK suppliers</span>
  <span class="go">Read the guide &rarr;</span>
</div></a></div>"""

HOME_ALERTS = f"""
<section class="section" aria-labelledby="alerts-title"><div class="wrap">
  <div class="sechead">
    <div><span class="kicker" aria-hidden="true"></span><h2 class="h2" id="alerts-title">Latest defence sales alerts</h2>
      <p class="sub">A weekly round-up of new defence sales around the world above the thresholds at which countries require industrial participation, and changes to those rules.</p>
      <p class="updated">Checked weekly. Last updated {ALERTS_UPDATED}.</p></div>
    <a class="more" href="offset-alerts.html">See all defence sales alerts</a>
  </div>
  {alert_cards(ALERTS[:HOME_CARDS])}
</div></section>"""

# ---------------------------------------------------------------- pages
PAGES = {}

# Home page order (8 Dec 2026, Stephen: "a hierarchy of visibility" so visits turn into paid work):
# hero with Talk to Capital, then services, then the paid course, then the free guides and alerts.
PAGES["index.html"] = dict(title="Home", desc="Capital Services builds partnerships between overseas defence suppliers and UK companies, advises on Ministry of Defence procurement, bids, contracts and finance, and helps UK companies win places on new defence programmes.", body=f"""{HOME_NOTICE}{HOME_WIRE}
<section class="hero" aria-labelledby="hero-title">
  <canvas id="drawing" aria-hidden="true"></canvas>
  <div class="wrap">
    <div>
      <h1 id="hero-title">UK defence partnerships, procurement and finance</h1>
      <p class="lede">Capital Services is the UK company of Stephen Lewis. For more than 25 years, in more than 40 countries, he has built partnerships between overseas defence suppliers and UK companies, worked with the Ministry of Defence and procurement teams, and arranged the finance behind them.</p>
      <div class="actions">
        <a class="btn btn-brass" href="contact.html">Talk to Capital</a>
        <a class="btn btn-ghost" href="services.html">Our services</a>
      </div>
      <p class="audience">For overseas defence suppliers, their UK subsidiaries and UK companies</p>
    </div>
    <aside class="card" aria-label="The UK Offset Policy at a glance">
      <div class="card-top"><b>UK Offset Policy at a glance</b><span>Published 30 Oct 2026</span></div>
      <dl class="facts">
        <div><dt>£50m or more</dt><dd>Ministry of Defence purchases the policy applies to</dd></div>
        <div><dt>100%</dt><dd>The usual offset obligation, as a share of the contract value</dd></div>
        <div><dt>10 years</dt><dd>To deliver it, with 30% due by year 3 and 50% by year 5</dd></div>
        <div><dt>Approval first</dt><dd>Every project needs the Offset Authority's written approval before it starts, to earn credit</dd></div>
      </dl>
      <div class="card-foot"><span>A summary, not legal advice</span><a href="uk-offset-policy.html">Read the full summary</a></div>
    </aside>
  </div>
</section>

<section class="section" aria-labelledby="offers-title"><div class="wrap">
  <span class="kicker" aria-hidden="true"></span><h2 class="h2" id="offers-title">What Capital does</h2>
  <div class="cols two-up">
    <div class="col"><h3>For overseas defence suppliers</h3><p>Meeting what the UK asks of you on a defence sale.</p>
      <ul class="dlist">
        <li>Offset advisory, delivered through <a href="advisory.html">Constructive Edge</a></li>
        <li>UK supply chain and partnerships</li>
        <li>Ministry of Defence and procurement</li>
        <li>Bids and contracts</li>
      </ul>
      <p><a href="services.html#overseas">Services for overseas suppliers</a></p></div>
    <div class="col"><h3>For UK companies</h3><p>Winning a place on the teams that bid for new defence programmes.</p>
      <ul class="dlist">
        <li>Getting involved early</li>
        <li>Bid alignment</li>
        <li>Capability documents for primes</li>
        <li>Selling to the Ministry of Defence</li>
        <li>Finance for growth</li>
      </ul>
      <p><a href="services.html#uk-companies">Services for UK companies</a></p></div>
  </div>
  <div class="actions" style="margin-top:32px"><a class="btn btn-brass" href="contact.html">Talk to Capital</a><a class="btn btn-outline" href="services.html">All services</a></div>
</div></section>

<section class="section stone" aria-labelledby="more-title"><div class="wrap two">
  <div><span class="kicker" aria-hidden="true"></span><h2 id="more-title">Industrial participation course</h2></div>
  <div class="prose">
    <p>A practitioner's masterclass for people new to industrial participation and offset: eight modules, a UK elective and a live negotiation simulation, online over nine weeks or in-house over three days.</p>
    <p><a href="training.html">See the course outline</a></p>
  </div>
</div></section>

<section class="section" aria-labelledby="free-title"><div class="wrap">
  <span class="kicker" aria-hidden="true"></span><h2 class="h2" id="free-title">Free on this site</h2>
  <div class="cols two-up">
    <div class="col"><h3>The Early Market Engagement Playbook</h3><p>What the Ministry of Defence's new playbook means for UK suppliers, and how to get onto the teams that bid for new programmes.</p><p><a href="early-market-engagement.html">Read the guide</a></p></div>
    <div class="col"><h3>The UK Offset Policy in plain English</h3><p>A summary of the Ministry of Defence's UK Offset Policy and its link to HM Treasury's Green Book, and what they mean for overseas suppliers and UK companies.</p><p><a href="uk-offset-policy.html">UK Offset Policy</a></p></div>
    <div class="col"><h3>Policy papers in brief</h3><p>Plain-English summaries of the main official papers on UK defence and offset, from the Strategic Defence Review to the Defence Investment Plan.</p><p><a href="policy-papers.html#summaries">See all the summaries</a></p></div>
    <div class="col"><h3>Defence sales round-up</h3><p>New defence sales and procurements around the world, summarised each week from public reports.</p><p><a href="offset-alerts.html">See the latest round-up</a></p></div>
  </div>
</div></section>

{HOME_ALERTS}
{band()}""")

# ---------------------------------------------------------------- services (8 Dec 2026)
# The money page: what Capital sells, by audience. Offset advisory stays with Constructive Edge, as on the
# Offset advisory page; everything else is Capital's own work.
PAGES["services.html"] = dict(title="Services", desc="Capital Services helps overseas defence suppliers meet the UK's requirements and helps UK companies win places on new defence programmes: UK supply chain and partnerships, Ministry of Defence procurement, bids, early engagement, capability documents for primes and finance.", body=pagehead(
    "Services",
    "Capital helps overseas defence suppliers meet what the UK asks of them, and helps UK companies win places on the teams that bid for new defence programmes.",
    ["Services"],
    '<div class="actions"><a class="btn btn-brass" href="contact.html">Talk to Capital</a><a class="btn btn-ghost" href="early-market-engagement.html">Guide for UK suppliers</a></div>') + f"""
<section class="section" id="overseas" aria-labelledby="ov-title"><div class="wrap two">
  <div><span class="kicker" aria-hidden="true"></span><h2 id="ov-title">For overseas defence suppliers</h2><p class="sub">The UK expects overseas suppliers to invest in its defence industry. Meeting that expectation means finding UK companies that can genuinely make your parts, develop your technology or support your programme, and finding them early.</p></div>
  <div>
    <ul class="facts">
      <li><b>Offset advisory</b><span>Planning and delivering offset obligations, in the UK and in other countries. Delivered through <a href="advisory.html">Constructive Edge</a>, in which Capital is an equal partner.</span></li>
      <li><b>UK supply chain and partnerships</b><span>Finding and building lasting partnerships between overseas suppliers and UK companies, especially smaller ones, for manufacturing, technology development and support.</span></li>
      <li><b>Ministry of Defence and procurement</b><span>How the Ministry of Defence buys, what the <a href="uk-offset-policy.html">UK Offset Policy</a> asks of suppliers, and how UK content is judged.</span></li>
      <li><b>Bids and contracts</b><span>The industrial side of bids, and the contracts and partnership agreements behind them.</span></li>
    </ul>
  </div>
</div></section>

<section class="section stone" id="uk-companies" aria-labelledby="uk-title"><div class="wrap two">
  <div><span class="kicker" aria-hidden="true"></span><h2 id="uk-title">For UK companies</h2><p class="sub">Large defence programmes are bid for by a handful of large companies, and each one builds its team of UK suppliers before the tender is published. Capital helps you get onto those teams.</p></div>
  <div>
    <ul class="facts">
      <li><b>Getting involved early</b><span>Taking part in the Ministry of Defence's early market engagement while a programme is still being shaped, with a short, candid contribution and a clear view of what to share. <a href="early-market-engagement.html">Read the guide</a></span></li>
      <li><b>Bid alignment</b><span>Finding your place on the teams that bid: which bidders to approach, in what role, and the agreement to bid together, covering share of the work, exclusivity, prices and intellectual property.</span></li>
      <li><b>Capability documents for primes</b><span>The documents that show a large defence company you can deliver: a capability statement, quality approvals, security and cyber certification, capacity and track record, ready for its supplier checks.</span></li>
      <li><b>Selling to the Ministry of Defence</b><span>How the Ministry of Defence buys, from finding the right opportunities to the rules of a tender under the Procurement Act 2023.</span></li>
      <li><b>Finance for growth</b><span>Structured export finance and payment arrangements that help smaller UK companies take on new work.</span></li>
    </ul>
  </div>
</div></section>

<section class="section" aria-labelledby="tr-title"><div class="wrap two">
  <div><span class="kicker" aria-hidden="true"></span><h2 id="tr-title">Training</h2></div>
  <div class="prose">
    <p>The industrial participation course is a practitioner's masterclass for people new to industrial participation and offset: eight modules, a UK elective and a live negotiation simulation, online over nine weeks or in-house over three days.</p>
    <p><a href="training.html">See the course outline</a></p>
  </div>
</div></section>

<section class="section stone" aria-labelledby="why-title"><div class="wrap two">
  <div><span class="kicker" aria-hidden="true"></span><h2 id="why-title">Why Capital</h2></div>
  <div class="prose">
    <p>Capital Services is the UK company of Stephen Lewis. For more than 25 years, in more than 40 countries, he has built partnerships between overseas defence suppliers and UK companies, worked with the Ministry of Defence and procurement teams, and arranged the finance behind them.</p>
    <p><a href="about.html">About Capital</a> &nbsp;·&nbsp; <a href="compliance.html">Compliance and ethics</a></p>
  </div>
</div></section>
{band("Talk to Capital", "Tell us what you are working on, whether a programme, a bid or a partnership, and we will arrange a first conversation. Offset advisory work is delivered through Constructive Edge. We reply within two working days.")}""")

PAGES["uk-offset-policy.html"] = dict(title="UK Offset Policy", desc="A plain-English summary of the Ministry of Defence's UK Offset Policy (UK offset and industrial participation), published on 30 October 2026: who it applies to, the GBP 50 million threshold, the 100% obligation, multipliers, credits and milestones.".replace("GBP ", "£"), body=pagehead(
    "The UK Offset Policy",
    "On 30 October 2026 the Ministry of Defence published the UK Offset Policy. An overseas supplier that wins a large UK defence contract commits to deliver UK value equal to the contract, through projects agreed with a new Offset Authority. These are the main points.",
    ["UK Offset Policy"],
    '<div class="actions"><a class="btn btn-brass" href="https://www.gov.uk/government/publications/uk-offset-policy/uk-offset-policy">Read the policy on GOV.UK</a><a class="btn btn-ghost" href="offset-alerts.html">Defence sales alerts</a></div>') + f"""
<section class="section" aria-labelledby="key-title"><div class="wrap two">
  <div><span class="kicker" aria-hidden="true"></span><h2 id="key-title">The main points</h2></div>
  <div>
    <ul class="facts">
      <li><b>When</b><span>Published on 30 October 2026. The Ministry of Defence will publish more detail before it applies offset to defence and security procurements in 2027.</span></li>
      <li><b>Who</b><span>Overseas suppliers of defence or national security materiel, systems, services, support, upgrades and life-cycle activity. It may also apply where a supplier is registered in the UK but a significant part of the contract value comes from abroad.</span></li>
      <li><b>Threshold</b><span>Contracts worth £50 million or more. Related acquisitions may be added together over up to five years.</span></li>
      <li><b>Obligation</b><span>Normally 100% of the contract value, in a separate Offset Agreement. The main contract is not signed until the Offset Agreement is in place. Projects are then agreed with the Offset Authority.</span></li>
      <li><b>Timescale</b><span>Normally up to ten years, with milestones of 30% by the end of Year 3, 50% by Year 5 and 100% by Year 10. The Offset Authority may vary these.</span></li>
      <li><b>What counts</b><span>Direct offset, tied to what is being bought, and indirect offset, which supports the wider UK defence and security sector: contracts with UK businesses, technology and know-how transfer, research and development with UK universities and industry, investment in UK facilities, maintenance and sustainment capability, training and apprenticeships, and help for UK partners to export.</span></li>
      <li><b>Approval</b><span>A project is eligible for credit only if the Offset Authority approves it in writing before it starts. Offset activity must be additional to ordinary business.</span></li>
      <li><b>Value</b><span>The Offset Authority values projects with a transparent framework consistent with HM Treasury's Green Book principles. <a href="uk-offset-green-book.html">How the Green Book shapes value</a>.</span></li>
      <li><b>Multipliers</b><span>Extra credit for priority activities, such as strengthening regional clusters and supply chains, developing frontier technologies, apprenticeships and critical skills, opportunities for SMEs and mid-tier firms, and sovereign capability. Details are to be published.</span></li>
      <li><b>Credits</b><span>Normally awarded in arrears, after delivery and verification. Suppliers report by 31 March each year. Banked credit normally expires after five years.</span></li>
      <li><b>Remedies</b><span>Compensation for a missed milestone is normally at least 10% of the value not delivered at that milestone. Penalties are a last resort, for suppliers that do not engage with the policy.</span></li>
      <li><b>Transparency</b><span>The Offset Authority will keep a public list of suppliers with Offset Agreements and the value each still has to deliver.</span></li>
    </ul>
    <div class="note" style="margin-top:28px;max-width:none"><b>A summary, not legal advice.</b> The policy on <a href="https://www.gov.uk/government/publications/uk-offset-policy/uk-offset-policy">GOV.UK</a> is the authority. Further guidance, including the multipliers and the Offset Authority's procedures, is due to be published.</div>
  </div>
</div></section>

<section class="section stone" aria-labelledby="mean-title"><div class="wrap">
  <span class="kicker" aria-hidden="true"></span><h2 class="h2" id="mean-title">What it means</h2>
  <div class="cols two-up">
    <div class="col"><h3>For overseas suppliers</h3><p>Plan early. You will need UK partners that can make your parts now, and partners that could with your support, with evidence of where and how they work in the UK. Offset advisory work is available through <a href="advisory.html">Constructive Edge</a>.</p></div>
    <div class="col"><h3>For UK companies</h3><p>The policy opens supply chains to UK primes, mid-tier companies, SMEs, universities and research organisations. Overseas suppliers will be looking for capable UK partners.</p></div>
  </div>
</div></section>

<section class="section navy" aria-labelledby="numbers-title"><div class="wrap two">
  <div><span class="kicker" aria-hidden="true"></span><h2 id="numbers-title">UK defence in numbers</h2><p class="sub">From the Ministry of Defence's UK Defence Footprint 2026.</p></div>
  <div>
    <ul class="facts">
      <li><b>Spending</b><span>£34.1 billion spent by the Ministry of Defence with UK industry in 2025 to 2026, up 3%: £490 for each person in the UK.</span></li>
      <li><b>SMEs</b><span>£1.3 billion spent directly with small and medium-sized enterprises. Over 2,000 new contracts were placed, more than 500 of them directly with SMEs.</span></li>
      <li><b>Jobs</b><span>274,000 jobs in UK industry supported by Ministry of Defence spending in 2024 to 2025, up 10%. The Defence Investment Plan is expected to create nearly 60,000 new jobs by 2029 to 2030, compared with 2023 to 2024.</span></li>
      <li><b>The next four years</b><span>£298 billion of planned defence spending.</span></li>
      <li><b>Regions</b><span>Five Defence Growth Deals, backed by £250 million, in Plymouth, South Yorkshire, Scotland, Wales and Northern Ireland.</span></li>
    </ul>
    <p class="sub" style="margin-top:20px">Source: Ministry of Defence, <a href="https://www.gov.uk/government/publications/uk-defence-footprint-2026-rearm-the-country-reindustrialise-our-communities">UK Defence Footprint 2026</a>. Contains public sector information licensed under the <a href="https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/">Open Government Licence v3.0</a>.</p>
  </div>
</div></section>
{band()}""")

# The Green Book explainer (2 Nov 2026): general principles only - no multiplier proposal and no example figures,
# because the Offset Authority has not yet published its valuation guidance. Update it when the guidance is out.
PAGES["uk-offset-green-book.html"] = dict(title="UK offset and the Green Book", current="uk-offset-policy.html", desc="How the UK Offset Policy's link to HM Treasury's Green Book shapes the value of offset projects, in plain English: what the Green Book is, why it matters for offset, and its principles in everyday offset terms.", body=pagehead(
    "UK offset and the Green Book",
    "The UK Offset Policy says the new Offset Authority will value offset projects in a way that is consistent with HM Treasury's Green Book. Its valuation guidance is still to come. Until then, this page explains what the Green Book is and puts its principles into the terms offset managers already use.",
    [("uk-offset-policy.html", "UK Offset Policy"), "The Green Book"],
    '<div class="actions"><a class="btn btn-brass" href="https://www.gov.uk/government/publications/the-green-book-appraisal-and-evaluation-in-central-government/the-green-book-2026">Read the Green Book on GOV.UK</a><a class="btn btn-ghost" href="uk-offset-policy.html">The UK Offset Policy in brief</a></div>') + f"""
<section class="section" aria-labelledby="what-title"><div class="wrap two">
  <div><span class="kicker" aria-hidden="true"></span><h2 id="what-title">What the Green Book is</h2></div>
  <div class="prose">
    <p>The Green Book is HM Treasury's guidance on appraisal: how the UK government weighs the costs, benefits and risks of different ways of meeting its objectives. Government departments must follow it when they plan significant spending. The current edition was published in February 2026.</p>
    <p>It asks one question of every proposal: how much better off is the UK as a whole, compared with what would have happened anyway?</p>
  </div>
</div></section>

<section class="section stone" aria-labelledby="why-title"><div class="wrap two">
  <div><span class="kicker" aria-hidden="true"></span><h2 id="why-title">Why it matters for offset</h2></div>
  <div class="prose">
    <p>Section 3.11.1 of the policy says the Offset Authority will use a transparent value framework consistent with the Green Book's principles. The policy defines UK value added as value genuinely generated in the UK that can be evidenced.</p>
    <p>So the face value of a contract, an investment or a licence is the starting point, not the credit. Multipliers then add extra credit for priority places, activities and sectors. Their values are still to be published.</p>
  </div>
</div></section>

<section class="section" aria-labelledby="terms-title"><div class="wrap two">
  <div><span class="kicker" aria-hidden="true"></span><h2 id="terms-title">The Green Book in offset terms</h2><p class="sub">Each line pairs a familiar offset term with the Green Book idea behind it.</p></div>
  <div>
    <ul class="facts">
      <li><b>Additionality</b><span><i>Green Book: additionality.</i> Credit only for value that would not exist without the offset obligation.</span></li>
      <li><b>Incrementality</b><span><i>Green Book: deadweight.</i> Business that would have happened anyway, such as existing contracts and routine re-orders, earns nothing.</span></li>
      <li><b>Baseline</b><span><i>Green Book: business as usual.</i> The starting position that new business is measured against.</span></li>
      <li><b>Causality</b><span><i>Green Book: outcomes that happen as a result of the intervention.</i> The supplier must show that its obligation caused the work.</span></li>
      <li><b>UK content</b><span><i>Green Book: leakage.</i> Only value made in the UK counts; imported content is deducted.</span></li>
      <li><b>No re-badging</b><span><i>Green Book: displacement and substitution.</i> Moving work between UK firms, or relabelling existing work, adds nothing.</span></li>
      <li><b>Sustainability</b><span><i>Green Book: durability and discounting.</i> Capability that lasts for years counts for more than one-off work.</span></li>
      <li><b>Credit on delivery</b><span><i>Green Book: optimism bias.</i> Credit is for what is delivered and checked, not what is promised.</span></li>
      <li><b>Activity, not payments</b><span><i>Green Book: transfers.</i> A payment on its own is not value; credit follows the UK activity it pays for.</span></li>
      <li><b>Capability building</b><span><i>Green Book: supply-side benefits.</i> Credit follows lasting gains in skills, technology and productivity, not turnover.</span></li>
      <li><b>Regional and SME multipliers</b><span><i>Green Book: place-based and distributional analysis.</i> Benefits in less productive regions and in smaller firms carry extra weight.</span></li>
      <li><b>Strategic fit</b><span><i>Green Book: the strategic case.</i> Projects should serve the published priority areas.</span></li>
      <li><b>Verification</b><span><i>Green Book: monitoring and evaluation.</i> Evidence of delivery is checked before credit is granted.</span></li>
    </ul>
  </div>
</div></section>

<section class="section stone" aria-labelledby="practice-title"><div class="wrap two">
  <div><span class="kicker" aria-hidden="true"></span><h2 id="practice-title">What this means in practice</h2></div>
  <div class="prose">
    <ul>
      <li>Real UK makers with high UK content count for more than distributors and importers.</li>
      <li>New capability, such as technology transfer, research and skills, counts for more than more of the same.</li>
      <li>New work for established UK companies on what they already make still counts as UK value, even where it attracts no multiplier.</li>
      <li>Plan the evidence from day one: the starting position, the UK content, new jobs and who fills them, approvals and exports.</li>
    </ul>
    <div class="note"><b>Our reading, not the Offset Authority's.</b> This page is Capital's reading of the published policy and the Green Book, written on 2 November 2026. The Offset Authority will publish its own valuation guidance, and we will update this page when it does. The <a href="https://www.gov.uk/government/publications/uk-offset-policy/uk-offset-policy">policy</a> and the <a href="https://www.gov.uk/government/publications/the-green-book-appraisal-and-evaluation-in-central-government/the-green-book-2026">Green Book</a> on GOV.UK are the authority.</div>
  </div>
</div></section>
{band()}""")

# The Defence Finance and Investment Strategy in brief (1 Dec 2026). Same wording as the UK National Offset Council's
# summary (approved by Stephen on 1 Dec 2026), set in Capital's page style. Sources: the strategy on GOV.UK and the
# MOD press release for the Defence Investment Summit.
DFIS_URL = "https://www.gov.uk/government/publications/the-defence-finance-and-investment-strategy"
SUMMIT_URL = "https://www.gov.uk/government/news/major-defence-investment-summit-brings-total-private-investment-into-uk-defence-this-year-to-16-billion"
PAGES["defence-finance-strategy.html"] = dict(title="The Defence Finance and Investment Strategy", current="policy-papers.html", desc="A plain-English summary of the Defence Finance and Investment Strategy published by the Ministry of Defence on 1 December 2026 at the Defence Investment Summit: what it does, the £16 billion figure, and what it may mean for offset.", body=pagehead(
    "The Defence Finance and Investment Strategy",
    "On 1 December 2026, at the first Defence Investment Summit in London, the Ministry of Defence published the Defence Finance and Investment Strategy. It sets out how the Government wants private money to flow into UK defence alongside public spending, and aims to turn the £298 billion Defence Investment Plan into &ldquo;a clearer investment offer for the market&rdquo;. It was shaped by the Defence Investors' Advisory Group and more than 150 people from finance, industry and government.",
    ["Defence Finance and Investment Strategy"],
    f'<div class="actions"><a class="btn btn-brass" href="{DFIS_URL}">Read the strategy on GOV.UK</a><a class="btn btn-ghost" href="uk-offset-policy.html">The UK Offset Policy in brief</a></div>') + f"""
<section class="section" aria-labelledby="why-title"><div class="wrap two">
  <div><span class="kicker" aria-hidden="true"></span><h2 id="why-title">Why it matters</h2></div>
  <div class="prose">
    <p>For years, many defence businesses, especially smaller ones, have said they struggled to open bank accounts, borrow or raise investment simply because they work in defence. In its 2025 Defence Industrial Strategy, the Government called for &ldquo;moving away from a world in which defence is seen as unethical&rdquo;.</p>
    <p>The new strategy openly acknowledges concerns about &ldquo;debanking&rdquo; and sets out practical steps to tackle them. The Ministry of Defence calls it the start of the most significant collaboration between UK Defence and private finance since the Second World War.</p>
  </div>
</div></section>

<section class="section stone" aria-labelledby="does-title"><div class="wrap two">
  <div><span class="kicker" aria-hidden="true"></span><h2 id="does-title">What the strategy does</h2><p class="sub">The main measures, with the dates the strategy gives.</p></div>
  <div>
    <ul class="facts">
      <li><b>Defence Investment Unit</b><span>A new &ldquo;front door&rdquo; in the Ministry of Defence for investors, working with the Office for Investment. It has been set up and is starting work now.</span></li>
      <li><b>Defence Investment Roadmap</b><span>A pipeline of investment opportunities in defence. The first edition is due in spring 2027.</span></li>
      <li><b>Defence Finance Charter</b><span>A voluntary pledge, launched at the summit, for banks and other financial firms to judge each defence business on its own merits rather than excluding the whole sector.</span></li>
      <li><b>MoD Compliance Passport</b><span>An MoD-checked record a company can show its bank. It covers the company's defence customers, contracts, and export-control and sanctions compliance, without revealing sensitive details. Due in spring 2027.</span></li>
      <li><b>Trusted Capital Framework</b><span>Clearer rules on who may own or invest in defence businesses and where their money comes from. Guidance is due by summer 2027.</span></li>
      <li><b>Public finance</b><span>A joint Treasury and MoD taskforce to drive delivery; more money for the British Business Bank, including a new £450 million venture debt product; and support for regional defence clusters.</span></li>
    </ul>
  </div>
</div></section>

<section class="section" aria-labelledby="bn-title"><div class="wrap two">
  <div><span class="kicker" aria-hidden="true"></span><h2 id="bn-title">The £16 billion headline</h2></div>
  <div class="prose">
    <p>The Ministry of Defence says £16 billion of private capital has been mobilised for UK defence and resilience over the past year, including loans and guarantees, with nearly £1 billion committed in the summit week. The largest items it names are:</p>
    <ul>
      <li>JPMorganChase: about £7.6 billion of UK transactions financed or facilitated, nearly half the total</li>
      <li>National Wealth Fund and British Business Bank: up to £5 billion over four years</li>
      <li>Citi: a £1.8 billion defence financing package for Ukraine, supporting exports of UK-made equipment</li>
      <li>Bridgepoint: a partnership with the MoD worth at least £500 million</li>
      <li>QinetiQ: a £250 million facility backed by UK Export Finance</li>
    </ul>
  </div>
</div></section>

<section class="section stone" aria-labelledby="off-title"><div class="wrap two">
  <div><span class="kicker" aria-hidden="true"></span><h2 id="off-title">What it means for offset</h2></div>
  <div class="prose">
    <p>The strategy does not mention offset. But it welcomes &ldquo;trusted&rdquo; international investors, and its Roadmap arrives in spring 2027, around the time the UK Offset Policy starts to apply to selected purchases. That raises questions for overseas suppliers and UK companies:</p>
    <ul>
      <li>Could overseas suppliers use the Defence Investment Unit and the Roadmap to find UK investments that help meet their offset commitments?</li>
      <li>Would the Offset Authority give credit for those investments, given that offset activity must be additional and linked to the offset requirement?</li>
      <li>How will the Trusted Capital Framework apply to investment by overseas defence companies?</li>
    </ul>
    <div class="note"><b>A plain-English summary, not legal or investment advice.</b> The <a href="{DFIS_URL}">strategy</a> and the Ministry of Defence's <a href="{SUMMIT_URL}">press release</a> on GOV.UK are the authority. Contains public sector information licensed under the <a href="https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/">Open Government Licence v3.0</a>.</div>
  </div>
</div></section>
{band()}""")

# The Early Market Engagement Playbook in brief (8 Dec 2026). Same wording as the UK National Offset Council's summary
# (early-market-engagement.html in its tools/build_noc.py), set in Capital's page style, with Capital's own contact band.
# Drafted 8 Dec 2026 for Stephen's approval. Sources: the playbook on GOV.UK and the MOD news story.
EME_URL = "https://assets.publishing.service.gov.uk/media/6b17e8f18265074ba5ae2512/Early_Market_Engagement__EME__Playbook.pdf"
EME_NEWS_URL = "https://www.gov.uk/government/news/national-armaments-publishes-early-market-engagement-playbook"
EME_MAILBOX = "DefComrcl-Early-Market-Engmt@mod.gov.uk"
# Second draft (8 Dec 2026): adds Where UK suppliers fit, What to aim for, How Capital helps and Why work with Capital.
PA16_URL = "https://www.legislation.gov.uk/ukpga/2023/54/section/16"
PME_GUIDE_URL = "https://www.gov.uk/government/publications/procurement-act-2023-guidance-documents-define-phase/guidance-preliminary-market-engagement-html"
PAGES["early-market-engagement.html"] = dict(title="The Early Market Engagement Playbook: what it means for UK suppliers", desc="A plain-English guide to the Ministry of Defence's Early Market Engagement Playbook, published on 8 December 2026: how Defence will involve industry before it sets requirements, where UK suppliers fit in a new programme, and how Capital helps them join the teams that bid.", body=pagehead(
    "The Early Market Engagement Playbook: what it means for UK suppliers",
    "On 8 December 2026 the Ministry of Defence published the Defence Early Market Engagement Playbook. It explains how Defence will talk to industry about a military problem before it sets a requirement or launches a competition, so that companies of every size, including SMEs and firms new to defence, can help shape Defence's early decisions on capability. It was written with industry, through the Defence Industrial Joint Council and ADS, the trade association.",
    ["Early Market Engagement Playbook"],
    f'<div class="actions"><a class="btn btn-brass" href="#help-title">How Capital helps UK suppliers</a><a class="btn btn-ghost" href="{EME_URL}">Read the playbook on GOV.UK</a></div>') + f"""
<section class="section" aria-labelledby="why-title"><div class="wrap two">
  <div><span class="kicker" aria-hidden="true"></span><h2 id="why-title">Why it matters</h2></div>
  <div class="prose">
    <p>Early engagement is not new, but the playbook admits Defence has not applied it consistently. It now makes early engagement a planned step in how the Ministry of Defence develops capability, with one set of rules for everyone: the same information and the same opportunity. Its motto is &ldquo;Engage Early. Prepare Better. Deliver Faster.&rdquo;</p>
    <p>It also delivers a promise made in the 2025 Defence Industrial Strategy: a Coordinating Authority for Early Market Engagement (CA EME), now set up in National Armaments, to coordinate engagement, set best practice and give industry earlier sight of what Defence needs. The playbook says Defence must reach all of industry, including SMEs and new entrants, and lower the barriers that stop them engaging early.</p>
  </div>
</div></section>

<section class="section stone" aria-labelledby="how-title"><div class="wrap two">
  <div><span class="kicker" aria-hidden="true"></span><h2 id="how-title">How it works</h2><p class="sub">Where early engagement sits in the Ministry of Defence's process for developing capability.</p></div>
  <div>
    <ul class="facts">
      <li><b>It starts with a problem</b><span>A capability gap or idea is raised as a Problem Statement, usually by Military Strategic Headquarters. The playbook calls the refining of that statement &ldquo;the earliest and most impactful point for industry insight&rdquo;.</span></li>
      <li><b>Options</b><span>Once National Armaments accepts the problem and gives it priority, an Options Development Team looks at possible approaches and talks to industry in a targeted way, coordinated by CA EME.</span></li>
      <li><b>It stops at procurement</b><span>When a requirement or route to market starts to emerge, early engagement ends and Preliminary Market Engagement, which the Procurement Act 2023 regulates, takes over.</span></li>
      <li><b>Other routes</b><span>Industry days run by the Front Line Commands and Military Strategic Headquarters also count as early engagement. Smaller or urgent needs that follow the shorter change-request route are less likely to involve it.</span></li>
      <li><b>Planned next</b><span>An Industry Guide, a guide for Ministry of Defence staff, and a published forecast of industry engagement events. The full service is to be rolled out across 2026, 2027 and beyond.</span></li>
    </ul>
  </div>
</div></section>

<section class="section" aria-labelledby="rules-title"><div class="wrap two">
  <div><span class="kicker" aria-hidden="true"></span><h2 id="rules-title">The ground rules</h2></div>
  <div>
    <ul class="facts">
      <li><b>No advantage</b><span>Taking part gives no advantage in any later competition. It does not commit the Ministry of Defence to buy, or a company to supply.</span></li>
      <li><b>Fair access</b><span>Everyone gets the same information. Where places are limited, participants are chosen against clear criteria, and summaries without sensitive content are shared beyond the room, so anything you say that is not sensitive may reach the rest of industry.</span></li>
      <li><b>Security</b><span>Meetings are held at the lowest classification that still allows a useful conversation. Some run up to SECRET and may need security clearances or a cleared environment.</span></li>
      <li><b>Intellectual property</b><span>Whether to share it is always the owner's decision. CA EME may use legal tools that set confidentiality, IP and data-handling terms in advance.</span></li>
      <li><b>What Defence asks</b><span>Explore the problem rather than pitch a product, give your expertise without expecting an immediate return, and say plainly what will not work. The playbook values firms that show an approach is unaffordable or undeliverable as much as those that bring a solution.</span></li>
    </ul>
  </div>
</div></section>

<section class="section stone" aria-labelledby="join-title"><div class="wrap two">
  <div><span class="kicker" aria-hidden="true"></span><h2 id="join-title">How to take part</h2></div>
  <div class="prose">
    <p>The playbook names four routes in today:</p>
    <ul>
      <li>The Defence Industrial Joint Council and its Communications Forum</li>
      <li>The Defence Office for Small Business Growth, for SMEs</li>
      <li>Trade associations, which help find and nominate participants</li>
      <li>The Coordinating Authority itself, by email to <a href="mailto:{EME_MAILBOX}">{EME_MAILBOX}</a></li>
    </ul>
    <p>It accepts that no invitation list is ever complete. If you think your company should have been in the room, it asks you to say so.</p>
  </div>
</div></section>

<section class="section" aria-labelledby="off-title"><div class="wrap two">
  <div><span class="kicker" aria-hidden="true"></span><h2 id="off-title">What it means for offset</h2></div>
  <div class="prose">
    <p>The playbook does not mention offset. But it says Defence Reform brings &ldquo;Innovation and International&rdquo; into early engagement, so capability decisions weigh export potential, the use of UK intellectual property and supply-chain resilience, not only military effectiveness. And because early engagement comes before any requirement, it is where many future large purchases first take shape, including some the UK Offset Policy will apply to. That raises questions for overseas suppliers and UK companies:</p>
    <ul>
      <li>Will overseas suppliers take part in early engagement, and on what terms? The playbook does not say.</li>
      <li>Could early sight of a Problem Statement help overseas suppliers and UK companies form partnerships sooner, well before any competition?</li>
      <li>How will the weight early engagement gives to UK intellectual property and supply-chain resilience sit alongside the value the Offset Authority gives to offset projects?</li>
    </ul>
    <div class="note"><b>A plain-English summary, not legal advice.</b> The <a href="{EME_URL}">playbook</a> and the Ministry of Defence's <a href="{EME_NEWS_URL}">news story</a> on GOV.UK are the authority. Contains public sector information licensed under the <a href="https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/">Open Government Licence v3.0</a>.</div>
  </div>
</div></section>

<section class="section stone" aria-labelledby="fit-title"><div class="wrap two">
  <div><span class="kicker" aria-hidden="true"></span><h2 id="fit-title">Where UK suppliers fit</h2><p class="sub">Say the Army needs a new armoured vehicle.</p></div>
  <div class="prose">
    <ol>
      <li>The Army identifies a gap, and the Ministry of Defence writes it up as a problem statement. It then talks to industry: first through early engagement, then through formal market engagement, and finally through a tender.</li>
      <li>A UK automotive company will rarely bid for the vehicle itself. A handful of large vehicle makers will, and some of them will be overseas companies.</li>
      <li>Each bidder builds a team of suppliers. The team is usually settled before the tender is published, because a credible bid has to show its UK partners, prices and UK work.</li>
      <li>Once the tender is out, the teams are mostly closed.</li>
    </ol>
    <p>So the time for a UK supplier to act is the early stage, while the problem is still being shaped and the bidders are still choosing their partners.</p>
  </div>
</div></section>

<section class="section" aria-labelledby="aim-title"><div class="wrap two">
  <div><span class="kicker" aria-hidden="true"></span><h2 id="aim-title">What to aim for</h2></div>
  <div>
    <ul class="facts">
      <li><b>With the Ministry of Defence</b><span>Room for UK suppliers in the requirement: UK manufacture, UK repair and support, open standards that let UK firms supply parts and upgrades, and access to the technical data needed for UK repair. Then every bidder needs UK partners. This fits the playbook, which says capability decisions now weigh UK intellectual property and supply-chain resilience.</span></li>
      <li><b>With the bidders</b><span>Being known early as the answer to their UK requirement, in a role your company can actually deliver.</span></li>
      <li><b>Not the specification</b><span>Bending the specification to suit your own product does not work. Summaries of what industry says are shared across the market, <a href="{PME_GUIDE_URL}">government guidance</a> says market engagement must not be used to tailor a procurement to one supplier, and under the <a href="{PA16_URL}">Procurement Act 2023</a> a supplier whose involvement gives it an unfair advantage that cannot be avoided must be excluded.</span></li>
    </ul>
  </div>
</div></section>

<section class="section stone" aria-labelledby="help-title"><div class="wrap two">
  <div><span class="kicker" aria-hidden="true"></span><h2 id="help-title">How Capital helps</h2><p class="sub">From the first problem statement to an agreement with a bidder.</p></div>
  <div>
    <ul class="facts">
      <li><b>Read the programme</b><span>Where it stands in the Ministry of Defence's process, the likely timetable, which companies are likely to bid, and what UK content the Ministry of Defence is looking for.</span></li>
      <li><b>Find your place</b><span>Whether you fit as a supplier of a complete system, of parts, or of repair and support, and which bidders to approach. Parts makers can often supply several bidders; suppliers of a complete system are often asked to work with one bidder only, so the choice matters.</span></li>
      <li><b>Prepare your input</b><span>A short, candid contribution to early engagement, and a clear view of what to share and what to protect.</span></li>
      <li><b>Meet the bidders</b><span>Introductions to the people who choose UK partners, while their teams are forming, with a clear case for why your company answers their UK requirement.</span></li>
      <li><b>Agree the terms</b><span>Support with the agreement to bid together: share of the work, exclusivity, prices and intellectual property, with specialist legal advice where needed.</span></li>
      <li><b>Pass the checks</b><span>Getting ready for the bidders' checks: quality approvals, security clearances, cyber certification, and finance for extra capacity.</span></li>
    </ul>
  </div>
</div></section>

<section class="section" aria-labelledby="us-title"><div class="wrap two">
  <div><span class="kicker" aria-hidden="true"></span><h2 id="us-title">Why work with Capital</h2></div>
  <div class="prose">
    <p>Capital Services is the UK company of Stephen Lewis. For more than 25 years, in more than 40 countries, he has built partnerships between overseas defence suppliers and UK companies, worked with the Ministry of Defence and procurement teams, and arranged the finance behind them.</p>
    <ul>
      <li><strong>Timing.</strong> Most smaller firms hear about a programme after the bidders' teams have formed. We help you act while the window is open.</li>
      <li><strong>Relationships.</strong> We know how large defence companies choose their UK partners, and many of the people who make those choices.</li>
      <li><strong>Policy knowledge.</strong> We know how the Ministry of Defence buys and how it judges UK content, so we can make your company valuable to a bidder.</li>
      <li><strong>Fewer costly mistakes.</strong> Such as giving away intellectual property in an open session, signing exclusively with a bidder that loses, or promising more capacity than you have.</li>
      <li><strong>A prize worth the effort.</strong> A place on a winning team can mean years of production and support work.</li>
    </ul>
  </div>
</div></section>
{band("Talk to Capital about your next programme", "Tell us which programme you are following and what your company makes, and we will arrange a first conversation. Offset advisory work is delivered through Constructive Edge. We reply within two working days.")}""")

# How much UK defence money goes abroad (draft 10 Dec 2026, for Stephen's approval). Three MOD statistics releases;
# same facts as the UK National Offset Council's page (uk-defence-spending.html in its tools/build_noc.py), with Capital's own ending.
IDE_URL = "https://www.gov.uk/government/publications/international-defence-expenditure-2026"
REGIONAL_URL = "https://www.gov.uk/government/statistics/mod-regional-expenditure-statistics-with-industry-202526/mod-regional-expenditure-with-industry-202526"
TIC_URL = "https://www.gov.uk/government/statistics/mod-trade-industry-and-contracts-2026/mod-trade-industry-and-contracts-2026"
OFFSET_NEWS_URL = "https://www.gov.uk/government/news/defence-contracts-to-prioritise-british-jobs-and-skills"
OFFSET_POLICY_URL = "https://www.gov.uk/government/publications/uk-offset-policy/uk-offset-policy"
SPEND_SOURCES = f"""<ul>
      <li><a href="{IDE_URL}">International defence expenditure: 2026</a>, Ministry of Defence, 10 December 2026 (NATO estimates; not official statistics)</li>
      <li><a href="{REGIONAL_URL}">MOD regional expenditure with industry 2025/26</a>, Ministry of Defence, 24 September 2026</li>
      <li><a href="{TIC_URL}">MOD trade, industry and contracts: 2026</a>, Ministry of Defence, 1 October 2026</li>
      <li><a href="{OFFSET_POLICY_URL}">UK Offset Policy</a>, Ministry of Defence (sections 2.1.3 and 2.1.5, on the threshold and on treaties and collaborative programmes)</li>
      <li><a href="{OFFSET_NEWS_URL}">Defence contracts to prioritise British jobs and skills</a>, the UK Offset Policy announcement</li>
    </ul>"""
PAGES["uk-defence-spending.html"] = dict(title="How much UK defence money goes abroad", current="policy-papers.html", desc="UK defence spending in numbers: $110 billion and 2.56% of GDP in 2026, £40.4 billion spent with industry in 2025/26, and about 15% of it spent outside the UK, from three Ministry of Defence statistics releases.", body=pagehead(
    "How much UK defence money goes abroad",
    "Three Ministry of Defence statistics releases, published between September and December 2026, show how much the UK spends on defence, how much of it is spent with industry, and how much is spent outside the UK.",
    ["UK defence spending"],
    '<div class="actions"><a class="btn btn-brass" href="services.html">How Capital helps</a><a class="btn btn-ghost" href="#src-title">Sources</a></div>') + f"""
<section class="section" aria-labelledby="num-title"><div class="wrap two">
  <div><span class="kicker" aria-hidden="true"></span><h2 id="num-title">The headline numbers</h2></div>
  <div>
    <ul class="facts">
      <li><b>UK defence spending in 2026</b><span>$110.3 billion, or 2.56% of GDP, up from 2.32% in 2025. That makes the UK NATO's third-largest defence spender, after the United States and Germany. NATO estimate, in US dollars at 2026 prices.</span></li>
      <li><b>Where it is heading</b><span>At the 2025 Hague Summit, NATO allies agreed to spend at least 3.5% of GDP on defence by 2035.</span></li>
      <li><b>Equipment</b><span>37% of UK defence spending went on equipment in 2026, up from 24% in 2020.</span></li>
      <li><b>Spending with industry</b><span>The Ministry of Defence spent £40.4 billion with industry and commerce in 2025/26.</span></li>
      <li><b>Spent outside the UK</b><span>15% of that, or roughly £6 billion by our calculation from the Ministry of Defence's figures. The other 85% was spent with industry in the UK.</span></li>
    </ul>
  </div>
</div></section>

<section class="section stone" aria-labelledby="abroad-title"><div class="wrap two">
  <div><span class="kicker" aria-hidden="true"></span><h2 id="abroad-title">Where the overseas money goes</h2><p class="sub">Ministry of Defence figures for 2025/26.</p></div>
  <div>
    <ul class="facts">
      <li><b>US Foreign Military Sales</b><span>£744 million, £121 million more than the year before. The largest items were Chinook (£238 million) and Apache (£106 million).</span></li>
      <li><b>Payments to foreign governments</b><span>£1.5 billion. The Ministry of Defence's contracts statistics also show £919 million paid to the US Government and £358 million to the US Treasury, mainly for F-35 and Trident under international collaborative agreements.</span></li>
      <li><b>Equipment from overseas industry</b><span>£1.7 billion, 43% of the Ministry of Defence's spending with overseas industry.</span></li>
    </ul>
  </div>
</div></section>

<section class="section" aria-labelledby="count-title"><div class="wrap two">
  <div><span class="kicker" aria-hidden="true"></span><h2 id="count-title">How it is counted</h2></div>
  <div class="prose">
    <p>The Ministry of Defence records its spending with industry by where the work is done, not by who owns the company. Work carried out in the UK by the British arms of overseas groups therefore counts as UK spending.</p>
    <p>Not all of the money spent abroad can carry an offset obligation. The <a href="{OFFSET_POLICY_URL}">UK Offset Policy</a> normally applies to overseas contracts of £50 million or more. Collaborative programmes whose workshare is governed by a treaty or other government-to-government arrangement, such as F-35 and AUKUS, are outside it.</p>
    <p>The NATO figures are estimates in US dollars at 2026 prices and are not official statistics. The Ministry of Defence's figures are rounded, so totals may not add up exactly.</p>
  </div>
</div></section>

<section class="section stone" aria-labelledby="conc-title"><div class="wrap two">
  <div><span class="kicker" aria-hidden="true"></span><h2 id="conc-title">Where the money is concentrated</h2><p class="sub">Ministry of Defence figures for 2025/26.</p></div>
  <div>
    <ul class="facts">
      <li><b>Ten largest suppliers</b><span>40% of the Ministry of Defence's £43.4 billion procurement spending.</span></li>
      <li><b>Without competition</b><span>47% of payments, and 51% of new contracts by number.</span></li>
    </ul>
  </div>
</div></section>

<section class="section" aria-labelledby="mean-title"><div class="wrap two">
  <div><span class="kicker" aria-hidden="true"></span><h2 id="mean-title">What it means</h2></div>
  <div>
    <ul class="facts">
      <li><b>For overseas suppliers</b><span>The UK budget is rising and equipment's share has grown. Overseas defence contracts worth £50 million or more normally fall under the <a href="uk-offset-policy.html">UK Offset Policy</a>, so the time to plan UK partnerships is before the bid.</span></li>
      <li><b>For UK companies</b><span>With 40% of spending going to ten companies and about half of payments made without competition, most smaller firms reach Ministry of Defence money through the large suppliers. Being on their teams is what counts. <a href="early-market-engagement.html">Read the guide for UK suppliers</a></span></li>
    </ul>
  </div>
</div></section>

<section class="section stone" aria-labelledby="src-title"><div class="wrap two">
  <div><span class="kicker" aria-hidden="true"></span><h2 id="src-title">Sources</h2></div>
  <div class="prose">
    {SPEND_SOURCES}
    <div class="note"><b>A plain-English summary, not legal or investment advice.</b> The publications on GOV.UK are the authority. Contains public sector information licensed under the <a href="https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/">Open Government Licence v3.0</a>.</div>
  </div>
</div></section>
{band("Talk to Capital", "Whether you are an overseas supplier planning for the UK Offset Policy or a UK company aiming for a place on a bidder's team, tell us what you are working on and we will arrange a first conversation. Offset advisory work is delivered through Constructive Edge. We reply within two working days.")}""")

# ---------------------------------------------------------------- policy papers and official updates
# These two pages mirror the UK National Offset Council's (nationaloffsetcouncil.uk/papers.html and /updates.html);
# Stephen asked on 1 Dec 2026 for everything on the Council site to appear on this site too. Keep PAPERS in step
# with PAPERS in the Council's tools/build_noc.py. The official updates come from tools/gov_updates.json, which the
# "Weekly offset alerts" workflow copies every hour from nationaloffsetcouncil.uk/data/gov_updates.json.
GOVUK = {
    "policy": "https://www.gov.uk/government/publications/uk-offset-policy/uk-offset-policy",
    "greenbook": "https://www.gov.uk/government/publications/the-green-book-appraisal-and-evaluation-in-central-government/the-green-book-2026",
    "sdr": "https://www.gov.uk/government/publications/the-strategic-defence-review-2025-making-britain-safer-secure-at-home-strong-abroad",
    "dis": "https://www.gov.uk/government/publications/defence-industrial-strategy-2025-making-defence-an-engine-for-growth",
    "dip": "https://www.gov.uk/government/publications/the-defence-investment-plan",
    "dfis": DFIS_URL,
    "eme": EME_URL,
    "ide": IDE_URL,
    "footprint": "https://www.gov.uk/government/publications/uk-defence-footprint-2026-rearm-the-country-reindustrialise-our-communities",
    "lis": "https://www.gov.uk/government/publications/land-industrial-strategy",
    "nsbs": "https://www.gov.uk/government/publications/refresh-to-the-national-shipbuilding-strategy",
    "cas": "https://www.gov.uk/government/publications/combat-air-strategy-an-ambitious-vision-for-the-future",
    "dss": "https://www.gov.uk/government/publications/defence-space-strategy-operationalising-the-space-domain",
}
# ---------------------------------------------------- Summaries of the remaining policy papers
# Drafted 10 Dec 2026 for Stephen's approval. Plain-English summaries of eight documents on GOV.UK, each checked
# against the document's own text (the two- and four-page summaries where the MOD published them). The same wording
# appears on the other site: build_noc.py (UK National Offset Council) and build.py (Capital Services).
# Placeholders: {offset} becomes "Offset" on UK-NOC and "offset" on Capital; {ask} introduces the questions.
SUMMARIES = [
    dict(key="sdr", slug="strategic-defence-review.html", related=[('defence-industrial-strategy.html', 'The Defence Industrial Strategy 2025 in brief'), ('defence-investment-plan.html', 'The Defence Investment Plan in brief')], h1="The Strategic Defence Review 2025 in brief",
         crumb="Strategic Defence Review 2025", read="Read the review on GOV.UK", doc="review",
         desc="A plain-English summary of the Strategic Defence Review 2025, published on 2 June 2025: the five big shifts, the key commitments, and what it may mean for offset.",
         lede="On 2 June 2025 the Government published the Strategic Defence Review 2025, Making Britain Safer: secure at home, strong abroad. It is a root-and-branch review of UK Defence, led by Lord Robertson of Port Ellen, General Sir Richard Barrons and Dr Fiona Hill. The Government accepted all 62 of its recommendations.",
         why=["The review says the threats the UK faces are more serious and less predictable than at any time since the end of the Cold War. Its answer is a move to warfighting readiness, to deter threats and strengthen security in the Euro-Atlantic.",
              "It sets the direction for the papers that followed. In February 2025 the Prime Minister announced defence spending rising to 2.5% of GDP by 2027, and to 3% in the next Parliament when fiscal and economic conditions allow. The Defence Investment Plan of June 2026 sets out how the money will deliver the review's vision."],
         points_title="The five big shifts", points_sub="How the review describes the change it wants.",
         points=[("Warfighting readiness", "A more lethal &lsquo;integrated force&rsquo;, equipped for the future, and stronger defence of the UK at home."),
                 ("Engine for growth", "Jobs and prosperity through a new partnership with industry, radical reform of procurement and backing for UK businesses."),
                 ("NATO first", "Stepping up on European security by leading in NATO, with stronger nuclear forces, new technology and updated conventional capabilities."),
                 ("Lessons from Ukraine", "Using drones, data and digital warfare to make the Armed Forces stronger and safer."),
                 ("Whole of society", "Wider involvement in national resilience, and a renewed contract with those who serve.")],
         more_title="Key commitments", more_intro="The review's headline announcements include:",
         more=["Munitions: £6 billion this Parliament, including £1.5 billion for an &lsquo;always on&rsquo; pipeline and at least six new munitions and energetics factories in the UK, creating more than 1,000 jobs",
               "Submarines: up to 12 conventionally armed, nuclear-powered attack submarines through the AUKUS programme",
               "The sovereign warhead programme: £15 billion this Parliament, supporting more than 9,000 jobs",
               "Up to 7,000 new long-range weapons, supporting around 800 jobs in the UK",
               "Up to £1 billion of new funding for homeland air and missile defence, and up to £1 billion for a Digital Targeting Web in 2027",
               "£400 million for UK Defence Innovation to invest in UK-based companies, and a new Defence Exports Office",
               "At least £7 billion this Parliament for military accommodation, including more than £1.5 billion of new investment in family housing",
               "An aim to increase full-time troops to at least 76,000 in the next Parliament"],
         offset_intro="The review calls Defence an engine for growth. The Defence Industrial Strategy that followed committed to an {offset} policy, and the UK Offset Policy was published on 30 October 2026. {ask}",
         questions=["Which of the review's large purchases, such as long-range weapons and air defence, will come from overseas suppliers and so may carry {offset} obligations?",
                    "Programmes whose workshare is set by a treaty, such as AUKUS, are outside {offset}. How much of the review's spending does that leave in scope?",
                    "How can UK companies, especially SMEs, win work in munitions, drones and the Digital Targeting Web?"]),

    dict(key="dis", slug="defence-industrial-strategy.html", related=[('defence-investment-plan.html', 'The Defence Investment Plan in brief'), ('early-market-engagement.html', 'The Early Market Engagement Playbook')], h1="The Defence Industrial Strategy 2025 in brief",
         crumb="Defence Industrial Strategy 2025", read="Read the strategy on GOV.UK", doc="strategy",
         desc="A plain-English summary of the Defence Industrial Strategy 2025, published on 8 September 2025: what it does for places, skills, innovation, exports and procurement, and what it may mean for offset.",
         lede="On 8 September 2025 the Ministry of Defence published the Defence Industrial Strategy 2025: Making Defence an Engine for Growth, the defence sector plan of the UK's Modern Industrial Strategy. Its vision is that people across the UK feel the benefit of rising defence spending, and that the UK has a more competitive, integrated, innovative and resilient defence sector.",
         why=["The strategy turns the Strategic Defence Review's &lsquo;engine for growth&rsquo; into actions. The Defence Secretary summed it up as reforming procurement, innovating at wartime pace and growing the industrial base.",
              "It is also where the Government first committed to an {offset} policy: when the UK buys from overseas suppliers, the British economy should be strengthened in return through new jobs and new technologies."],
         points_title="What the strategy does", points_sub="The main measures, as the strategy sets them out.",
         points=[("Places and skills", "£250 million of Defence Growth Deals, starting in Plymouth, South Yorkshire, Scotland, Wales and Northern Ireland; a £182 million skills package, including five Defence Technical Excellence Colleges; and about 24,000 apprentices a year supported by the MOD."),
                 ("Backing UK-based businesses", "£28.8 billion of MOD spending with UK industry in 2023/24, about £420 per person; a target to increase MOD spending with SMEs by £2.5 billion by May 2028; and a UK {offset} regime, subject to consultation."),
                 ("Innovation", "£400 million for UK Defence Innovation, a new organisation in the MOD; easier access to test and evaluation; and Dstl spending £413 million in a year with UK-based companies on 1,128 technology solutions."),
                 ("A resilient industrial base", "£1.5 billion for UK munitions production, with &lsquo;always on&rsquo; production and six new energetics factories; a Defence Supply Chain Capability Programme; and stress testing and wargaming with industry."),
                 ("Exports and partners", "A new Office of Defence Exports; UK Export Finance's overall capacity up £20 billion to £80 billion, and its direct lending up £3 billion to £13 billion; and new international partnerships."),
                 ("Fixing procurement", "The Defence Investment Plan as a ten-year signal of intent, a five-year Acquisition Pipeline of planned procurements, and modernised procurement: market segmentation, digital acquisition and faster decisions.")],
         offset_intro="The strategy says {offset} can open global supply chains to UK firms, boost the industrial base and create jobs, and points to Australia, Norway and the Republic of Korea. The UK Offset Policy was published on 30 October 2026. {ask}",
         questions=["How will {offset} work alongside the SME target and the Defence Growth Deals, so that {offset} activity reaches smaller firms and the regions?",
                    "Will the Acquisition Pipeline show early which purchases are likely to carry {offset} obligations?",
                    "The strategy highlights how Australia balances building sovereign capability with keeping strategic partnerships. How should the UK strike that balance?"]),

    dict(key="dip", slug="defence-investment-plan.html", related=[('strategic-defence-review.html', 'The Strategic Defence Review 2025 in brief'), ('defence-finance-strategy.html', 'The Defence Finance and Investment Strategy in brief')], h1="The Defence Investment Plan in brief",
         crumb="Defence Investment Plan", read="Read the plan on GOV.UK", doc="plan",
         desc="A plain-English summary of the Defence Investment Plan, published on 30 June 2026 and backed by £298 billion over four years: where the money goes, and what it may mean for offset.",
         lede="On 30 June 2026 the Ministry of Defence published the Defence Investment Plan: Equipping our forces, defending our future. Backed by £298 billion over the next four years, it summarises the major investment choices the Government has made to deliver the 2025 Strategic Defence Review. It is not the whole defence budget, but it shows Parliament, the public and industry how the extra money is being spent.",
         why=["For industry, it is a guide to what Defence plans to buy. The plan is built around three areas: transforming the Armed Forces, backing British jobs and businesses, and stepping up UK leadership in European security.",
              "It expects the spending to create nearly 60,000 new jobs compared with 2023/24. It also repeats the commitment to an {offset} regime, so that when the UK buys from abroad, British jobs and benefits are created."],
         points_title="Where the money goes", points_sub="Selected commitments, over the next four years unless stated.",
         points=[("Autonomy", "Over £5 billion on autonomous systems, and a new Defence Uncrewed Systems Centre in Swindon."),
                 ("Land", "Over £20 billion to multiply the Army's lethality ten times, including long-range missiles, armoured vehicles and autonomous systems."),
                 ("Air", "Over £1.1 billion to upgrade Typhoon and keep it flying into the 2040s, more F-35s, £300 million for Collaborative Combat Aircraft, and £8.6 billion for GCAP."),
                 ("Sea", "£1.3 billion for autonomous surface and sub-surface vessels and a future Common Combat Vessel, and £7.2 billion on a combined force of 13 Type 26 frigates with Norway, five Type 31 frigates and Fleet Solid Support ships."),
                 ("Nuclear", "Over £20 billion more for the Defence Nuclear Enterprise than in the previous four years."),
                 ("Munitions", "£11.1 billion on munitions and weapons, with at least six new energetics factories by 2030."),
                 ("Joining up and protecting", "£1.8 billion for the Digital Targeting Web, £2.5 billion for cyber and electromagnetic capability, £790 million for integrated air and missile defence, and £330 million to protect critical underwater infrastructure."),
                 ("Innovation and people", "£1.6 billion for UK Defence Innovation, three above-inflation pay rises, and £9 billion over ten years for military housing.")],
         offset_intro="The Government has committed to spend 3% of GDP on defence in the next Parliament and, with NATO allies, 3.5% by 2035. {ask}",
         questions=["Which of these purchases will come from overseas suppliers and pass the £50 million threshold at which {offset} normally applies?",
                    "The plan includes collaborative programmes such as GCAP and F-35, whose workshare is set by treaties and government-to-government arrangements, so they are outside {offset}. How much of the plan's spending does that leave in scope?",
                    "Autonomy, munitions and air defence take much of the new money. How can UK suppliers position early for that work?"]),

    dict(key="footprint", slug="uk-defence-footprint.html", related=[('defence-investment-plan.html', 'The Defence Investment Plan in brief'), ('uk-defence-spending.html', 'How much UK defence money goes abroad')], h1="UK Defence Footprint 2026 in brief",
         crumb="UK Defence Footprint 2026", read="Read the report on GOV.UK", doc="report",
         desc="A plain-English summary of UK Defence Footprint 2026, published on 27 October 2026: MOD spending with UK industry, jobs, skills and investment across the UK, and what it may mean for offset.",
         lede="On 27 October 2026 the Ministry of Defence published UK Defence Footprint 2026: Rearm the country, reindustrialise our communities. It shows, nation by nation and region by region, where defence money is spent, the jobs it supports and the companies involved.",
         why=["The report says economic growth is one of the MOD's three top priorities, alongside deterrence and opportunity. It is the Government's own account of how defence spending reaches each part of the UK, and a map of where defence suppliers already work.",
              "It names the strengths of each area, from shipbuilding and marine engineering in Scotland to armoured vehicles and optics in Wales, missile systems in Northern Ireland, submarines in the North West, engines in the East Midlands and helicopters in the South West."],
         points_title="The headline numbers", points_sub="UK figures from the report.",
         points=[("Spending with UK industry", "£34.1 billion in 2025/26, up 3% on the year before: about £490 for each person in the UK."),
                 ("Small and medium-sized firms", "£1.3 billion spent directly with SMEs, and more than 2,000 new contracts, over 500 of them directly with SMEs."),
                 ("Jobs", "274,000 jobs in UK industry supported by MOD spending in 2024/25, up 10%, and more than 24,000 MOD apprenticeships."),
                 ("People", "132,280 UK Regular Forces and 52,940 MOD civil servants in the UK, as at 1 April 2026.")],
         more_title="What it highlights", more_intro="Alongside the regional pages, the report sets out:",
         more=["Five Defence Growth Deals, now live, backed by £250 million over five years: Plymouth, South Yorkshire, Scotland, Wales and Northern Ireland",
               "More than £20 billion more for the Defence Nuclear Enterprise from 2026/27 to 2029/30 than in the previous four years, with its workforce of over 47,000 expected to grow to about 65,000 by 2030",
               "A £182 million skills package, with Defence Technical Excellence Colleges in Plymouth, Yeovil, Lincoln, Blackpool and Rotherham, one in Wales and up to two in Scotland",
               "Defence opportunities for 40,000 young people a year by 2030, rising to 50,000 by 2035",
               "UK Defence Innovation, with a ring-fenced £400 million a year, £1.6 billion by 2030",
               "2025 expected to have been the best year for British defence exports since records began, including a £10 billion deal with Norway"],
         offset_intro="The report counts UK benefit in spending, jobs and places. {ask}",
         questions=["Could the regional pages help overseas suppliers find UK partners for {offset} work across the whole country?",
                    "Will {offset} activity be reported alongside the MOD's own figures for UK spending and jobs?",
                    "Could the Defence Growth Deals become focal points for {offset} investment?"]),

    dict(key="lis", slug="land-industrial-strategy.html", related=[('strategic-defence-review.html', 'The Strategic Defence Review 2025 in brief'), ('defence-investment-plan.html', 'The Defence Investment Plan in brief')], h1="The Land Industrial Strategy in brief",
         crumb="Land Industrial Strategy", read="Read the strategy on GOV.UK", doc="strategy",
         desc="A plain-English summary of the Land Industrial Strategy, published in May 2022: how the Army, the MOD and industry will work together on land capability, and what it may mean for offset.",
         lede="In May 2022 the Ministry of Defence published the Land Industrial Strategy. It sets out how the Army, the wider Ministry of Defence and industry will work together to get the most from investment in Army modernisation, in a way that also creates opportunity for UK industry and the economy. It was published before the 2025 Strategic Defence Review and Defence Industrial Strategy, which now set the overall direction.",
         why=["The strategy explains why the UK land industry contracted and consolidated over many years: unstable priorities, a &lsquo;feast and famine&rsquo; cycle of investment, and a lack of transparency.",
              "It focuses on specialised military equipment and services where the Army is the main customer and there are few suppliers. Capabilities shared with the other Services, such as complex weapons, are covered by other strategies."],
         points_title="What the strategy does", points_sub="Its ways of working and early actions.",
         points=[("A wider view of value", "Buying decisions that count operational independence and social value, through a Land Industrial Strategy Objectives Framework, with an ambition for future land procurements to contribute at least 20% to social value outcomes."),
                 ("Steadier investment", "Longer-term investment and partnering, and better portfolio management, to end the boom-and-bust cycle and give industry the confidence to invest in technology and skills."),
                 ("Design skills and IP", "Strategic partnerships that secure the design and systems engineering skills the Army needs for frequent upgrades, and co-investment with industry in new technology to secure critical UK skills and intellectual property."),
                 ("Innovation", "More investment in research and experimentation, a new Experimentation and Trials Group to give industry access to users, and a technology pipeline into fielded equipment."),
                 ("Transparency", "An overview of future land investment, to be developed into a longer-term plan shared with industry through a Land Enterprise Working Group."),
                 ("International", "Early consideration of collaboration with allies on major projects, including UK workshare options, and a Land Capability Campaigns Office to win a bigger share of land exports.")],
         offset_intro="The strategy already asks what the UK gets from international collaboration, from workshare to intellectual property. {ask}",
         questions=["How will that sit alongside {offset} when land equipment is bought from overseas suppliers?",
                    "Could {offset} help rebuild the UK land supply chain that the strategy says has contracted?",
                    "How will social value commitments and {offset} credit fit together on the same contract?"]),

    dict(key="nsbs", slug="national-shipbuilding-strategy.html", related=[('strategic-defence-review.html', 'The Strategic Defence Review 2025 in brief'), ('defence-investment-plan.html', 'The Defence Investment Plan in brief')], h1="The National Shipbuilding Strategy refresh in brief",
         crumb="National Shipbuilding Strategy refresh", read="Read the strategy on GOV.UK", doc="strategy",
         desc="A plain-English summary of the refreshed National Shipbuilding Strategy, published in March 2022: the 30-year pipeline, finance, green technology, exports and skills, and what it may mean for offset.",
         lede="In March 2022 the Government published a refresh of the 2017 National Shipbuilding Strategy. It widens the strategy from naval ships to the whole UK shipbuilding enterprise: design, build, integration, testing, repair, refit and support of warships, commercial vessels, workboats and their systems. Submarines are not included. It was published before the 2025 Strategic Defence Review and Defence Industrial Strategy, which now set the overall direction.",
         why=["The Government says shipbuilding supports 42,600 jobs across the country and adds £2.8 billion to the UK economy. The refresh promised over £4 billion of government investment in shipyards and suppliers and, for the first time, a 30-year pipeline of more than 150 new naval and civil vessels for the UK Government and the devolved administrations.",
              "It points to the Type 31 contracts and to exports of the Type 26 design to Canada and Australia as early successes. Since then, the 2026 Defence Investment Plan has committed £7.2 billion to Type 26 frigates with Norway, Type 31 frigates and Fleet Solid Support ships."],
         points_title="What the strategy does", points_sub="Its main measures.",
         points=[("Organisation", "A National Shipbuilding Office to give a joined-up approach across government."),
                 ("Demand signal", "The 30-year cross-government shipbuilding pipeline, and the policy objectives behind government ship procurement."),
                 ("Finance", "A model for a Home Shipbuilding Credit Guarantee Scheme to level the playing field for orders placed in UK yards, alongside support from UK Export Finance."),
                 ("Green technology", "£206 million to set up the UK Shipping Office for Reducing Emissions, to commercialise green shipping technology."),
                 ("Exports", "A Maritime Capability Campaign Office in what was then the Department for International Trade, as the exports arm of the National Shipbuilding Office."),
                 ("Skills", "A UK Shipbuilding Skills Taskforce reporting to the National Shipbuilding Office.")],
         offset_intro="The refresh stresses that much of shipbuilding's value lies beyond the hull, in systems and the supply chain. {ask}",
         questions=["Where overseas systems and sub-systems go into UK-built ships, could {offset} help bring that work to UK suppliers?",
                    "Could the 30-year pipeline help overseas suppliers plan {offset} activity in the maritime sector?"]),

    dict(key="cas", slug="combat-air-strategy.html", related=[('strategic-defence-review.html', 'The Strategic Defence Review 2025 in brief'), ('defence-investment-plan.html', 'The Defence Investment Plan in brief')], h1="The Combat Air Strategy in brief",
         crumb="Combat Air Strategy", read="Read the strategy on GOV.UK", doc="strategy",
         desc="A plain-English summary of the Combat Air Strategy, published in July 2018, which launched the programme to replace Typhoon, and what it may mean for offset.",
         lede="In July 2018 the Ministry of Defence published the Combat Air Strategy: An ambitious vision for the future. It set out how the UK would keep the ability to choose how it meets future combat air needs, and launched the programme to deliver a successor to Typhoon. It was published before the 2025 Strategic Defence Review and Defence Industrial Strategy, which now set the overall direction.",
         why=["The strategy described a sector with annual turnover of over £6 billion, directly supporting over 18,000 jobs and more than 2,000 companies across the UK. It argued that a strong national combat air sector gives the UK choice in how it provides capability, without relying on others.",
              "The programme it launched to replace Typhoon is now GCAP, under which Italy, Japan and the UK will develop a sixth-generation aircraft. The 2026 Defence Investment Plan commits £8.6 billion to it."],
         points_title="What the strategy does", points_sub="Its main commitments.",
         points=[("Today's fleet", "Typhoon and F-35 at the core for decades, with Typhoon continuously upgraded."),
                 ("Technology and IP", "Nearly £2 billion over ten years in the Future Combat Air System Technology Initiative, to invest in UK design engineering skills and generate UK intellectual property."),
                 ("Typhoon's successor", "A new acquisition programme, with a strategic outline business case by the end of 2018 and an initial acquisition decision by the end of 2020."),
                 ("National value", "A National Value Framework to balance military capability, international influence, and economic and prosperity benefits."),
                 ("Partners", "International partnering as fundamental, building on Tornado, Typhoon and F-35."),
                 ("Industry", "A more open, sustainable industrial base that invests in its own future and breaks the cycle of ever-longer, more expensive programmes.")],
         offset_intro="The strategy puts UK intellectual property and design skills at the heart of national value. {ask}",
         questions=["Could {offset} on future air purchases from overseas be judged in the same way, by the design skills and intellectual property it brings to the UK?",
                    "Collaborative programmes such as GCAP and F-35 are outside {offset}, because their workshare is set between governments. Which other air purchases from overseas suppliers might be in scope?"]),

    dict(key="dss", slug="defence-space-strategy.html", related=[('strategic-defence-review.html', 'The Strategic Defence Review 2025 in brief'), ('defence-investment-plan.html', 'The Defence Investment Plan in brief')], h1="The Defence Space Strategy in brief",
         crumb="Defence Space Strategy", read="Read the strategy on GOV.UK", doc="strategy",
         desc="A plain-English summary of the Defence Space Strategy, published in February 2022: UK Space Command, the £1.4 billion of new investment, and what it may mean for offset.",
         lede="In February 2022 the Ministry of Defence published the Defence Space Strategy: Operationalising the Space Domain. It supports the National Space Strategy of September 2021 and sets out how Defence will protect and defend UK interests in space, now an operational domain alongside land, sea, air and cyberspace. It was published before the 2025 Strategic Defence Review and Defence Industrial Strategy, which now set the overall direction.",
         why=["Daily life depends on space, from communications and banking to transport, weather forecasting and navigation, and so do military operations. The strategy treats space as contested: as well as natural hazards and debris, hostile actors seek advantage there.",
              "UK Space Command leads space operations, the generation of forces and capability programmes, under a single joint command. The 2026 Defence Investment Plan continues to invest in it, including in space control."],
         points_title="What the strategy does", points_sub="Its main measures; sums are over ten years.",
         points=[("New money", "A further £1.4 billion, on top of existing commitments."),
                 ("Secure communications", "More than £5 billion already committed to Skynet 6 satellite communications."),
                 ("Surveillance from space", "Over £970 million for a range of sensors in orbit, such as radar satellite constellations."),
                 ("Awareness and control", "Over £85 million for space domain awareness, and over £145 million to protect UK space capabilities against hostile acts."),
                 ("Command and people", "Over £135 million to develop UK Space Command and its workforce, and a National Space Operations Centre with the UK Space Agency."),
                 ("Own, collaborate or access", "A framework to decide which capabilities the UK must own on a sovereign basis, which it can share with allies, and which it can buy from the commercial market.")],
         offset_intro="The &lsquo;own, collaborate or access&rsquo; framework is a deliberate choice about what the UK must control itself. {ask}",
         questions=["Could {offset} help build UK capability in the areas the UK chooses to own?",
                    "Where Defence buys space services commercially from overseas providers, could those purchases pass the {offset} threshold?"]),
]


def _fill(text, offset_word, ask):
    return text.replace("{offset}", offset_word).replace("{ask}", ask)


def summary_cap(s):
    f = lambda x: _fill(x, "offset", "That raises questions for overseas suppliers and UK companies:")
    url = GOVUK[s["key"]]
    sections = []
    sections.append(("why", "Why it matters", "", '<div class="prose">' + "".join(f"<p>{f(p)}</p>" for p in s["why"]) + "</div>"))
    facts = "".join(f"<li><b>{k}</b><span>{f(v)}</span></li>" for k, v in s["points"])
    sections.append(("main", s["points_title"], f'<p class="sub">{s["points_sub"]}</p>', f'<div><ul class="facts">{facts}</ul></div>'))
    if s.get("more"):
        items = "".join(f"<li>{f(m)}</li>" for m in s["more"])
        sections.append(("more", s["more_title"], "", f'<div class="prose"><p>{s["more_intro"]}</p><ul>{items}</ul></div>'))
    qs = "".join(f"<li>{f(q)}</li>" for q in s["questions"])
    nxt = " and ".join(f'<a href="{h}">{t}</a>' for h, t in s["related"])
    sections.append(("off", "What it means for offset", "", f"""<div class="prose">
    <p>{f(s["offset_intro"])}</p>
    <ul>{qs}</ul>
    <p>Read next: {nxt}.</p>
    <div class="note"><b>A plain-English summary, not legal or investment advice.</b> The <a href="{url}">{s["doc"]}</a> on GOV.UK is the authority. Contains public sector information licensed under the <a href="https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/">Open Government Licence v3.0</a>.</div>
  </div>"""))
    body = pagehead(s["h1"], s["lede"], [("policy-papers.html", "Policy papers"), s["crumb"]],
                    f'<div class="actions"><a class="btn btn-brass" href="{url}">{s["read"]}</a><a class="btn btn-ghost" href="uk-offset-policy.html">The UK Offset Policy in brief</a></div>')
    for i, (sid, title, sub, inner) in enumerate(sections):
        body += f"""
<section class="section{' stone' if i % 2 else ''}" aria-labelledby="{sid}-title"><div class="wrap two">
  <div><span class="kicker" aria-hidden="true"></span><h2 id="{sid}-title">{title}</h2>{sub}</div>
  {inner}
</div></section>"""
    return body + band()


for _s in SUMMARIES:
    PAGES[_s["slug"]] = dict(title=_s["h1"], current="policy-papers.html", desc=_s["desc"], body=summary_cap(_s))


PAPERS = [
    ("UK offset", [
        ("The UK Offset Policy", "policy", "Ministry of Defence", "30 October 2026",
         "The policy itself: when offset applies, the obligation, the Offset Authority and how credit is given.",
         ("The UK Offset Policy in brief", "uk-offset-policy.html")),
        ("The Green Book (2026)", "greenbook", "HM Treasury", "February 2026",
         "Government guidance on appraisal. The Offset Authority's value framework will be consistent with its principles.",
         ("UK offset and the Green Book", "uk-offset-green-book.html")),
    ]),
    ("Defence and industry", [
        ("The Strategic Defence Review 2025: Making Britain Safer", "sdr", "Ministry of Defence", "2 June 2025",
         "The government's root-and-branch review of UK Defence.", ("The Strategic Defence Review 2025 in brief", "strategic-defence-review.html")),
        ("Defence Industrial Strategy 2025: Making Defence an Engine for Growth", "dis", "Ministry of Defence", "8 September 2025",
         "The defence sector plan of the UK's Modern Industrial Strategy.", ("The Defence Industrial Strategy 2025 in brief", "defence-industrial-strategy.html")),
        ("The Defence Investment Plan", "dip", "Ministry of Defence", "30 June 2026",
         "The major investment choices for UK Defence, backed by £298 billion over four years.", ("The Defence Investment Plan in brief", "defence-investment-plan.html")),
        ("The Defence Finance and Investment Strategy", "dfis", "Ministry of Defence", "1 December 2026",
         "How the Government will draw private finance and investment into UK defence, alongside public spending.",
         ("The Defence Finance and Investment Strategy in brief", "defence-finance-strategy.html")),
        ("International defence expenditure: 2026", "ide", "Ministry of Defence", "10 December 2026",
         "NATO countries' defence spending in 2026, including the UK's share of GDP, its ranking and its spending on equipment.",
         ("How much UK defence money goes abroad", "uk-defence-spending.html")),
        ("Defence Early Market Engagement Playbook", "eme", "Ministry of Defence", "8 December 2026",
         "How Defence will involve industry in shaping capability problems before it sets requirements or launches competitions.",
         ("The Early Market Engagement Playbook in brief", "early-market-engagement.html")),
        ("UK Defence Footprint 2026", "footprint", "Ministry of Defence", "27 October 2026",
         "The Ministry of Defence's report on its spending with UK industry and the jobs it supports.", ("UK Defence Footprint 2026 in brief", "uk-defence-footprint.html")),
    ]),
    ("Land, sea, air and space", [
        ("Land Industrial Strategy", "lis", "Ministry of Defence", "May 2022",
         "How the Army, the wider Ministry of Defence and industry will work together on land capability.", ("The Land Industrial Strategy in brief", "land-industrial-strategy.html")),
        ("Refresh to the National Shipbuilding Strategy", "nsbs", "Ministry of Defence", "March 2022",
         "Naval and civil shipbuilding, with a 30-year pipeline of more than 150 government vessels.", ("The National Shipbuilding Strategy refresh in brief", "national-shipbuilding-strategy.html")),
        ("Combat Air Strategy: An ambitious vision for the future", "cas", "Ministry of Defence", "July 2018",
         "The UK's strategic approach to its combat air sector.", ("The Combat Air Strategy in brief", "combat-air-strategy.html")),
        ("Defence Space Strategy: Operationalising the Space Domain", "dss", "Ministry of Defence", "February 2022",
         "How Defence will protect and defend UK and allied interests in space.", ("The Defence Space Strategy in brief", "defence-space-strategy.html")),
    ]),
]

def paper_list(items):
    rows = []
    for title, key, by, when_text, text, also in items:
        extra = f'<p class="a-sum">Our summary: <a href="{also[1]}">{also[0]}</a></p>' if also else ""
        rows.append(f"""<li>
      <div class="a-meta"><b>{html.escape(by)}</b><span>{html.escape(when_text)}</span></div>
      <div>
        <h3 class="a-title"><a href="{GOVUK[key]}">{html.escape(title)}</a></h3>
        <p class="a-sum">{html.escape(text)}</p>{extra}
      </div>
    </li>""")
    return '<ul class="alerts">' + "\n    ".join(rows) + "</ul>"

def summary_cards():
    cards = []
    for _name, items in PAPERS:
        for title, key, by, when_text, text, also in items:
            if also:
                cards.append(f'<div class="col"><h3>{also[0]}</h3><p>{html.escape(text)}</p><p><a href="{also[1]}">Read the summary</a></p></div>')
    return f"""
<section class="section" id="summaries" aria-labelledby="sum-title"><div class="wrap">
  <span class="kicker" aria-hidden="true"></span><h2 class="h2" id="sum-title">Our plain&#8209;English summaries</h2>
  <p class="sub">Short guides to the main official papers: what each says, why it matters and what it may mean for offset.</p>
  <div class="cols">{"".join(cards)}</div>
</div></section>"""

PAGES["policy-papers.html"] = dict(title="Policy papers", current="policy-papers.html", desc="Plain-English summaries of the main official papers on UK defence and offset, with links to the documents on GOV.UK. Covers the UK Offset Policy, the Green Book, the Strategic Defence Review, the Defence Industrial Strategy, the Defence Investment Plan, the Defence Finance and Investment Strategy, the Early Market Engagement Playbook, and the land, sea, air and space strategies.", body=pagehead(
    "Policy papers",
    "Plain-English summaries of the main official papers on UK defence and offset, and the full list of documents. Each title links to the document on GOV.UK, which holds the current version.",
    ["Policy papers"], '<div class="actions"><a class="btn btn-brass" href="#summaries">Read the summaries</a></div>') + summary_cards() + "".join(f"""
<section class="section{' stone' if i % 2 else ''}" aria-labelledby="pp{i}-title"><div class="wrap two">
  <div><span class="kicker" aria-hidden="true"></span><h2 id="pp{i}-title">{name}</h2></div>
  <div>{paper_list(items)}{'<div class="note" style="margin-top:28px">The land, sea, air and space strategies were published before the 2025 Strategic Defence Review and the Defence Industrial Strategy, which now set the overall direction.</div>' if i == len(PAPERS) - 1 else ''}</div>
</div></section>""" for i, (name, items) in enumerate(PAPERS)) + f"""
{band()}""")

try:
    with open(os.path.join(ROOT, "gov_updates.json")) as f:
        _GU = json.load(f)
except FileNotFoundError:
    _GU = {"checked": "", "items": []}

def _long_date(iso):
    """'2026-10-30' -> '30 October 2026'."""
    if not iso:
        return ""
    d = datetime.date.fromisoformat(iso[:10])
    return f"{d.day} {d.strftime('%B %Y')}"

def update_list(items):
    rows = []
    for it in items:
        when_text = f"Published {_long_date(it.get('published', ''))}"
        if it.get("updated") and it["updated"] != it.get("published"):
            when_text += f" · Updated {_long_date(it['updated'])}"
        orgs = ", ".join(it.get("orgs") or [])
        note = f'<p class="a-sum"><i>{html.escape(it["note"])}</i></p>' if it.get("note") else ""
        rows.append(f"""<li>
      <div class="a-meta"><b>{html.escape(it.get('type') or 'Publication')}</b><span>{html.escape(when_text)}</span></div>
      <div>
        <h3 class="a-title"><a href="{html.escape(it['link'])}">{html.escape(it['title'])}</a></h3>
        <p class="a-sum">{html.escape(it.get('summary') or '')}</p>{note}<p class="a-sum">{html.escape(orgs)}</p>
      </div>
    </li>""")
    return ('<ul class="alerts">' + "\n    ".join(rows) + "</ul>") if rows else '<p class="sub">No updates yet.</p>'

_GU_CHECKED = f"Last checked {_long_date(_GU.get('checked', ''))}. " if _GU.get("checked") else ""
PAGES["official-updates.html"] = dict(title="Official updates", current="uk-offset-policy.html", desc="Publications on UK offset from the Ministry of Defence, newest first, updated automatically from GOV.UK.", body=pagehead(
    "Official updates",
    "Publications on UK offset from the Ministry of Defence, newest first. The list updates itself from GOV.UK, and each title links to the official page.",
    ["Official updates"]) + f"""
<section class="section" aria-labelledby="upd-title"><div class="wrap">
  <div class="sechead"><div><span class="kicker" aria-hidden="true"></span><h2 class="h2" id="upd-title">Latest publications</h2></div></div>
  {update_list(_GU.get("items", []))}
  <p class="retain">{_GU_CHECKED}Titles and summaries are GOV.UK's own, and GOV.UK holds the current version of each document. Contains public sector information licensed under the <a href="https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/">Open Government Licence v3.0</a>.</p>
</div></section>
{band()}""")

PAGES["industrial-participation.html"] = dict(title="UK offset and industrial participation", desc="UK offset and industrial participation: what the UK Offset Policy means for overseas defence suppliers and UK companies.", body=pagehead(
    "UK offset",
    "Under the UK Offset Policy, an overseas supplier that wins a large Ministry of Defence contract commits to deliver UK value equal to the contract, over up to ten years.",
    ["UK offset"]) + f"""
<section class="section" aria-labelledby="means-title"><div class="wrap two">
  <div><span class="kicker" aria-hidden="true"></span><h2 id="means-title">What this means for overseas suppliers</h2></div>
  <div class="prose">
    <ul>
      <li>UK partners are needed early, often before a bid is submitted.</li>
      <li>Commitments are usually met over many years, so partners must be stable and capable.</li>
      <li>Credit favours real, lasting UK value: new UK suppliers, new capability, certifications and skilled jobs. Multipliers are planned for priority sectors, regions and smaller companies.</li>
    </ul>
    <div class="note"><b>Know the rules that apply to you.</b> Read <a href="uk-offset-policy.html">the UK Offset Policy in brief</a>. Constructive Edge, in which Capital is an equal partner, can explain how it applies to your contract.</div>
  </div>
</div></section>

<section class="section stone" aria-labelledby="routes-title"><div class="wrap">
  <span class="kicker" aria-hidden="true"></span><h2 class="h2" id="routes-title">Two ways to create UK value</h2>
  <div class="cols two-up">
    <div class="col"><h3>Buy from capable UK makers now</h3><p>Place work with UK companies that already make what you need, creating UK exports from day one.</p></div>
    <div class="col"><h3>Build new UK capability</h3><p>Transfer technology, support certification or help a smaller company enter defence, creating capability that lasts beyond the contract.</p></div>
  </div>
</div></section>

<section class="section" aria-labelledby="help-title"><div class="wrap two">
  <div><span class="kicker" aria-hidden="true"></span><h2 id="help-title">What Capital does</h2></div>
  <div class="prose">
    <p>Capital helps overseas suppliers and UK companies build partnerships, work with the Ministry of Defence's procurement process, shape bids and contracts, and arrange finance. This site also offers a free <a href="uk-offset-policy.html">plain-English summary of the UK Offset Policy</a> and a weekly <a href="offset-alerts.html">defence sales round-up</a>.</p>
    <p>Capital's founder has worked on offset and industrial participation programmes for more than 25 years, across Europe, the Middle East, Asia, Africa, the Americas and Australia. <a href="about.html">About Capital</a></p>
    <p>Offset advisory work is delivered through <a href="advisory.html">Constructive Edge</a>, in which Capital is an equal partner.</p>
  </div>
</div></section>
{band()}""")

PAGES["advisory.html"] = dict(title="Offset advisory", current="about.html", desc="Offset advisory work is delivered through Constructive Edge, a global advisory group in which Capital is an equal partner.", body=pagehead(
    "Offset advisory",
    "Offset advisory work is delivered through Constructive Edge, a global advisory group in which Capital is an equal partner. Capital's other work, on UK partnerships, procurement, bids, contracts, finance and helping UK companies join new programmes, is carried out by Capital directly.",
    [("about.html", "About"), "Offset advisory"]) + f"""
<section class="section" aria-labelledby="ce-title"><div class="wrap two">
  <div><span class="kicker" aria-hidden="true"></span><h2 id="ce-title">Constructive Edge</h2></div>
  <div class="prose">
    <p>Constructive Edge is a global offset and industrial participation advisory group headquartered in Guelph, Ontario, near Toronto, Canada, with partners also based in the United States, Belgium, Australia and the UK. It supports industry programme and offset commitments worth billions of dollars for major aerospace and defence primes.</p>
    <p>For offset advisory work on an obligation or a programme, please contact Constructive Edge at <a href="https://www.constructive-edge.com">constructive-edge.com</a>.</p>
    <div class="note" style="margin-top:28px;max-width:none"><b>What Capital does.</b> UK supply chain and partnerships, Ministry of Defence procurement, bids and contracts, finance, and helping UK companies join new programmes. <a href="services.html">Capital's services</a></div>
  </div>
</div></section>
{band()}""")

# ---------------------------------------------------------------- practitioner course
# The public course outline shows structure, topics and formats only. Teaching notes, model answers,
# the Project Halcyon scenario and the course quiz questions stay in the paid materials.
COURSE_SUBJECT = "Industrial participation course: register interest"

COURSE_FIGS = [
    ("8", "core modules, plus a UK elective"),
    ("6", "public-record case studies"),
    ("13", "national offset regimes compared"),
    ("72", "knowledge-check questions"),
    ("85", "terms in the course glossary"),
    ("1", "live negotiation to finish"),
]

COURSE_OUTCOMES = [
    ("Explain the deal", "What offset, industrial participation and localisation are, why governments use them and how they differ by country."),
    ("Read a policy", "Pick out the clauses in a national offset policy that drive cost, risk and strategy."),
    ("Build a strategy", "Shape an offset strategy for a bid, and judge how it changes the chance of winning."),
    ("Place work locally", "Design direct offset and localisation projects that protect quality and schedule."),
    ("Transfer technology safely", "Design technology, research, investment and training projects that earn credit, protect core intellectual property and stay within export controls."),
    ("Do the numbers", "Calculate credit, multipliers, banked credit, penalty exposure and the true cost of an offset programme."),
    ("Negotiate", "Prepare for and conduct a negotiation with an offset authority."),
    ("Deliver cleanly", "Run a programme to close-out: governance, evidence, audits, reporting and recovery, within anti-bribery law."),
]

COURSE_PATH = [
    ("Module 1", "Before you start"),
    ("Module 2", "Read the market"),
    ("Module 3", "Plan and propose"),
    ("Modules 4 and 5", "Design the projects"),
    ("Module 6", "Value and cost"),
    ("Module 7", "Agree the terms"),
    ("Module 8", "Deliver, prove and close"),
]

COURSE_MODULES = [
    dict(num="Module 1", title="Foundations", q="What is offset, and why do governments want it?",
         topics=["What offset is, and the names countries use for it",
                 "Direct offset, indirect offset and countertrade",
                 "Why governments demand offset, and the case against it",
                 "The players, and what each of them wants"],
         facts=[("Case study", "The F-16 ‘deal of the century’, 1975"),
                ("Exercise", "Offset or not? Classifying ten proposed activities")]),
    dict(num="Module 2", title="The rules of the game", q="What do the rules allow, demand and forbid?",
         topics=["Trade law and the security exception: the myth of the open market",
                 "Anatomy of an offset regime: a twelve-point checklist",
                 "Three families of regime, compared country by country",
                 "The hard limits: bribery, export control, sanctions and competition law"],
         facts=[("Case study", "Europe’s U-turn on offsets"),
                ("Exercise", "Decode a national offset policy")]),
    dict(num="Module 3", title="Strategy and the bid", q="How do we win with an offset package we can afford?",
         topics=["Starting early: offset in the capture plan",
                 "Reading your leverage",
                 "Building the strategy and the proposal",
                 "Getting the bid approved: cost, risk and governance"],
         facts=[("Case study", "Switzerland’s F-35 offset and its regional key"),
                ("Exercise", "Strategy on a page")]),
    dict(num="Module 4", title="Direct offsets and localisation", q="How do we place work locally without hurting quality or schedule?",
         topics=["From burden to asset: localisation that wins bids",
                 "The forms of direct offset, from build-to-print to licensed production",
                 "Supply chain reality checks: qualifying a new local supplier",
                 "Structuring the deal: workshare, quality and risk"],
         facts=[("Case study", "Poland’s K2 tank localisation"),
                ("Exercise", "A supplier development plan")]),
    dict(num="Module 5", title="Technology transfer and indirect offsets", q="How do we earn credit beyond the platform without giving away the crown jewels?",
         topics=["What governments ask for, and what is commercially viable",
                 "Protecting intellectual property inside export controls",
                 "Valuing technology transfer: the cost, market and income approaches",
                 "Investment, joint ventures, research, training and export support"],
         facts=[("Case study", "Korea, from F-16 kits to aircraft exports"),
                ("Exercise", "The technology package: transfer, license or decline")]),
    dict(num="Module 6", title="The mathematics of offsets", q="What is each project worth, what will it cost, and what if we fall short?",
         topics=["How credit is valued",
                 "Multipliers, caps and discount factors",
                 "Banking, pre-crediting and transfers",
                 "Penalty exposure and the true cost of offset"],
         facts=[("Worked example", "A supplier’s credit and cost model"),
                ("Exercise", "Rebalance the plan, using the course spreadsheet")]),
    dict(num="Module 7", title="Negotiation across cultures", q="How do we agree terms we can live with?",
         topics=["The practitioner’s edge: why standard tactics fail",
                 "The offset agreement, clause by clause",
                 "Regional approaches: the Gulf, Asia, Europe and North America",
                 "Redirecting the impossible ask"],
         facts=[("Case study", "The radar that could not move, drawn from practice"),
                ("Exercise", "The negotiation plan")]),
    dict(num="Module 8", title="Delivery, audit and recovery", q="How do we deliver, prove it and recover when things slip?",
         topics=["Running an offset programme",
                 "The audit trail: causality, additionality and evidence",
                 "When delivery falls short",
                 "Penalties, disputes and close-out",
                 "Integrity in delivery"],
         facts=[("Case study", "South Africa’s arms deal offsets"),
                ("Exercise", "Year 4: recovering a programme under pressure")]),
    dict(num="Module 9 · Elective", title="The UK lens", q="What could the UK ask for, and how should companies prepare?",
         topics=["The UK’s past experience of industrial participation",
                 "What the UK has said since 2025",
                 "How a UK regime could work: a worked model",
                 "How foreign suppliers and UK companies should prepare"],
         facts=[("Case study", "Two designs compared"),
                ("Format", "One 90-minute session for UK-focused groups")]),
]

# A short public self-test. These questions are deliberately separate from the course's own knowledge checks.
COURSE_QUIZ = [
    dict(q="A sales agent you hired bribes an official to speed up approval of your offset project. Nobody at your company knew. Under the UK Bribery Act, your company:",
         opts=["Is safe, because nobody at the company knew",
               "Is liable only if the bribe was paid in the UK",
               "Can be guilty of failing to prevent bribery, unless it had adequate procedures",
               "Is liable only if a director approved the payment"],
         a=2, why="Section 7 makes a company liable when someone performing services for it pays a bribe to win or keep business for it, anywhere in the world. Its only defence is adequate procedures to prevent bribery."),
    dict(q="A local supplier invoices you £10m for new work. 40% of its value is imported material, and £2m of the order is business you already place with that supplier every year. Under a typical value-added rule, how much is eligible for credit before any multiplier?",
         opts=["£10m", "£8m", "£6m", "£4.8m"],
         a=3, why="Many regimes credit only new business, and only the share of value added locally: (£10m − £2m) × 60% = £4.8m."),
    dict(q="Under Poland’s Offset Act, what penalty applies to an obligation left unperformed?",
         opts=["100% of the unperformed value", "5% of the shortfall", "10% of the shortfall", "50% of the shortfall"],
         a=0, why="Poland’s penalty equals the unperformed obligation, and the supplier’s security must be at least the offset value. Many other regimes charge between 5% and 15%."),
    dict(q="Since 2026, which activity earns the highest multiplier under Canada’s Industrial and Technological Benefits policy?",
         opts=["Buying Canadian-made components",
               "Indigenous workforce development",
               "Investment in Canadian-owned intellectual property",
               "Direct work with small and medium-sized firms"],
         a=1, why="Canada raised Indigenous workforce development to ten times its value in 2026, its largest multiplier. Investment in Canadian-owned intellectual property earns five times, and direct work with small firms twice."),
    dict(q="Switzerland set the offset on its F-35A purchase at 60% of the contract value. Which rule also decides where the work goes?",
         opts=["At least half must go to small firms",
               "Civil exports earn double credit",
               "All of it must be direct work on the aircraft",
               "It must be shared out across the language regions"],
         a=3, why="Swiss offsets follow a regional key: 65% to German-speaking, 30% to French-speaking and 5% to Italian-speaking Switzerland."),
    dict(q="Your offset project would share US-origin technical data for a defence item with a foreign partner. Which approval do you normally need before sharing it?",
         opts=["A technical assistance agreement approved by the US State Department",
               "Your partner’s signature on a non-disclosure agreement",
               "None, once the data is more than ten years old",
               "An export licence from the buyer’s government"],
         a=0, why="Under the US International Traffic in Arms Regulations, defence services and technical data need State Department approval, usually through a technical assistance agreement, before they are shared."),
]

def course_figs_html():
    return "".join(f'<li><b>{n}</b><span>{html.escape(t)}</span></li>' for n, t in COURSE_FIGS)

def course_outcomes_html():
    return "".join(f'<li><div><b>{html.escape(b)}</b><p>{html.escape(p)}</p></div></li>' for b, p in COURSE_OUTCOMES)

def course_path_html():
    return "".join(f'<li><span class="pm">{html.escape(m)}</span><b>{html.escape(s)}</b></li>' for m, s in COURSE_PATH)

def course_modules_html():
    out = []
    for i, m in enumerate(COURSE_MODULES, 1):
        topics = "".join(f"<li>{html.escape(t)}</li>" for t in m["topics"])
        facts = "".join(f"<div><dt>{html.escape(k)}</dt><dd>{html.escape(v)}</dd></div>" for k, v in m["facts"])
        is_open = " open" if i == 1 else ""
        out.append(f"""<details class="mod" id="module-{i}"{is_open}>
      <summary><span class="mnum">{html.escape(m['num'])}</span><span class="mhead"><h3 class="mtitle">{html.escape(m['title'])}</h3><span class="mq">{html.escape(m['q'])}</span></span><span class="mtog" aria-hidden="true"></span></summary>
      <div class="mbody"><div><h4>What it covers</h4><ul class="dlist">{topics}</ul></div><div><h4>How it is taught</h4><dl class="mfacts">{facts}</dl></div></div>
    </details>""")
    return "\n    ".join(out)

def course_quiz_html():
    letters = "ABCD"
    qs = []
    for q in COURSE_QUIZ:
        opts = "".join(f'<li><button type="button" class="opt" data-i="{j}"><span class="ol" aria-hidden="true">{letters[j]}</span><span>{html.escape(o)}</span></button></li>'
                       for j, o in enumerate(q["opts"]))
        qs.append(f'<li class="q" data-answer="{q["a"]}"><p class="qtext" tabindex="-1">{html.escape(q["q"])}</p>'
                  f'<ul class="opts">{opts}</ul>'
                  f'<p class="why"><b class="verdict">Answer: {letters[q["a"]]}.</b> <span class="expl">{html.escape(q["why"])}</span></p></li>')
    n = len(COURSE_QUIZ)
    return f"""<div class="quiz" id="quiz">
      <div class="qtop"><span class="qcount">{n} questions</span><span class="qtally"></span></div>
      <ol class="qlist">{"".join(qs)}</ol>
      <p class="vh qlive" aria-live="polite"></p>
      <div class="qnav" hidden><button type="button" class="btn btn-navy qnext">Next question</button></div>
      <div class="qresult" hidden tabindex="-1">
        <p class="qbig"></p>
        <p class="qmsg" data-band="top" hidden>You clearly know the field. The in-house course can bring the rest of your team up to the same standard.</p>
        <p class="qmsg" data-band="mid" hidden>A solid base, with a gap or two. The course fills them, and adds the negotiating and delivery judgement that comes from practice.</p>
        <p class="qmsg" data-band="low" hidden>Many people new to offset score here. The course was written for exactly that starting point.</p>
        <div class="actions"><a class="btn btn-brass" href="#register">Register your interest</a><button type="button" class="btn btn-outline qagain">Try again</button></div>
      </div>
    </div>"""

PAGES["training.html"] = dict(title="Industrial participation course", desc="Strategic Industrial Participation and Offsets: a practitioner's masterclass for people new to industrial participation and offset. Eight modules, a UK elective and a live negotiation simulation, online over nine weeks or in-house over three days.", body=pagehead(
    "Industrial participation course",
    "Strategic Industrial Participation and Offsets: a practitioner's masterclass for people new to industrial participation and offset. It sets academic theory aside and concentrates on the commercial realities: winning bids, protecting margins and delivering what was promised.",
    ["Course"],
    '<div class="actions"><a class="btn btn-brass" href="#register">Register your interest</a><a class="btn btn-ghost" href="#modules">See the course structure</a></div>'
    '<p class="audience">Online over nine weeks, or in-house over three days for your team</p>') + f"""
<section class="section tight" aria-label="The course at a glance"><div class="wrap">
  <ul class="figs">{course_figs_html()}</ul>
</div></section>

<section class="section stone" aria-labelledby="for-title"><div class="wrap two">
  <div><span class="kicker" aria-hidden="true"></span><h2 id="for-title">Who the course is for</h2></div>
  <div class="prose">
    <p>People taking on offset or industrial participation responsibilities for the first time: bid and capture managers, newly appointed offset managers, commercial, contracts and procurement staff, programme managers, finance staff who cost and report offset, and executives who approve bids.</p>
    <p>It suits defence and aerospace companies bidding into markets with offset requirements, their suppliers, and UK companies and government staff who work with foreign suppliers. No prior knowledge of offset is needed.</p>
    <div class="note"><b>Course aim.</b> To turn offset obligations from a compliance cost into a competitive advantage that wins bids and protects margins.</div>
  </div>
</div></section>

<section class="section" id="test" aria-labelledby="test-title"><div class="wrap two">
  <div><span class="kicker" aria-hidden="true"></span><h2 id="test-title">How much do you already know?</h2>
    <p class="sub">Six questions that experienced offset managers should get right. It takes about two minutes, and nothing you choose is recorded.</p></div>
  {course_quiz_html()}
</div></section>

<section class="section stone" aria-labelledby="out-title"><div class="wrap">
  <span class="kicker" aria-hidden="true"></span><h2 class="h2" id="out-title">What participants will be able to do</h2>
  <ol class="steps four-up">{course_outcomes_html()}</ol>
</div></section>

<section class="section" id="modules" aria-labelledby="mod-title"><div class="wrap">
  <span class="kicker" aria-hidden="true"></span><h2 class="h2" id="mod-title">Course structure</h2>
  <p class="sub">Eight core modules follow the life of an offset obligation, from the first sight of a requirement to the completion letter. Every exercise builds the same fictional bid, so the closing negotiation draws on all of it.</p>
  <ol class="path" aria-label="The offset life cycle, module by module">{course_path_html()}</ol>
  <div class="modhead"><p class="modnote">Open a module to see what it covers and how it is taught.</p><button type="button" class="linkbtn" id="expandall" aria-expanded="false" hidden>Open all modules</button></div>
  <div class="mods">
    {course_modules_html()}
  </div>
</div></section>

<section class="section navy" id="capstone" aria-labelledby="cap-title"><div class="wrap two">
  <div><span class="kicker" aria-hidden="true"></span><h2 id="cap-title">The capstone: Project Halcyon</h2>
    <p class="sub">A live negotiation that draws on every module.</p></div>
  <div class="prose">
    <p>Every exercise in the course builds towards one fictional procurement: a £500m helicopter programme with a demanding offset authority. In the capstone, teams play the foreign supplier's capture and offset team and negotiate the industrial participation agreement against the clock.</p>
    <p>Developments during the negotiation test judgement as well as technique. Afterwards, each participant turns the result into a strategy paper for the board.</p>
    <ul class="facts">
      <li><b>Teams</b><span>Four or five people, each in a defined role</span></li>
      <li><b>Time</b><span>2.5 hours online, or up to a full day in-house</span></li>
      <li><b>Across the table</b><span>The offset authority, played by the course leader</span></li>
      <li><b>Scored on</b><span>The agreement reached, what the plan costs and covers, and how the team conducts itself</span></li>
    </ul>
  </div>
</div></section>

<section class="section" id="formats" aria-labelledby="formats-title"><div class="wrap">
  <span class="kicker" aria-hidden="true"></span><h2 class="h2" id="formats-title">Two ways to take the course</h2>
  <div class="cols two-up">
    <div class="col"><span class="meta">Online · nine weeks</span><h3>Online cohort</h3>
      <p>Work through each module at your own pace during the week: a recorded lecture of 60 to 90 minutes in short segments, about an hour of reading from official government guidelines, and an online knowledge check. Each week ends with a 60-minute live session.</p>
      <ul class="sched"><li><b>Weeks 1 to 8</b><span>One module a week</span></li><li><b>Week 9</b><span>The capstone negotiation</span></li><li><b>Week 11</b><span>Strategy paper due</span></li></ul></div>
    <div class="col"><span class="meta">In-house · three days, plus an optional fourth</span><h3>In-house intensive</h3>
      <p>Delivered to your team, two or three modules a day, each with a short exercise. The optional fourth day is the full capstone negotiation; without it, a shorter negotiation closes the third day.</p>
      <ul class="sched"><li><b>Day 1</b><span>Modules 1 to 3</span></li><li><b>Day 2</b><span>Modules 4 to 6</span></li><li><b>Day 3</b><span>Modules 7 and 8, and capstone preparation</span></li><li><b>Day 4</b><span>The capstone negotiation (optional)</span></li></ul></div>
  </div>
  <div class="note" style="margin-top:clamp(28px,4vw,40px);max-width:none"><b>UK elective.</b> For UK-focused groups, Module 9 adds one 90-minute session: online after the course, or as a half-day add-on in-house.</div>
</div></section>

<section class="section stone" aria-labelledby="cert-title"><div class="wrap">
  <span class="kicker" aria-hidden="true"></span><h2 class="h2" id="cert-title">Assessment, certificate and materials</h2>
  <div class="cols two-up">
    <div class="col"><span class="meta">Assessment</span><h3>Three steps to the certificate</h3>
      <ul class="dlist"><li>A knowledge check after each module: eight questions, with a pass mark of six.</li><li>A full role in the capstone negotiation.</li><li>A strategy paper of up to 2,500 words, marked against set criteria: pass at 60%, distinction at 75%.</li></ul>
      <p>In-house groups can take a certificate of attendance instead, without the paper.</p></div>
    <div class="col"><span class="meta">Included</span><h3>What participants receive</h3>
      <ul class="dlist"><li>A participant workbook with every exercise and the full Project Halcyon scenario</li><li>The course spreadsheet: a credit, milestone and cost model</li><li>A glossary of 85 terms</li><li>A reading pack of official guidelines and expert summaries for 15 countries</li><li>A certificate on completion</li></ul></div>
  </div>
</div></section>

<section class="section" aria-labelledby="lead-title"><div class="wrap two">
  <div><span class="kicker" aria-hidden="true"></span><h2 id="lead-title">Course leader</h2></div>
  <div class="prose">
    <p>The course is led by Stephen Lewis, who founded Capital in 2013. He has more than 25 years' experience in offset, industrial participation and cross-border trade finance, on programmes in more than 40 countries across Europe, the Middle East, Asia, Africa, the Americas and Australia.</p>
    <p>The teaching draws on that front-line experience rather than academic theory. Every module includes examples from his own programmes, from technology transfer in Taiwan to steel exports credited under offset contracts in South Korea. <a href="about.html">About Capital</a></p>
  </div>
</div></section>

<section class="section stone" id="register" aria-labelledby="reg-title"><div class="wrap two">
  <div>
    <span class="kicker" aria-hidden="true"></span><h2 id="reg-title">Register your interest</h2>
    <div class="prose" style="margin-top:18px">
      <p>Email Capital with your name, job title and organisation, and say which format interests you: the online cohort, or an in-house course for your team.</p>
      <p>Dates and fees for the first online cohort will be sent to everyone who registers interest. For an in-house course, let us know your preferred dates and roughly how many people will take part.</p>
      <p>Your details are used only to respond to your enquiry.</p>
    </div>
  </div>
  <div class="panel">
    <h3>Email Capital</h3>
    <div class="big">{EMAIL_WBR}</div>
    <div class="copyrow"><button class="copybtn" type="button" data-copy="{EMAIL}">Copy email address</button></div>
    <p style="margin-top:20px"><strong>Subject line</strong>, so your enquiry is picked up straight away:</p>
    <div class="copyrow" style="margin-top:8px"><code>{COURSE_SUBJECT}</code><button class="copybtn" type="button" data-copy="{COURSE_SUBJECT}">Copy subject</button></div>
    <div class="actions"><a class="btn btn-brass" href="mailto:{EMAIL}?subject=Industrial%20participation%20course%3A%20register%20interest">Open in your email app</a></div>
    <p>Prefer to talk first? {PHONE}, UK office hours.</p>
  </div>
</div></section>
{band()}""")


# The UK National Offset Council moved to its own website on 24 Nov 2026 (https://nationaloffsetcouncil.uk).
ALERT_SUBJECT = "Defence sales alerts"
PAGES["offset-alerts.html"] = dict(title="Defence sales alerts", desc="A weekly round-up of new defence sales around the world above the thresholds at which countries require industrial participation.", body=pagehead(
    "Defence sales alerts",
    "A weekly round-up of new defence sales around the world above the thresholds at which countries require industrial participation, and changes to those rules. Each summary is written by Capital from public reports.",
    ["Defence sales alerts"]) + f"""
<section class="section" aria-labelledby="all-title"><div class="wrap">
  <div class="sechead">
    <div><span class="kicker" aria-hidden="true"></span><h2 class="h2" id="all-title">Recent alerts</h2>
      <p class="updated">Newest first. Checked weekly. Last updated {ALERTS_UPDATED}.</p></div>
  </div>
  {alert_weeks(ALERTS)}
  <p class="retain">Alerts stay on this page for three weeks. Earlier alerts are kept in Capital's records; please ask if you need one.</p>
</div></section>

<section class="section stone" aria-labelledby="sub-title"><div class="wrap two">
  <div>
    <span class="kicker" aria-hidden="true"></span><h2 id="sub-title">Receive the alerts by email</h2>
    <div class="prose" style="margin-top:18px">
      <p>A short weekly email of new alerts, free of charge.</p>
      <p>To join, send us an email with the subject line shown. You can leave at any time by replying "unsubscribe".</p>
      <p>We use your email address only to send the alerts.</p>
    </div>
  </div>
  <div class="panel">
    <h3>Join the weekly email</h3>
    <div class="big">{EMAIL_WBR}</div>
    <div class="copyrow"><button class="copybtn" type="button" data-copy="{EMAIL}">Copy email address</button></div>
    <p style="margin-top:20px"><strong>Subject line</strong></p>
    <div class="copyrow" style="margin-top:8px"><code>{ALERT_SUBJECT}</code><button class="copybtn" type="button" data-copy="{ALERT_SUBJECT}">Copy subject</button></div>
    <a class="btn btn-brass" href="mailto:{EMAIL}?subject={ALERT_SUBJECT.replace(' ', '%20')}">Open in your email app</a>
  </div>
</div></section>

<section class="section tight" aria-labelledby="about-alerts-title"><div class="wrap two">
  <div><span class="kicker" aria-hidden="true"></span><h2 id="about-alerts-title">About these alerts</h2></div>
  <div class="prose">
    <p>Alerts are drawn from public reports, including government announcements, official notices and the defence press. Programme details can change, so please check them before acting on an alert.</p>
    <p>Capital is independent of the governments and companies named. An alert does not mean that Capital is involved in the programme.</p>
  </div>
</div></section>
{band("Bidding into one of these programmes?", "Offset advisory work is delivered through Constructive Edge, in which Capital is an equal partner.", "About Constructive Edge", "advisory.html")}""")

# Countries worked in: Stephen's list of 8 Dec 2026 plus Belgium, the Netherlands and South Korea (42 in all)
COUNTRIES = ["Australia","Austria","Belgium","Brazil","Bulgaria","Canada","Chile","Colombia","Croatia","Czech Republic","Denmark","Egypt","Estonia","Finland","Greece","India","Indonesia","Italy","Kuwait","Latvia","Lithuania","Luxembourg","Malaysia","Netherlands","Norway","Oman","Philippines","Poland","Portugal","Romania","Saudi Arabia","Slovakia","Slovenia","South Africa","South Korea","Spain","Switzerland","Taiwan","Thailand","Turkey","United Arab Emirates","United Kingdom"]

PAGES["about.html"] = dict(title="About Capital", desc="Capital Services was founded in 2013 by Stephen Lewis. More than 25 years of offset and industrial participation experience across Europe, the Middle East, Asia, Africa, the Americas and Australia.", body=pagehead(
    "About Capital Services",
    "Capital Services was founded in 2013 by Stephen Lewis. It builds partnerships between overseas defence suppliers and UK companies, advises on Ministry of Defence procurement, bids, contracts and finance, and helps UK companies win places on new defence programmes.",
    ["About"]) + f"""
<section class="section" aria-labelledby="founder-title"><div class="wrap two">
  <div><span class="kicker" aria-hidden="true"></span><h2 id="founder-title">Founder</h2></div>
  <div class="prose">
    <p>Stephen Lewis has more than 25 years' experience in offset, industrial participation and cross-border trade finance, first with a leading international consulting and financing organisation and, since 2013, through Capital.</p>
    <p>His work has covered structured export finance, technology transfer and training programmes, and advising governments on their own industrial policies.</p>
    <div class="countries" aria-label="Countries worked in">{"".join(f"<span>{c}</span>" for c in COUNTRIES)}</div>
  </div>
</div></section>

<section class="section stone" aria-labelledby="exp-title"><div class="wrap">
  <span class="kicker" aria-hidden="true"></span><h2 class="h2" id="exp-title">Selected experience</h2>
  <p class="sub">Projects Stephen has led or contributed to.</p>
  <ul class="exp">
    <li><b>Taiwan</b><span>Linked a client with a UK aerospace company that was outsourcing component manufacture, leading to technology transfer, training, certification and about USD 100m of component exports to the UK over three years.</span></li>
    <li><b>South Korea</b><span>Helped three steel manufacturers export more than USD 200m of commercial steel to European and US defence clients under five offset contracts over six years.</span></li>
    <li><b>India</b><span>Set up technology cooperation with agencies of the Defence Research and Development Organisation, within international sanctions rules, and built partnerships with Indian aerospace and defence companies for a client's bid.</span></li>
    <li><b>Finland</b><span>Established a self-funding national R&amp;D technology centre within the main engineering university, for long-term defence product development with Finnish industry and SMEs.</span></li>
    <li><b>South Africa</b><span>Helped three local companies win new export sales over three years in ship and oil-platform repair, yellow goods and jewellery, worth about USD 80m in total.</span></li>
    <li><b>Romania</b><span>Secured around EUR 30m of technology products for Romanian universities and research centres, supported by an international defence company.</span></li>
    <li><b>Kuwait</b><span>Negotiated technological assistance for the aerospace engineering and quality control capability of the Gulf University of Science and Technology.</span></li>
    <li><b>Egypt</b><span>Structured a counter-purchase and escrow arrangement to fund stage payments for naval vessels.</span></li>
    <li><b>Brazil</b><span>Arranged aircraft finance linked to a US defence client's offset commitment to the Brazilian Air Force.</span></li>
    <li><b>Thailand</b><span>Took on a client's obligation, with a penalty for non-performance, to generate USD 20m of additional agricultural exports, and arranged the sales with an overseas buyer.</span></li>
    <li><b>United Arab Emirates</b><span>Negotiated a steel off-take agreement through an international trading network, improving the mill's financing.</span></li>
  </ul>
</div></section>

<section class="section" aria-labelledby="comp-title"><div class="wrap two">
  <div><span class="kicker" aria-hidden="true"></span><h2 id="comp-title">How Capital works</h2></div>
  <div class="prose">
    <p>Offset and industrial participation carry commercial and political risk. Capital works on an open, documented basis and complies with the anti-corruption and export-control laws that apply to its work.</p>
    <p><a href="compliance.html">Compliance and ethics</a></p>
    <div class="note" style="margin-top:28px;max-width:none"><b>Delivered through Constructive Edge.</b> Capital Offset Services Limited, which trades as Capital Services, is an equal partner in <a href="https://www.constructive-edge.com">Constructive Edge</a>, a global offset and industrial participation advisory group headquartered in Guelph, Ontario, near Toronto, Canada, with partners also based in the United States, Belgium, Australia and the UK. Constructive Edge supports industry programme and offset commitments worth billions of dollars for major aerospace and defence primes, and Capital's offset advisory work is delivered through it.</div>
  </div>
</div></section>
{band()}""")

PAGES["compliance.html"] = dict(title="Compliance and ethics", desc="Capital's anti-bribery policy and the anti-corruption and export-control laws it works to.", body=pagehead(
    "Compliance and ethics",
    "Offset and industrial participation carry commercial and political risk. Capital works on an open, documented basis.",
    [("about.html", "About"), "Compliance and ethics"]) + f"""
<section class="section" aria-labelledby="laws-title"><div class="wrap two">
  <div><span class="kicker" aria-hidden="true"></span><h2 id="laws-title">The laws we work to</h2></div>
  <div class="prose">
    <p>Capital complies with the anti-corruption and export-control laws that apply to its work, including:</p>
    <ul>
      <li>the UK Bribery Act 2010;</li>
      <li>the US Foreign Corrupt Practices Act (FCPA);</li>
      <li>UK export controls and the US International Traffic in Arms Regulations (ITAR), where relevant to a client's activity.</li>
    </ul>
  </div>
</div></section>

<section class="section stone" aria-labelledby="ab-title"><div class="wrap two">
  <div><span class="kicker" aria-hidden="true"></span><h2 id="ab-title">Anti-bribery policy</h2></div>
  <div class="prose">
    <ol>
      <li><strong>Zero tolerance.</strong> Capital does not offer, give, request or accept bribes in any form, anywhere in the world.</li>
      <li><strong>No facilitation payments.</strong> Small payments to speed up routine government actions are not made.</li>
      <li><strong>Gifts and hospitality.</strong> Only modest, occasional and transparent courtesies are given or accepted, and never to influence a decision. Nothing is given to a government official without prior written approval.</li>
      <li><strong>Accurate records.</strong> Every payment is properly documented and recorded.</li>
      <li><strong>Third parties.</strong> Agents, consultants and partners acting for Capital must follow the same standards and are checked before they are engaged.</li>
      <li><strong>Raising concerns.</strong> Concerns can be reported in confidence to <a href="mailto:{EMAIL}">{EMAIL}</a>.</li>
    </ol>
  </div>
</div></section>

{band()}""")

PAGES["contact.html"] = dict(title="Contact", desc="Contact Capital Services by email or telephone. Based in London, United Kingdom.", body=pagehead(
    "Contact",
    "Email or call about a UK partnership, a Ministry of Defence procurement, a bid or contract, a new programme you want to join, finance or the course.",
    ["Contact"]) + f"""
<section class="section" aria-labelledby="gt-title"><div class="wrap two">
  <div>
    <span class="kicker" aria-hidden="true"></span><h2 id="gt-title">Get in touch</h2>
    <div class="prose" style="margin-top:18px">
      <p>Based in London, United Kingdom. Meetings by appointment.</p>
      <p>Please do not send programme, technical or classified information by email.</p>
    </div>
  </div>
  <div class="panel">
    <h3>Capital Services</h3>
    <div class="big">{EMAIL_WBR}</div>
    <div class="copyrow"><button class="copybtn" type="button" data-copy="{EMAIL}">Copy email address</button></div>
    <p style="margin-top:18px"><strong>Telephone</strong><br>{PHONE}</p>
    <p style="margin-top:14px"><strong>LinkedIn</strong><br><a href="https://www.linkedin.com/in/stephen-lewis-b9716413" rel="noopener">Stephen Lewis</a></p>
    <p style="margin-top:14px"><strong>Company details</strong><br>Capital Services is a trading name of Capital Offset Services Limited.<br>Registered in England and Wales, company number 08803140.</p>
  </div>
</div></section>
{band()}""")

PAGES["404.html"] = dict(title="Page not found", desc="That page could not be found.", body=pagehead(
    "Page not found", "The page you asked for is not here. It may have moved when the site was rebuilt.", None) + """
<section class="section"><div class="wrap"><div class="actions" style="margin-top:0"><a class="btn btn-navy" href="index.html">Go to the home page</a><a class="btn btn-outline" href="uk-offset-policy.html">UK Offset Policy</a></div></div></section>""")

# ---------------------------------------------------------------- write out
os.makedirs(SITE, exist_ok=True); os.makedirs(ART, exist_ok=True)
with open(os.path.join(SITE, "styles.css"), "w") as f: f.write(CSS.strip() + "\n")
with open(os.path.join(SITE, "site.js"), "w") as f: f.write(JS.strip() + "\n")
for p, d in PAGES.items():
    doc = page(p, d["title"], d["desc"], d["body"], d.get("current"))
    with open(os.path.join(SITE, p), "w") as f: f.write(doc)

# The Council's old addresses on this site forward visitors to its own website
NOC_SITE = "https://nationaloffsetcouncil.uk/"
for old in ("uk-noc.html", "uk-icr.html", "roundtable.html"):
    with open(os.path.join(SITE, old), "w") as f:
        f.write(f"""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>UK National Offset Council</title>
<link rel="canonical" href="{NOC_SITE}">
<script>location.replace('{NOC_SITE}');</script>
<meta http-equiv="refresh" content="0; url={NOC_SITE}">
</head>
<body>
<p>The UK National Offset Council has its own website: <a href="{NOC_SITE}">nationaloffsetcouncil.uk</a>.</p>
</body>
</html>
""")

# Pages withdrawn on 6 Nov 2026 (the UK Defence Partner Database is not open yet) forward visitors
for old, target, label in (("platform.html", "index.html", "Capital Services home page"),
                           ("security.html", "index.html", "Capital Services home page"),
                           ("uk-companies.html", "services.html", "Capital Services: services"),
                           ("request-access.html", "contact.html", "Contact Capital Services")):
    canon = f"{DOMAIN}/" + ("" if target == "index.html" else target)
    with open(os.path.join(SITE, old), "w") as f:
        f.write(f"""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Capital Services</title>
<meta name="robots" content="noindex">
<link rel="canonical" href="{canon}">
<script>location.replace('{target}');</script>
<meta http-equiv="refresh" content="0; url={target}">
</head>
<body>
<p>This page is no longer available: <a href="{target}">{label}</a>.</p>
</body>
</html>
""")

# sitemap + robots
urls = [p for p in PAGES if p != "404.html"]
with open(os.path.join(SITE, "sitemap.xml"), "w") as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
    for u in urls:
        f.write(f"  <url><loc>{DOMAIN}/{'' if u=='index.html' else u}</loc></url>\n")
    f.write("</urlset>\n")
with open(os.path.join(SITE, "robots.txt"), "w") as f:
    f.write(f"User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n")

# artifact copy: same files, but index.html stripped of outer document tags (the viewer adds its own)
import shutil
for name in os.listdir(SITE):
    if os.path.isfile(os.path.join(SITE, name)) and (name.endswith(('.html','.css','.js','.xml','.txt'))):
        shutil.copy(os.path.join(SITE, name), os.path.join(ART, name))
idx = open(os.path.join(SITE, "index.html")).read()
m = re.search(r"<head>\n(.*?)</head>\s*<body>\n(.*)</body>", idx, re.S)
head_inner, body_inner = m.group(1), m.group(2)
# the viewer wants <title> and <style>/<link> first; drop charset/viewport (it adds its own)
head_inner = re.sub(r'<meta charset="utf-8">\n<meta name="viewport"[^>]*>\n', "", head_inner)
with open(os.path.join(ART, "index.html"), "w") as f: f.write(head_inner + "\n" + body_inner)
print("built", len(PAGES), "pages →", SITE, "and", ART)
