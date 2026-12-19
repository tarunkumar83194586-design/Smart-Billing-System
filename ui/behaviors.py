"""Small client-side behaviours Streamlit can't do natively. Installed once into the parent page.

IMPORTANT: st.html silently drops a whole <script> if its text contains a literal "<" character, so the script
below must not use "<" (write `!(a>=b)` instead of `a<b`, and build markup with DOM calls, not tag strings).
"""
import json

import streamlit as st

_JS = r"""
(function(){
  if (window.__sb) return; window.__sb = true;
  const fmt=(n,d)=>n.toLocaleString('en-US',{minimumFractionDigits:d,maximumFractionDigits:d});
  const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
  function count(el){
    if(el.dataset.done) return; el.dataset.done='1'; if(reduce) return;
    const to=parseFloat(el.dataset.count)||0, dec=+el.dataset.decimals||0, pre=el.dataset.prefix||'', t0=performance.now();
    (function step(t){const p=Math.min(1,(t-t0)/1100);el.textContent=pre+fmt(to*(1-Math.pow(1-p,3)),dec);if(!(p>=1))requestAnimationFrame(step);})(t0);
  }
  const scan=()=>document.querySelectorAll('[data-count]').forEach(count);
  const clock=()=>{const n=new Date(),a=n.toLocaleTimeString([],{hour:'2-digit',minute:'2-digit',second:'2-digit'}),d=n.toLocaleDateString([],{weekday:'short',day:'numeric',month:'short',year:'numeric'}),t=a+'|'+d;
    document.querySelectorAll('[data-clock]').forEach(e=>{if(e.dataset.t!==t){e.dataset.t=t;const bold=document.createElement('b');bold.textContent=a;e.replaceChildren(bold,d);}});};
  /* Only react to nodes being added; writing text inside counters/clock must never re-trigger this observer. */
  let queued=false;
  new MutationObserver(()=>{if(queued)return;queued=true;requestAnimationFrame(()=>{queued=false;scan();clock();});}).observe(document.body,{childList:true,subtree:true});
  setInterval(clock,1000); scan(); clock();
  document.addEventListener('click',e=>{
    if(e.target.closest('.sb-print')){window.print();return;}
    const b=e.target.closest('button'); if(!b) return;
    if(!reduce){const r=b.getBoundingClientRect(),s=Math.max(r.width,r.height),x=document.createElement('span');
      x.className='sb-ripple';x.style.cssText='width:'+s+'px;height:'+s+'px;left:'+(e.clientX-r.left-s/2)+'px;top:'+(e.clientY-r.top-s/2)+'px';
      b.appendChild(x);setTimeout(()=>x.remove(),600);}
    if(b.matches('[data-testid^="stBaseButton-primary"]')){b.setAttribute('data-loading','1');setTimeout(()=>b.removeAttribute('data-loading'),1400);}
  },true);
  document.addEventListener('keydown',e=>{
    const a=document.activeElement,typing=a&&(/INPUT|TEXTAREA|SELECT/.test(a.tagName)||a.isContentEditable);
    if(e.key==='/'&&!typing){const i=document.querySelector('.st-key-global_q input');if(i){e.preventDefault();i.focus();}}
  });
})();
"""


assert "<" not in _JS, "the injected script must not contain a literal <"


def inject() -> None:
    """Runs the script once per browser page (guarded by an element id) without an iframe where supported."""
    guard = "if(!document.getElementById('sb-behaviors')){const m=document.createElement('meta');m.id='sb-behaviors';document.head.appendChild(m);"
    try:
        st.html(f"<script>{guard}{_JS}}}</script>", unsafe_allow_javascript=True)
    except TypeError:  # older Streamlit: fall back to a zero-height component iframe that injects into the parent page
        import streamlit.components.v1 as components
        loader = ("<script>(function(){const d=window.parent.document;if(d.getElementById('sb-behaviors'))return;"
                  "const s=d.createElement('script');s.id='sb-behaviors';s.textContent=" + json.dumps(_JS) + ";d.head.appendChild(s);})();</script>")
        components.html(loader, height=0)
