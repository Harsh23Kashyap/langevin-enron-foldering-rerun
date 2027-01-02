(function(){const e=document.createElement("link").relList;if(e&&e.supports&&e.supports("modulepreload"))return;for(const r of document.querySelectorAll('link[rel="modulepreload"]'))n(r);new MutationObserver(r=>{for(const l of r)if(l.type==="childList")for(const i of l.addedNodes)i.tagName==="LINK"&&i.rel==="modulepreload"&&n(i)}).observe(document,{childList:!0,subtree:!0});function o(r){const l={};return r.integrity&&(l.integrity=r.integrity),r.referrerPolicy&&(l.referrerPolicy=r.referrerPolicy),r.crossOrigin==="use-credentials"?l.credentials="include":r.crossOrigin==="anonymous"?l.credentials="omit":l.credentials="same-origin",l}function n(r){if(r.ep)return;r.ep=!0;const l=o(r);fetch(r.href,l)}})();async function I(){const s=await fetch(new URL("data.json",document.baseURI),{cache:"no-store"});if(!s.ok)throw new Error(`HTTP ${s.status}`);const e=await s.json();if(e.schema!==1||!Array.isArray(e.claims))throw new Error("unexpected data shape");return e}function R(s,e){try{const o=localStorage.getItem(s);if(!o)return e;const n=JSON.parse(o);return typeof n=="object"&&n!==null?{...e,...n}:e}catch{return e}}function O(s,e){try{localStorage.setItem(s,JSON.stringify(e))}catch{}}const V=window.matchMedia("(prefers-reduced-motion: reduce)");class U{constructor(e,o,n,r){this.steps=e,this.intervalMs=o,this.onStep=n,this.onState=r,document.addEventListener("visibilitychange",()=>{document.hidden&&this.pause()})}steps;intervalMs;onStep;onState;timer;step=0;play(){if(V.matches){this.jump(this.steps-1);return}this.timer===void 0&&(this.onState("playing"),this.timer=window.setInterval(()=>{if(this.step>=this.steps-1){this.stop("done");return}this.jump(this.step+1)},this.intervalMs))}pause(){this.timer!==void 0&&this.stop("paused")}reset(){this.stop("paused"),this.jump(0)}jump(e){this.step=Math.max(0,Math.min(e,this.steps-1)),this.onStep(this.step)}stop(e){window.clearInterval(this.timer),this.timer=void 0,this.onState(e)}}function B(s,e,o,n){const r={schema:1,package_version:o.package_version,data_sha256:o.data_sha256,claim_ids:n,exported_at:new Date().toISOString(),...e},l=new Blob([JSON.stringify(r,null,1)],{type:"application/json"}),i=document.createElement("a");i.href=URL.createObjectURL(l),i.download=s,i.click(),URL.revokeObjectURL(i.href)}const P="langevin-foldering-prefs",y="pooled",F="https://spectrum.library.concordia.ca/978684/1/Amayri_PhD_F2014.pdf",N="https://www.cs.cmu.edu/~enron/",z="https://heydamir.design/unslop",S=document.querySelector("#status"),j=document.querySelector("#error"),p=document.querySelector("#app"),u=s=>s.replace(/[&<>"']/g,e=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"})[e]),h=s=>String(s);function H(s){return new Map(s.claims.map(e=>[e.id,e]))}function m(s,e){const o=s.get(e);if(!o)throw new Error(`claim ${e} missing`);return`<p class="claim" id="claim-${e}">${u(o.text)}<span class="claim-meta">Claim ${e}, ${u(o.label)}</span></p>`}function A(s,e,o,n){if(e.compare===y){const[i,M]=n.ci95,C=s.diff_points>M?"above":s.diff_points<i?"below":"inside",f=C==="inside"?"inside the pooled interval":`${C} the pooled interval`;return{kind:"pooled",relation:C,reading:`For ${s.mailbox} the tuned linear SVM's lead sits ${f} of ${h(i)} to ${h(M)} points.`}}const r=o.find(i=>i.mailbox===e.compare),l=s.diff_points>r.diff_points?"larger":"smaller";return{kind:"mailbox",relation:l,other:r,reading:`The tuned linear SVM's lead is ${l} for ${s.mailbox} than for ${r.mailbox}.`}}function G(s,e,o,n){const f=[...s.map(a=>({name:a.mailbox,v:a.diff_points})),{name:"pooled",v:e.diff_points}],T=36+f.length*36+36,g=14,c=a=>116+a/g*496,q=[0,2,4,6,8,10,12,14],[b,$]=e.ci95,x=36+f.length*36;let t=`<svg class="strip" viewBox="0 0 640 ${T}" role="img" aria-labelledby="strip-title strip-desc">`;t+='<title id="strip-title">Tuned linear SVM minus Langevin mixture, in points, per mailbox and pooled</title>',t+=`<desc id="strip-desc">${u(f.map(a=>`${a.name} ${h(a.v)}`).join(", "))}; pooled interval ${h(b)} to ${h($)}; margin ${h(o)}.</desc>`;for(const a of q)t+=`<line class="grid" x1="${c(a)}" x2="${c(a)}" y1="28" y2="${x}"/><text x="${c(a)}" y="${x+20}" text-anchor="middle" font-size="12">${a}</text>`;t+=`<rect class="band" x="${c(b)}" y="28" width="${c($)-c(b)}" height="${x-36+8}" stroke-width="1"/>`,t+=`<line class="zero" x1="${c(0)}" x2="${c(0)}" y1="28" y2="${x}" stroke-width="1.5"/>`,t+=`<line class="margin-line" x1="${c(o)}" x2="${c(o)}" y1="28" y2="${x}" stroke-width="1.5"/>`,t+=`<text x="${c(o)+4}" y="20" font-size="12">margin</text>`,t+=`<text x="${c(b)}" y="20" font-size="12">pooled CI</text>`,f.forEach((a,E)=>{const v=36+E*36+18,L=a.name===n.mailbox,_=a.name===n.compare;t+=`<line class="axis" x1="116" x2="612" y1="${v}" y2="${v}" stroke-width="0.5"/>`,t+=`<text class="${L?"label-selected":""}" x="104" y="${v+4}" text-anchor="end" font-size="13">${u(a.name)}</text>`,a.name==="pooled"?t+=`<rect class="pooled" x="${c(a.v)-6}" y="${v-6}" width="12" height="12"/>`:t+=`<circle class="dot${L?" selected":""}" cx="${c(a.v)}" cy="${v}" r="${L?8:6}"/>`,_&&(t+=`<circle class="ring" cx="${c(a.v)}" cy="${v}" r="11"/>`),t+=`<text class="value${L?" label-selected":""}" x="${c(a.v)+18}" y="${v+4}" font-size="12">${h(a.v)}</text>`});const d=a=>100*a/g,w=f.map(a=>{const E=a.name===n.mailbox,v=a.name===n.compare,L=a.name==="pooled"?"pooled":E?"selected":v?"compared":"",_=E?" · selected":v?" · comparison":"";return`<div class="phone-mailbox">
      <span>${u(a.name)}${_}</span><strong>${h(a.v)}</strong>
      <div class="phone-mailbox-track" aria-hidden="true">
        <span class="phone-mailbox-band" style="left:${d(b)}%;width:${d($-b)}%"></span>
        <span class="phone-mailbox-margin" style="left:${d(o)}%"></span>
        <span class="phone-mailbox-dot ${L}" style="left:${d(a.v)}%"></span>
      </div>
    </div>`}).join("");return t+`</svg><div class="phone-mailboxes">${w}
    <p>Scale: 0–${g} points. Shaded band: pooled 95% CI, ${h(b)}–${h($)}. Dashed line: ${h(o)}-point margin.</p></div>`}function J(s){const e=H(s),o=s.cases,n=s.pooled,r=s.margin_points,l=o.map(t=>t.mailbox),i=R(P,{mailbox:l[0],compare:y});l.includes(i.mailbox)||(i.mailbox=l[0]),i.compare!==y&&(!l.includes(i.compare)||i.compare===i.mailbox)&&(i.compare=y);const M=e.get("C6");p.innerHTML=`
  <section class="hero" aria-labelledby="question">
    <div class="hero-question">
      <h1 id="question">Does a Langevin mixture file Enron email into folders more accurately than an SVM?</h1>
      <div class="folder">
        <h2 class="tab">Thesis setting, Table 2.5</h2>
        <div class="folder-body">
          <p class="lead">O. Amayri's 2014 Ph.D. thesis (Concordia University) treats each email as a direction on a sphere and classifies it with a Langevin mixture, a model built for directional data. Table 2.5 reports that classifier ahead of SVMs with polynomial, RBF and sigmoid kernels on the folders of 7 Enron users, and ahead of a Gaussian mixture on most of them.</p>
          <p><a class="action" href="#inspector">Inspect a mailbox</a></p>
        </div>
      </div>
    </div>
    <div class="folder">
      <h2 class="tab">Our rerun, libsvm default settings</h2>
      <div class="folder-body">
        <p class="figure">${u(M.display_values[0])} <small>points, Langevin mixture ahead</small></p>
        ${m(e,"C6")}
        <h3>Saved example: where the default SVMs filed each email</h3>
        ${m(e,"C7")}
      </div>
    </div>
  </section>

  <section class="section folder" aria-labelledby="paper">
    <h2 class="tab" id="paper">Thesis setting: what Section 2.4.2 set out to do</h2>
    <div class="folder-body">
      <p>The thesis asks whether a model made for directional data sorts email into folders better than the usual text classifiers. Each email becomes a vector of term weights scaled to length one, so only its direction matters. A Langevin distribution (also called von Mises-Fisher) describes directions gathered around a mean direction, and the thesis fits mixtures of them. We rebuilt the classifier as one mixture per folder, with a new email going to the folder whose model makes it most probable; the thesis does not spell this step out.</p>
      <p>Section 2.4.2 orders each user's email by date and tests in chronological rounds: train on the earlier emails, file the next batch, repeat. Table 2.5 reports each method's average accuracy and variance per user. No code or outputs were released with the thesis.</p>
      <details>
        <summary>Method in plain terms, as we rebuilt it</summary>
        <p>Text: subject line and body, lowercased words, English stop words removed, rare terms dropped, counts scaled to length one.</p>
        <p>Langevin mixture: one mixture per folder fitted by expectation maximisation, the number of components chosen by message length, then a Bayes rule with training folder frequencies as priors.</p>
        <p>Gaussian mixture: the thesis does not say how it fitted one to vectors with thousands of terms; ours reduces them with a truncated SVD first.</p>
        <p>SVMs: the thesis names libsvm and gives no settings, so the rerun uses libsvm's default cost and kernel settings through scikit-learn.</p>
      </details>
    </div>
  </section>

  <section class="section folder" aria-labelledby="rerun">
    <h2 class="tab" id="rerun">Our rerun: libsvm default settings, Enron release of May 7, 2015</h2>
    <div class="folder-body">
      ${m(e,"C1")}
      <p>The ordering in Table 2.5 holds in this setting: the Langevin mixture is far ahead of the best default-setting SVM (claim C6, in the first folder above). The predictions show why: each default-setting SVM files every test email in the largest training folder, and the default RBF kernel values are nearly constant (claim C7).</p>
    </div>
  </section>

  <section class="section folder" aria-labelledby="close">
    <h2 class="tab" id="close">Thesis numbers against our pipeline: how close we came</h2>
    <div class="folder-body">
      ${m(e,"C11")}
      ${m(e,"C12")}
      <p>So our rerun reproduces the ordering of Table 2.5 but not its levels. Our tokenizer, our chronological protocol, our Gaussian mixture setup and the SVM settings all differ from what the thesis states or leaves open, and this run does not separate their effects.</p>
    </div>
  </section>

  <section class="section folder" aria-labelledby="extension">
    <h2 class="tab" id="extension">Our extension: linear SVM with C tuned on a chronological holdout</h2>
    <div class="folder-body">
      <p class="lead">Because the default SVMs filed every email in one folder, we asked a narrower question before sealing the protocol: does the Langevin mixture's lead survive a linear SVM whose cost C is chosen on a chronological holdout? The answer concerns SVM setup inside our pipeline. It says nothing about the numbers in the thesis.</p>
      ${m(e,"C2")}
      ${m(e,"C3")}
      ${m(e,"C4")}
    </div>
  </section>

  <section class="section folder" aria-labelledby="secondary">
    <h2 class="tab" id="secondary">Same run, secondary comparisons: Gaussian mixture and RBF SVM with gamma 1</h2>
    <div class="folder-body">
      ${m(e,"C8")}
    </div>
  </section>

  <section class="section folder" id="inspector" aria-labelledby="inspector-title" tabindex="-1">
    <h2 class="tab" id="inspector-title">Mailbox inspector: tuned linear SVM minus Langevin mixture, per mailbox</h2>
    <div class="folder-body">
      <p>Pick one of the 4 mailboxes in our cohort to read its difference and the file it comes from, compare it with the pooled result or another mailbox, and download the case record.</p>
      <div class="controls">
        <fieldset>
          <legend>Mailbox</legend>
          <div class="mailboxes">${l.map(t=>`<label><input type="radio" name="mailbox" value="${u(t)}" data-mailbox="${u(t)}">${u(t)}</label>`).join("")}</div>
        </fieldset>
        <div>
          <label class="field-label" for="compare">Compare with</label>
          <select id="compare"></select>
        </div>
      </div>
      <div class="chart-wrap">
        <p class="chart-caption" id="strip-caption">Points by which the tuned linear SVM was more accurate than the Langevin mixture. Band: pooled 95 percent interval. Dashed line: the 2-point margin of the decision rule.</p>
        <div class="scroll-region" role="region" aria-labelledby="strip-caption" tabindex="0" id="strip"></div>
      </div>
      <div class="evidence">
        <dl class="pair-list">
          <dt>Mailbox</dt><dd id="case-name" class="mono"></dd>
          <dt>Tuned linear SVM minus Langevin mixture</dt><dd><span id="case-value"></span> points</dd>
          <dt>Compared with</dt><dd id="case-compare"></dd>
          <dt>Reading</dt><dd id="relation"></dd>
          <dt>Evidence</dt><dd><code id="case-evidence"></code></dd>
        </dl>
        ${m(e,"C5")}
      </div>
      <div class="actions">
        <button id="export" type="button">Download case record</button>
        <button id="play" type="button" class="quiet">Play the 4 mailboxes</button>
        <span id="playstate" aria-live="polite"></span>
      </div>
      <p id="motion-note" class="claim-meta" hidden>Motion is reduced on this device, so the strip stays still; pick a mailbox above.</p>
    </div>
  </section>

  <section class="section folder" aria-labelledby="checks">
    <h2 class="tab" id="checks">Checks on our run: separate validator and clean rerun</h2>
    <div class="folder-body">
      ${m(e,"C9")}
      ${m(e,"C10")}
      <p>The validator's interval equals ours to the third decimal, so it probably used the same resampling stream. It confirms the procedure and is not an independent estimate. It does not refit the classifiers.</p>
    </div>
  </section>

  <section class="section" aria-labelledby="more">
    <h2 id="more">Limits, evidence and sources</h2>
    <details id="limits">
      <summary>Limits and what was not run</summary>
      ${m(e,"C13")}
      <ul>
        <li>Test emails from folders not yet seen in training count as errors for every method.</li>
        <li>The interval resamples emails within each mailbox; clustering by chronological round is not modelled, so per-mailbox results are shown beside it.</li>
        <li>The question changed after a development run on one other mailbox and before the seal; that mailbox is left out of every number here.</li>
      </ul>
    </details>
    <details>
      <summary>Evidence behind each claim</summary>
      <ul class="evidence-list">${s.claims.map(t=>`<li>Claim ${t.id}, ${u(t.label)}: ${t.evidence.map(d=>`<code>${u(d)}</code>`).join(", ")}</li>`).join("")}</ul>
      <p>Every claim, its label and its evidence files are listed in the study's CLAIMS.md and claims.json. This page loads data.json, which is built only from the validated run and checked field by field against claims.json.</p>
    </details>
    <details>
      <summary>Sources and licenses</summary>
      <ul>
        <li>Thesis: O. Amayri, "Statistical Analysis of Spherical Data: Clustering, Feature Selection and Applications", Ph.D. thesis, Concordia University, 2014. <a href="${F}">PDF at Concordia's Spectrum repository</a>. Copyright of its author; we link to it and do not copy it.</li>
        <li>Data: the Enron email dataset as distributed by CMU, release of May 7, 2015 (<a href="${N}">CMU Enron page</a>). It has no formal license; CMU distributes it as a resource for researchers and asks users to be sensitive to the privacy of the people involved. This page shows no message text.</li>
        <li>Design method: Unslop by Damir Sokolovsky, CC BY 4.0 (<a href="${z}">project page</a>).</li>
      </ul>
    </details>
  </section>`;const C=[...p.querySelectorAll("input[name=mailbox]")],f=p.querySelector("#compare"),T=p.querySelector("#strip"),g=p.querySelector("#play"),c=p.querySelector("#playstate");function q(){f.innerHTML=`<option value="${y}">Pooled result, all 4 mailboxes</option>`+l.filter(t=>t!==i.mailbox).map(t=>`<option value="${u(t)}">${u(t)}</option>`).join(""),f.value=i.compare}function b(){const t=o.find(w=>w.mailbox===i.mailbox),d=A(t,i,o,n);C.forEach(w=>{w.checked=w.value===i.mailbox}),q(),T.innerHTML=G(o,n,r,i),p.querySelector("#case-name").textContent=t.mailbox,p.querySelector("#case-value").textContent=h(t.diff_points),p.querySelector("#case-compare").textContent=d.kind===y?`Pooled over ${n.emails.toLocaleString("en-US")} test emails: ${h(n.diff_points)} points, interval ${h(n.ci95[0])} to ${h(n.ci95[1])}`:`${d.other.mailbox}: ${h(d.other.diff_points)} points`,p.querySelector("#relation").textContent=d.reading,p.querySelector("#case-evidence").textContent=t.evidence}C.forEach(t=>t.addEventListener("change",()=>{i.mailbox=t.value,i.compare===i.mailbox&&(i.compare=y),O(P,i),b()})),f.addEventListener("change",()=>{i.compare=f.value,O(P,i),b()});let $=!0;const x=new U(o.length,1600,t=>{i.mailbox=o[t].mailbox,i.compare===i.mailbox&&(i.compare=y),b()},t=>{$=t==="done",c.textContent=t==="playing"?"Playing":t==="paused"?"Paused":"Done",g.textContent=t==="playing"?"Pause":"Play the 4 mailboxes"});g.addEventListener("click",()=>{if(g.textContent==="Pause"){x.pause();return}$&&x.jump(0),$=!1,x.play()}),V.matches&&(g.hidden=!0,p.querySelector("#motion-note").hidden=!1),p.querySelector("#export").addEventListener("click",()=>{const t=o.find(a=>a.mailbox===i.mailbox),d=A(t,i,o,n),w=d.kind===y?{kind:"pooled",diff_points:n.diff_points,ci95:n.ci95,emails:n.emails,evidence:n.evidence}:{kind:"mailbox",mailbox:d.other.mailbox,diff_points:d.other.diff_points,evidence:d.other.evidence};B(`langevin-foldering-case-${t.mailbox}.json`,{record:"mailbox case record",methods:s.methods,case:t,compare:w,relation:d.relation,reading:d.reading},s,d.kind===y?["C5","C2"]:["C5"])}),b()}const k=document.querySelector("#retry");async function D(s=!1){s&&k.setAttribute("aria-disabled","true"),S.classList.remove("done"),S.setAttribute("aria-busy","true"),S.textContent="Loading saved results",s||(j.hidden=!0);try{const e=await I();if(!Array.isArray(e.cases)||typeof e.pooled!="object")throw new Error("unexpected data shape");J(e),p.hidden=!1,p.setAttribute("data-ready",""),S.setAttribute("aria-busy","false"),S.textContent="Data loaded",S.classList.add("done");const o=document.activeElement===k;if(j.hidden=!0,o){const n=[...document.querySelectorAll("h1")].find(r=>r.getClientRects().length>0);n.tabIndex=-1,n.focus()}}catch{p.hidden=!0,p.removeAttribute("data-ready"),S.setAttribute("aria-busy","false"),S.textContent="",j.hidden=!1}finally{k.removeAttribute("aria-disabled")}}k.addEventListener("click",()=>{k.getAttribute("aria-disabled")!=="true"&&D(!0)});D();
