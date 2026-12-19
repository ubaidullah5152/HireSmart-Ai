"""HireSmart AI design system: theme CSS and small HTML components for Streamlit.

Every piece of user-supplied text is escaped before it enters HTML. Components return
compact single-block HTML (no blank lines or indentation) so Streamlit's Markdown
parser never turns it into a code block.
"""
import html
import re

import streamlit as st

STAGE_TONE = {"Received": "slate", "Under Review": "cyan", "Shortlisted": "violet", "Interview": "amber",
              "On Hold": "gray", "Not Selected": "rose", "Hired": "lime"}

CSS = r"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap');
@property --p{syntax:'<number>';inherits:true;initial-value:0}
@property --n{syntax:'<integer>';inherits:true;initial-value:0}

:root{
  --bg:#060912;--bg2:#0b1020;--card:rgba(255,255,255,.045);--card-hi:rgba(255,255,255,.075);
  --line:rgba(255,255,255,.09);--line-hi:rgba(255,255,255,.18);
  --text:#e9edf7;--muted:#98a2bb;--dim:#6b7590;
  --violet:#8b7cff;--cyan:#35d6f5;--lime:#b8f36b;--rose:#ff7090;--amber:#ffb84d;--slate:#8fa0c8;--gray:#8d93a5;
  --grad:linear-gradient(120deg,#8b7cff 0%,#35d6f5 100%);
  --radius:18px;--ease:cubic-bezier(.22,1,.36,1);
  --font:'Inter',system-ui,-apple-system,'Segoe UI',Roboto,sans-serif;
  --display:'Bricolage Grotesque','Inter',system-ui,sans-serif;
  --mono:'JetBrains Mono',ui-monospace,SFMono-Regular,Menlo,monospace;
}

/* ---------- base ---------- */
html{scroll-behavior:smooth}
.stApp{background:var(--bg);color:var(--text);font-family:var(--font)}
.stApp :is(p,span,div,label,button,input,textarea,li,a,td,th,summary,small):not([data-testid="stIconMaterial"]){font-family:var(--font)}
[data-testid="stIconMaterial"]{font-family:'Material Symbols Rounded'!important}
.stApp :is(h1,h2,h3,h4){font-family:var(--display);letter-spacing:-.02em;color:var(--text)}
.stApp::before{content:"";position:fixed;inset:-20% -10% auto -10%;height:90vh;z-index:0;pointer-events:none;
  background:radial-gradient(40% 50% at 18% 30%,rgba(139,124,255,.30),transparent 70%),
             radial-gradient(35% 45% at 80% 20%,rgba(53,214,245,.20),transparent 70%),
             radial-gradient(30% 40% at 55% 80%,rgba(184,243,107,.08),transparent 70%);
  filter:blur(30px);animation:aurora 22s ease-in-out infinite alternate}
.stApp::after{content:"";position:fixed;inset:0;z-index:0;pointer-events:none;opacity:.5;
  background-image:linear-gradient(var(--line) 1px,transparent 1px),linear-gradient(90deg,var(--line) 1px,transparent 1px);
  background-size:56px 56px;-webkit-mask-image:radial-gradient(70% 60% at 50% 0%,#000,transparent 75%);mask-image:radial-gradient(70% 60% at 50% 0%,#000,transparent 75%)}
[data-testid="stAppViewContainer"],[data-testid="stMain"]{background:transparent;position:relative;z-index:1}
[data-testid="stHeader"]{background:transparent}
[data-testid="stToolbar"],[data-testid="stDecoration"],#MainMenu,footer,[data-testid="stStatusWidget"]{display:none!important}
[data-testid="stMainBlockContainer"]{max-width:1200px;padding:2.4rem 2rem 6rem}
::selection{background:rgba(139,124,255,.45)}
:focus-visible{outline:2px solid var(--cyan)!important;outline-offset:2px;border-radius:8px}
::-webkit-scrollbar{width:10px;height:10px}::-webkit-scrollbar-thumb{background:rgba(255,255,255,.14);border-radius:10px}
hr{border-color:var(--line)!important}

/* loading bar while Streamlit is rerunning */
.stApp[data-test-script-state="running"] [data-testid="stAppViewContainer"]::before{content:"";position:fixed;top:0;left:0;right:0;height:3px;z-index:99999;
  background:linear-gradient(90deg,transparent,var(--violet),var(--cyan),transparent);background-size:50% 100%;background-repeat:no-repeat;animation:bar 1.1s linear infinite}

/* ---------- sidebar ---------- */
[data-testid="stSidebar"]{background:linear-gradient(180deg,rgba(13,18,34,.92),rgba(8,11,22,.96));border-right:1px solid var(--line);backdrop-filter:blur(18px)}
[data-testid="stSidebar"] [data-testid="stSidebarContent"]{padding-top:.4rem}
[data-testid="stSidebar"] [data-testid="stRadio"]>label{display:none}
[data-testid="stSidebar"] [role="radiogroup"]{gap:.25rem}
[data-testid="stSidebar"] label[data-baseweb="radio"]{width:100%;padding:.62rem .85rem;border-radius:12px;border:1px solid transparent;cursor:pointer;
  transition:background .25s var(--ease),border-color .25s var(--ease),transform .25s var(--ease)}
[data-testid="stSidebar"] label[data-baseweb="radio"]>div:first-child{display:none}
[data-testid="stSidebar"] label[data-baseweb="radio"]:hover{background:var(--card-hi);transform:translateX(3px)}
[data-testid="stSidebar"] label[data-baseweb="radio"]:has(input:checked){background:linear-gradient(120deg,rgba(139,124,255,.22),rgba(53,214,245,.10));border-color:rgba(139,124,255,.45);
  box-shadow:0 8px 30px -12px rgba(139,124,255,.6)}
[data-testid="stSidebar"] label[data-baseweb="radio"] p{font-weight:500;color:var(--muted)}
[data-testid="stSidebar"] label[data-baseweb="radio"]:has(input:checked) p{color:#fff}

/* ---------- inputs ---------- */
[data-baseweb="input"],[data-baseweb="base-input"],[data-baseweb="textarea"],[data-baseweb="select"]>div{background:rgba(255,255,255,.04)!important;border-radius:12px!important}
[data-baseweb="input"],[data-baseweb="textarea"],[data-baseweb="select"]>div{border:1px solid var(--line)!important;transition:border-color .2s,box-shadow .2s,background .2s}
[data-baseweb="input"]:hover,[data-baseweb="textarea"]:hover,[data-baseweb="select"]>div:hover{border-color:var(--line-hi)!important}
[data-baseweb="input"]:focus-within,[data-baseweb="textarea"]:focus-within,[data-baseweb="select"]>div:focus-within{border-color:var(--violet)!important;box-shadow:0 0 0 4px rgba(139,124,255,.18);background:rgba(255,255,255,.065)!important}
[data-testid="stWidgetLabel"] p{font-size:.82rem;font-weight:500;color:var(--muted);letter-spacing:.01em}
textarea{font-size:.92rem!important;line-height:1.55!important}
[data-baseweb="popover"] [role="listbox"]{background:#121832!important;border:1px solid var(--line-hi);border-radius:12px}

/* ---------- buttons ---------- */
button[data-testid^="stBaseButton-"]{border-radius:12px;font-weight:600;letter-spacing:.01em;min-height:2.7rem;transition:transform .25s var(--ease),box-shadow .25s var(--ease),border-color .25s,background .25s}
button[data-testid^="stBaseButton-secondary"]{background:var(--card);border:1px solid var(--line-hi);color:var(--text)}
button[data-testid^="stBaseButton-secondary"]:hover{background:var(--card-hi);border-color:rgba(139,124,255,.6);transform:translateY(-2px)}
button[data-testid^="stBaseButton-primary"]{background:var(--grad);border:0;color:#07101c;box-shadow:0 10px 30px -10px rgba(139,124,255,.8),inset 0 1px 0 rgba(255,255,255,.35)}
button[data-testid^="stBaseButton-primary"]:hover{transform:translateY(-2px);box-shadow:0 16px 40px -10px rgba(53,214,245,.7),inset 0 1px 0 rgba(255,255,255,.4);filter:saturate(1.15)}
button[data-testid^="stBaseButton-primary"]:active,button[data-testid^="stBaseButton-secondary"]:active{transform:translateY(0) scale(.98)}
button[data-testid^="stBaseButton-"]:disabled{opacity:.45;transform:none;box-shadow:none}
button[data-testid^="stBaseButton-primary"] p{color:#07101c!important;font-weight:700}

/* ---------- tabs ---------- */
[data-baseweb="tab-list"]{gap:.3rem;background:rgba(255,255,255,.04);padding:.3rem;border-radius:14px;border:1px solid var(--line)}
button[role="tab"]{border-radius:10px;padding:.5rem 1.1rem;color:var(--muted);transition:color .2s,background .2s}
button[role="tab"][aria-selected="true"]{color:#fff;background:linear-gradient(120deg,rgba(139,124,255,.35),rgba(53,214,245,.18))}
[data-baseweb="tab-highlight"],[data-baseweb="tab-border"]{display:none}

/* ---------- containers, forms, expanders ---------- */
[data-testid="stForm"]{background:var(--card);border:1px solid var(--line);border-radius:var(--radius);padding:1.4rem;backdrop-filter:blur(16px);box-shadow:0 24px 60px -30px rgba(0,0,0,.8)}
[data-testid="stExpander"]{background:var(--card);border:1px solid var(--line)!important;border-radius:14px;overflow:hidden;transition:border-color .25s}
[data-testid="stExpander"]:hover{border-color:var(--line-hi)!important}
[data-testid="stExpander"] summary{font-weight:500}
[data-testid="stAlert"]{background:var(--card)!important;border:1px solid var(--line);border-radius:14px;backdrop-filter:blur(10px)}
[data-testid="stFileUploaderDropzone"]{background:rgba(139,124,255,.06);border:1.5px dashed rgba(139,124,255,.5);border-radius:var(--radius);padding:1.6rem;transition:background .25s,border-color .25s,transform .25s var(--ease)}
[data-testid="stFileUploaderDropzone"]:hover{background:rgba(139,124,255,.12);border-color:var(--cyan);transform:translateY(-2px)}
[data-testid="stSpinner"]{color:var(--muted)}
[data-testid="stToast"]{background:#121832;border:1px solid var(--line-hi);border-radius:14px}
.st-key-authcard{background:var(--card);border:1px solid var(--line);border-radius:24px;padding:1.6rem;backdrop-filter:blur(22px);box-shadow:0 40px 90px -40px rgba(0,0,0,.9),0 0 0 1px rgba(139,124,255,.08)}
.st-key-authcard [data-testid="stForm"]{border:0;background:transparent;padding:.6rem 0 0;box-shadow:none}

/* ---------- page entrance + page transition (keyed containers remount per page) ---------- */
[class*="st-key-page-"]>div>[data-testid="stElementContainer"],[class*="st-key-page-"]>div>[data-testid="stLayoutWrapper"]{animation:rise .7s var(--ease) both}
[class*="st-key-page-"]>div>*:nth-child(2){animation-delay:.06s!important}
[class*="st-key-page-"]>div>*:nth-child(3){animation-delay:.12s!important}
[class*="st-key-page-"]>div>*:nth-child(4){animation-delay:.18s!important}
[class*="st-key-page-"]>div>*:nth-child(5){animation-delay:.24s!important}
[class*="st-key-page-"]>div>*:nth-child(n+6){animation-delay:.3s!important}

/* ---------- components ---------- */
.hs-brand{display:flex;align-items:center;gap:.7rem;padding:.9rem .4rem 1rem}
.hs-mark{width:38px;height:38px;border-radius:12px;position:relative;flex:none;background:conic-gradient(from 200deg,#8b7cff,#35d6f5,#b8f36b,#8b7cff);
  box-shadow:0 8px 30px -6px rgba(139,124,255,.8);animation:glow 4s ease-in-out infinite}
.hs-mark::before{content:"";position:absolute;inset:2px;border-radius:10px;background:#0a0f1e}
.hs-mark::after{content:"";position:absolute;left:50%;top:50%;width:14px;height:14px;margin:-7px 0 0 -7px;background:var(--grad);transform:rotate(45deg);border-radius:3px}
.hs-word{font-family:var(--display);font-weight:800;font-size:1.3rem;letter-spacing:-.03em;color:#fff;line-height:1}
.hs-word i{font-style:normal;margin-left:.3rem;font-size:.62rem;font-weight:700;letter-spacing:.08em;padding:.18rem .4rem;border-radius:6px;background:var(--grad);color:#07101c;vertical-align:middle}
.hs-tag{font-size:.62rem;color:var(--dim);letter-spacing:.08em;text-transform:uppercase;margin-top:.25rem;line-height:1.35}

.hs-user{display:flex;align-items:center;gap:.7rem;padding:.7rem;border:1px solid var(--line);border-radius:14px;background:var(--card);margin:.5rem 0}
.hs-avatar{width:36px;height:36px;border-radius:50%;flex:none;display:grid;place-items:center;font-weight:700;font-size:.8rem;color:#07101c;background:var(--grad)}
.hs-user b{display:block;font-size:.88rem;color:var(--text);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.hs-user small{color:var(--dim);display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.hs-note{font-size:.76rem;line-height:1.55;color:var(--muted);border:1px solid rgba(53,214,245,.25);background:rgba(53,214,245,.06);padding:.8rem .9rem;border-radius:14px;margin-top:.8rem}
.hs-note b{color:var(--cyan)}

.hs-head{margin:0 0 1.6rem}
.hs-eyebrow{display:inline-flex;align-items:center;gap:.5rem;font-size:.72rem;font-weight:600;letter-spacing:.14em;text-transform:uppercase;color:var(--cyan)}
.hs-eyebrow::before{content:"";width:22px;height:2px;border-radius:2px;background:var(--grad)}
.hs-head h1{font-size:clamp(1.9rem,4.5vw,2.9rem);line-height:1.05;margin:.5rem 0 .4rem;font-weight:800;padding:0}
.hs-head p{color:var(--muted);max-width:62ch;margin:0;font-size:1rem;line-height:1.6}
.grad{background:var(--grad);-webkit-background-clip:text;background-clip:text;color:transparent}

.hs-hero{position:relative;overflow:hidden;border:1px solid var(--line-hi);border-radius:26px;padding:clamp(1.4rem,4vw,2.6rem);
  background:radial-gradient(60% 120% at 100% 0%,rgba(139,124,255,.28),transparent 60%),radial-gradient(50% 100% at 0% 100%,rgba(53,214,245,.16),transparent 60%),var(--card);margin-bottom:1.2rem}
.hs-hero h1{font-size:clamp(2rem,5vw,3.4rem);font-weight:800;line-height:1.02;margin:.5rem 0 .7rem;padding:0}
.hs-hero p{color:var(--muted);max-width:56ch;margin:0;line-height:1.65}
.hs-orb{position:absolute;right:-40px;top:-40px;width:240px;height:240px;border-radius:50%;background:conic-gradient(from 0deg,#8b7cff,#35d6f5,#b8f36b,#8b7cff);opacity:.18;filter:blur(24px);animation:spin 18s linear infinite}

.hs-grid{display:grid;gap:1rem;grid-template-columns:repeat(4,minmax(0,1fr));margin:1.1rem 0}
.hs-kpi{position:relative;overflow:hidden;border:1px solid var(--line);border-radius:var(--radius);padding:1.15rem 1.2rem;background:var(--card);backdrop-filter:blur(14px);
  transition:transform .35s var(--ease),border-color .35s,box-shadow .35s}
.hs-kpi::before{content:"";position:absolute;inset:0;background:radial-gradient(120% 80% at 100% 0%,var(--tone-a,rgba(139,124,255,.18)),transparent 60%);opacity:.9;pointer-events:none}
.hs-kpi:hover{transform:translateY(-5px);border-color:var(--line-hi);box-shadow:0 24px 50px -24px var(--tone,#8b7cff)}
.hs-kpi small{position:relative;display:block;color:var(--muted);font-size:.78rem;font-weight:500;letter-spacing:.04em}
.hs-kpi .num{position:relative;display:block;font-family:var(--display);font-weight:800;font-size:2.6rem;line-height:1.1;margin:.35rem 0 .15rem;letter-spacing:-.03em;
  animation:count 1.3s var(--ease) .15s both;counter-reset:n var(--n)}
.hs-kpi .num::after{content:counter(n)}
.hs-kpi em{position:relative;font-style:normal;font-size:.76rem;color:var(--dim)}
.hs-kpi.violet{--tone:#8b7cff;--tone-a:rgba(139,124,255,.22)}.hs-kpi.cyan{--tone:#35d6f5;--tone-a:rgba(53,214,245,.2)}
.hs-kpi.lime{--tone:#b8f36b;--tone-a:rgba(184,243,107,.16)}.hs-kpi.amber{--tone:#ffb84d;--tone-a:rgba(255,184,77,.18)}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}

.hs-card{border:1px solid var(--line);border-radius:var(--radius);padding:1.3rem;background:var(--card);backdrop-filter:blur(14px);margin-bottom:1rem;transition:border-color .3s,transform .35s var(--ease)}
.hs-card:hover{border-color:var(--line-hi)}
.hs-card h3{font-size:1.05rem;margin:0 0 1rem;padding:0;font-weight:700}
.hs-sub{display:flex;align-items:center;justify-content:space-between;gap:1rem;margin:1.6rem 0 .8rem}
.hs-sub h2{font-size:1.25rem;margin:0;padding:0;font-weight:700}
.hs-sub span{color:var(--dim);font-size:.8rem}

.hs-pipe{display:grid;gap:.65rem}
.hs-pipe-row{display:grid;grid-template-columns:116px minmax(0,1fr) 34px;align-items:center;gap:.8rem;font-size:.86rem;color:var(--muted)}
.hs-track{height:10px;border-radius:99px;background:rgba(255,255,255,.06);overflow:hidden}
.hs-fill{height:100%;border-radius:99px;transform-origin:left;animation:grow 1.1s var(--ease) .2s both;background:var(--c)}
.hs-pipe-row b{text-align:right;color:var(--text);font-variant-numeric:tabular-nums}

.hs-badge{display:inline-flex;align-items:center;gap:.4rem;font-size:.72rem;font-weight:600;padding:.25rem .6rem;border-radius:99px;white-space:nowrap;
  color:var(--c);background:color-mix(in srgb,var(--c) 14%,transparent);border:1px solid color-mix(in srgb,var(--c) 38%,transparent)}
.hs-badge::before{content:"";width:6px;height:6px;border-radius:50%;background:var(--c);box-shadow:0 0 10px var(--c)}
.t-slate{--c:var(--slate)}.t-cyan{--c:var(--cyan)}.t-violet{--c:var(--violet)}.t-amber{--c:var(--amber)}.t-gray{--c:var(--gray)}.t-rose{--c:var(--rose)}.t-lime{--c:var(--lime)}

.hs-list{display:grid;gap:.6rem}
.hs-row{display:grid;grid-template-columns:44px minmax(0,2fr) auto minmax(110px,1fr) auto;align-items:center;gap:1rem;padding:.8rem 1rem;border:1px solid var(--line);border-radius:14px;background:var(--card);
  transition:transform .3s var(--ease),border-color .3s,background .3s}
.hs-row:hover{transform:translateX(4px);border-color:rgba(139,124,255,.5);background:var(--card-hi)}
.hs-row .nm{min-width:0}.hs-row .nm b{display:block;color:var(--text);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.hs-row .nm small{color:var(--dim)}
.hs-row .mini{display:flex;align-items:center;gap:.5rem;font-size:.78rem;color:var(--muted)}
.hs-row .mini .hs-track{flex:1;height:6px}.hs-row .mini .hs-fill{background:var(--grad)}
.hs-row .cov{font-family:var(--mono);font-size:.78rem;color:var(--muted);white-space:nowrap}
.hs-job-row{grid-template-columns:minmax(0,2fr) auto minmax(80px,1fr) auto}

.hs-ring{--p:0;width:148px;height:148px;border-radius:50%;position:relative;flex:none;display:grid;place-items:center;
  background:conic-gradient(from -90deg,#8b7cff 0,#35d6f5 calc(var(--p)*1%),rgba(255,255,255,.07) calc(var(--p)*1%));animation:sweep 1.6s var(--ease) .2s both;
  box-shadow:0 0 60px -14px rgba(139,124,255,.7)}
.hs-ring::before{content:"";position:absolute;inset:11px;border-radius:50%;background:#0a0f1e}
.hs-ring span{position:relative;text-align:center;font-family:var(--display);font-weight:800;font-size:2.1rem;letter-spacing:-.03em;line-height:1}
.hs-ring span small{display:block;font-family:var(--font);font-size:.62rem;font-weight:500;color:var(--dim);letter-spacing:.1em;text-transform:uppercase;margin-top:.35rem}
.hs-cand{display:flex;align-items:center;gap:1.4rem;flex-wrap:wrap}
.hs-cand h2{margin:0 0 .3rem;padding:0;font-size:1.7rem;font-weight:800}
.hs-cand .meta{color:var(--muted);font-size:.9rem;display:flex;gap:.6rem;align-items:center;flex-wrap:wrap}

.hs-callout{display:flex;gap:.8rem;padding:.9rem 1rem;border-radius:14px;font-size:.84rem;line-height:1.55;color:var(--muted);border:1px solid color-mix(in srgb,var(--c) 35%,transparent);background:color-mix(in srgb,var(--c) 8%,transparent);margin:.8rem 0}
.hs-callout::before{content:"i";flex:none;width:22px;height:22px;border-radius:50%;display:grid;place-items:center;font-weight:700;font-size:.75rem;color:#07101c;background:var(--c)}
.hs-callout b{color:var(--text)}

.hs-crit{display:grid;gap:.55rem}
.hs-ev{display:grid;grid-template-columns:28px minmax(0,1fr);gap:.8rem;padding:.8rem .9rem;border:1px solid var(--line);border-radius:12px;background:rgba(255,255,255,.025);animation:rise .6s var(--ease) both}
.hs-ev .ic{width:24px;height:24px;border-radius:50%;display:grid;place-items:center;font-size:.8rem;font-weight:700;color:#07101c;background:var(--c)}
.hs-ev b{color:var(--text);font-size:.92rem}.hs-ev .st{margin-left:.5rem;font-size:.72rem;color:var(--c);font-weight:600}
.hs-ev q{display:block;margin-top:.35rem;font-family:var(--mono);font-size:.76rem;line-height:1.55;color:var(--muted);quotes:none;overflow-wrap:anywhere}
.hs-ev mark{background:rgba(139,124,255,.35);color:#fff;border-radius:4px;padding:0 .2rem}
.hs-ev.ok{--c:var(--lime)}.hs-ev.no{--c:var(--amber)}
.hs-chips{display:flex;flex-wrap:wrap;gap:.4rem}
.hs-chip{font-size:.76rem;padding:.28rem .65rem;border-radius:99px;border:1px solid var(--line-hi);color:var(--text);background:var(--card)}

.hs-steps{display:flex;flex-wrap:wrap;gap:.4rem;margin:.4rem 0 1rem}
.hs-step{display:flex;align-items:center;gap:.5rem;font-size:.76rem;padding:.35rem .75rem;border-radius:99px;border:1px solid var(--line);color:var(--dim)}
.hs-step i{font-style:normal;width:18px;height:18px;border-radius:50%;display:grid;place-items:center;font-size:.66rem;font-weight:700;background:rgba(255,255,255,.08)}
.hs-step.on{color:#fff;border-color:rgba(139,124,255,.6);background:rgba(139,124,255,.14)}
.hs-step.on i,.hs-step.done i{background:var(--grad);color:#07101c}.hs-step.done{color:var(--muted)}

.hs-empty{text-align:center;padding:3rem 1.4rem;border:1px dashed var(--line-hi);border-radius:22px;background:var(--card)}
.hs-empty .big{width:64px;height:64px;margin:0 auto 1rem;border-radius:20px;display:grid;place-items:center;font-size:1.7rem;background:var(--grad);color:#07101c;animation:float 5s ease-in-out infinite}
.hs-empty h3{margin:0 0 .4rem;padding:0;font-size:1.2rem}.hs-empty p{color:var(--muted);margin:0 auto;max-width:44ch;line-height:1.6}

/* auth landing */
.hs-landing h1{font-size:clamp(2.2rem,5.4vw,4rem);line-height:1;font-weight:800;margin:1.2rem 0 1rem;padding:0}
.hs-landing>p{color:var(--muted);font-size:1.05rem;line-height:1.7;max-width:48ch}
.hs-feats{display:grid;gap:.7rem;margin:1.6rem 0;max-width:460px}
.hs-feat{display:flex;gap:.8rem;align-items:flex-start;padding:.8rem .95rem;border:1px solid var(--line);border-radius:14px;background:var(--card);transition:transform .35s var(--ease),border-color .3s}
.hs-feat:hover{transform:translateX(6px);border-color:rgba(53,214,245,.5)}
.hs-feat i{font-style:normal;flex:none;width:30px;height:30px;border-radius:9px;display:grid;place-items:center;font-size:.9rem;background:rgba(139,124,255,.18);color:var(--violet)}
.hs-feat b{display:block;font-size:.9rem}.hs-feat span{font-size:.8rem;color:var(--muted)}
.hs-float{display:flex;align-items:center;gap:1rem;margin-top:1.2rem;padding:1rem 1.2rem;border:1px solid var(--line-hi);border-radius:20px;background:var(--card-hi);backdrop-filter:blur(18px);max-width:420px;animation:float 6s ease-in-out infinite}
.hs-float .hs-ring{width:78px;height:78px}.hs-float .hs-ring::before{inset:7px}.hs-float .hs-ring span{font-size:1.1rem}
.hs-float b{display:block}.hs-float small{color:var(--muted)}

/* ---------- motion ---------- */
@keyframes rise{from{opacity:0;transform:translateY(22px);filter:blur(6px)}to{opacity:1;transform:none;filter:none}}
@keyframes aurora{to{transform:translate3d(4%,6%,0) scale(1.1)}}
@keyframes bar{from{background-position:-60% 0}to{background-position:160% 0}}
@keyframes glow{50%{box-shadow:0 8px 40px -2px rgba(53,214,245,.85)}}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}
@keyframes sweep{from{--p:0}to{--p:var(--to)}}
@keyframes count{from{--n:0}to{--n:var(--to)}}
@keyframes float{50%{transform:translateY(-10px)}}
@supports (animation-timeline:view()){
  .hs-row,.hs-card{animation:rise backwards linear;animation-timeline:view();animation-range:entry 0% entry 35%}
}

/* ---------- responsive ---------- */
@media (max-width:1000px){.hs-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:700px){
  [data-testid="stMainBlockContainer"]{padding:1.2rem 1rem 5rem}
  .hs-grid{gap:.7rem}.hs-kpi{padding:.9rem}.hs-kpi .num{font-size:2rem}
  .hs-row{grid-template-columns:40px minmax(0,1fr) auto;gap:.6rem .8rem}
  .hs-row .mini{grid-column:1/3}.hs-row .cov{grid-column:3;justify-self:end}
  .hs-job-row{grid-template-columns:minmax(0,1fr) auto}.hs-job-row .mini{grid-column:1/3}
  .hs-pipe-row{grid-template-columns:96px minmax(0,1fr) 28px;gap:.5rem}
  .hs-ring{width:120px;height:120px}.hs-ring span{font-size:1.7rem}
  .hs-hero{border-radius:20px}.hs-orb{width:150px;height:150px}
  [data-testid="stForm"]{padding:1rem}.st-key-authcard{padding:1rem;border-radius:20px}
  button[role="tab"]{padding:.45rem .8rem}
}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation-duration:.01ms!important;animation-iteration-count:1!important;transition-duration:.01ms!important;scroll-behavior:auto!important}}
</style>
"""


def _h(s):
    """Collapse whitespace between tags so Markdown treats the string as one HTML block."""
    return re.sub(r">\s+<", "><", re.sub(r"\n\s*", "", s.strip()))


def esc(x):
    return html.escape(str(x if x is not None else ""), quote=True)


def md(s):
    st.markdown(_h(s), unsafe_allow_html=True)


def inject():
    st.markdown(CSS, unsafe_allow_html=True)


def initials(name):
    parts = [p for p in re.split(r"\s+", (name or "").strip()) if p]
    return esc("".join(p[0] for p in parts[:2]).upper() or "?")


def tone(stage):
    return STAGE_TONE.get(stage, "slate")


# ---------- building blocks ----------
def brand():
   return _h('<div class="hs-brand"><div class="hs-mark" aria-hidden="true"></div><div><div class="hs-word">HiringSmart<i>AI</i></div>'
              '<div class="hs-tag">AI Hiring Process Management System</div></div></div>')


def user_card(name, email):
    return _h(f'<div class="hs-user"><div class="hs-avatar" aria-hidden="true">{initials(name)}</div><div style="min-width:0"><b>{esc(name)}</b><small>{esc(email)}</small></div></div>')


def sidebar_note():
    return _h('<div class="hs-note"><b>Human review required.</b> HireSmart AI never rejects or selects candidates automatically. '
              'Use synthetic or consented resumes only.</div>')


def page_header(eyebrow, title, sub=""):
    return _h(f'<header class="hs-head"><span class="hs-eyebrow">{esc(eyebrow)}</span><h1>{title}</h1>{f"<p>{esc(sub)}</p>" if sub else ""}</header>')


def subhead(title, side=""):
    return _h(f'<div class="hs-sub"><h2>{esc(title)}</h2><span>{esc(side)}</span></div>')


def hero(first_name, jobs_open, awaiting):
    if awaiting:
        line = f"{awaiting} application{'s' if awaiting != 1 else ''} waiting for a first human review."
    elif jobs_open:
        line = "Everything received has been looked at. Nice and tidy."
    else:
        line = "Create your first job to start receiving and reviewing resumes."
    return _h(f'<section class="hs-hero"><div class="hs-orb" aria-hidden="true"></div><span class="hs-eyebrow">Recruiter workspace</span>'
              f'<h1>Welcome back, <span class="grad">{esc(first_name)}</span>.</h1><p>{esc(line)} You stay in control of every decision.</p></section>')


def kpi(label, value, hint, color):
    v = int(value)
    return (f'<div class="hs-kpi {color}"><small>{esc(label)}</small><span class="num" style="--to:{v}" aria-hidden="true"></span>'
            f'<span class="sr">{v}</span><em>{esc(hint)}</em></div>')


def kpi_row(items):
    return _h('<div class="hs-grid" role="list">' + "".join(kpi(*i) for i in items) + "</div>")


JOB_TONE = {"Open": "lime", "Draft": "slate", "On Hold": "amber", "Closed": "gray"}


def stage_badge(stage):
    return f'<span class="hs-badge t-{tone(stage)}">{esc(stage)}</span>'


def job_badge(status):
    return f'<span class="hs-badge t-{JOB_TONE.get(status, "slate")}">{esc(status)}</span>'


def pipeline(by_stage):
    top = max(by_stage.values()) or 1
    rows = "".join(f'<div class="hs-pipe-row t-{tone(s)}"><span>{esc(s)}</span><div class="hs-track"><div class="hs-fill" style="width:{max(n / top * 100, 2 if n else 0):.0f}%"></div></div><b>{n}</b></div>'
                   for s, n in by_stage.items())
    return _h(f'<div class="hs-card"><h3>Applications by stage</h3><div class="hs-pipe">{rows}</div></div>')


def job_rows(per_job):
    if not per_job:
        return empty("+", "No jobs yet", "Create a job to start collecting resumes.")
    top = max(r["applications"] for r in per_job) or 1
    rows = "".join(
        f'<div class="hs-row hs-job-row"><div class="nm"><b>{esc(r["title"])}</b></div>'
        f'{job_badge(r["status"])}'
        f'<div class="mini"><div class="hs-track"><div class="hs-fill" style="width:{r["applications"] / top * 100:.0f}%"></div></div></div>'
        f'<span class="cov">{r["applications"]} applications</span></div>' for r in per_job)
    return _h(f'<div class="hs-list">{rows}</div>')


def empty(icon, title, text):
    return _h(f'<div class="hs-empty"><div class="big" aria-hidden="true">{esc(icon)}</div><h3>{esc(title)}</h3><p>{esc(text)}</p></div>')


def callout(text, color="amber", title=""):
    return _h(f'<div class="hs-callout" role="note" style="--c:var(--{color})"><div>{f"<b>{esc(title)}</b> " if title else ""}{esc(text)}</div></div>')


def steps(labels, current):
    out = "".join(f'<span class="hs-step {"on" if i == current else "done" if i < current else ""}"><i>{i + 1}</i>{esc(l)}</span>' for i, l in enumerate(labels))
    return _h(f'<div class="hs-steps" role="list">{out}</div>')


def chips(terms):
    if not terms:
        return '<span style="color:var(--dim);font-size:.85rem">None listed.</span>'
    return _h('<div class="hs-chips">' + "".join(f'<span class="hs-chip">{esc(t)}</span>' for t in terms) + "</div>")


def candidate_rows(rows):
    """rows: dicts with name, stage, similarity, found, total."""
    out = "".join(
        f'<div class="hs-row"><div class="hs-avatar" aria-hidden="true">{initials(r["name"])}</div><div class="nm"><b>{esc(r["name"])}</b><small>{esc(r.get("email") or "No email")}</small></div>'
        f'{stage_badge(r["stage"])}<div class="mini" title="Text similarity indicator"><div class="hs-track"><div class="hs-fill" style="width:{min(r["similarity"], 100)}%"></div></div>{r["similarity"]}%</div>'
        f'<span class="cov" title="Required terms found">{r["found"]}/{r["total"]} required</span></div>' for r in rows)
    return _h(f'<div class="hs-list">{out}</div>')


def ring(pct, label="similarity"):
    p = max(0, min(100, float(pct)))
    return _h(f'<div class="hs-ring" style="--to:{p}" role="img" aria-label="{p}% {esc(label)}"><span>{p:g}%<small>{esc(label)}</small></span></div>')


def candidate_header(a, similarity):
    return _h(f'<div class="hs-card"><div class="hs-cand">{ring(similarity)}<div><h2>{esc(a["name"])}</h2>'
              f'<div class="meta">{stage_badge(a["stage"])}<span>{esc(a.get("email") or "No email on file")}</span><span>{esc(a.get("filename") or "")}</span></div></div></div></div>')


def highlight(text, term):
    parts = re.split("(" + re.escape(term) + ")", text, flags=re.I) if term else [text]
    return "".join(f"<mark>{esc(p)}</mark>" if i % 2 else esc(p) for i, p in enumerate(parts))


def _ev_row(i, r):
    ok = r["found"]
    quote = f"<q>{highlight(r['evidence'], r['term'])}</q>" if r["evidence"] else ""
    status = "Evidence found" if ok else "Not found: verify manually"
    return (f'<div class="hs-ev {"ok" if ok else "no"}" style="animation-delay:{i * 50}ms"><div class="ic" aria-hidden="true">{"✓" if ok else "?"}</div>'
            f'<div><b>{esc(r["term"])}</b><span class="st">{status}</span>{quote}</div></div>')


def criteria(results):
    if not results:
        return '<span style="color:var(--dim);font-size:.85rem">None listed.</span>'
    return _h('<div class="hs-crit">' + "".join(_ev_row(i, r) for i, r in enumerate(results)) + "</div>")


def stage_track(stages, current):
    out = "".join(f'<span class="hs-badge t-{tone(s)}" style="{"" if s == current else "opacity:.35;filter:grayscale(.6)"}">{esc(s)}</span>' for s in stages)
    return _h(f'<div class="hs-chips" aria-label="Pipeline stages. Current stage: {esc(current)}">{out}</div>')


def auth_landing():
    feats = [("◎", "Evidence, not verdicts", "Every match shows the exact resume lines behind it."),
             ("⇄", "One pipeline", "Seven stages from Received to Hired, with notes."),
             ("✓", "Humans decide", "Hire and reject need your explicit confirmation.")]
    f = "".join(f'<div class="hs-feat"><i aria-hidden="true">{i}</i><div><b>{esc(t)}</b><span>{esc(d)}</span></div></div>' for i, t, d in feats)
    return _h(f'<div class="hs-landing">{brand()}<h1>Hiring, <span class="grad">human-led</span>, AI-assisted.</h1>'
              f'<p>Create jobs, parse resumes, inspect transparent match evidence and track every application. The software shows its work. You make the call.</p>'
              f'<div class="hs-feats">{f}</div><div class="hs-float">{ring(82, "demo")}<div><b>Transparent by design</b><small>Similarity is a signal, never a score of a person.</small></div></div></div>')
