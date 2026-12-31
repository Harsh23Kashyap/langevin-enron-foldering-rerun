(function(){const e=document.createElement("link").relList;if(e&&e.supports&&e.supports("modulepreload"))return;for(const r of document.querySelectorAll('link[rel="modulepreload"]'))n(r);new MutationObserver(r=>{for(const l of r)if(l.type==="childList")for(const i of l.addedNodes)i.tagName==="LINK"&&i.rel==="modulepreload"&&n(i)}).observe(document,{childList:!0,subtree:!0});function a(r){const l={};return r.integrity&&(l.integrity=r.integrity),r.referrerPolicy&&(l.referrerPolicy=r.referrerPolicy),r.crossOrigin==="use-credentials"?l.credentials="include":r.crossOrigin==="anonymous"?l.credentials="omit":l.credentials="same-origin",l}function n(r){if(r.ep)return;r.ep=!0;const l=a(r);fetch(r.href,l)}})();async function V(){const s=await fetch(new URL("data.json",document.baseURI),{cache:"no-store"});if(!s.ok)throw new Error(`HTTP ${s.status}`);const e=await s.json();if(e.schema!==1||!Array.isArray(e.claims))throw new Error("unexpected data shape");return e}function D(s,e){try{const a=localStorage.getItem(s);if(!a)return e;const n=JSON.parse(a);return typeof n=="object"&&n!==null?{...e,...n}:e}catch{return e}}function _(s,e){try{localStorage.setItem(s,JSON.stringify(e))}catch{}}const j=window.matchMedia("(prefers-reduced-motion: reduce)");class R{constructor(e,a,n,r){this.steps=e,this.intervalMs=a,this.onStep=n,this.onState=r,document.addEventListener("visibilitychange",()=>{document.hidden&&this.pause()})}steps;intervalMs;onStep;onState;timer;step=0;play(){if(j.matches){this.jump(this.steps-1);return}this.timer===void 0&&(this.onState("playing"),this.timer=window.setInterval(()=>{if(this.step>=this.steps-1){this.stop("done");return}this.jump(this.step+1)},this.intervalMs))}pause(){this.timer!==void 0&&this.stop("paused")}reset(){this.stop("paused"),this.jump(0)}jump(e){this.step=Math.max(0,Math.min(e,this.steps-1)),this.onStep(this.step)}stop(e){window.clearInterval(this.timer),this.timer=void 0,this.onState(e)}}function U(s,e,a,n){const r={schema:1,package_version:a.package_version,data_sha256:a.data_sha256,claim_ids:n,exported_at:new Date().toISOString(),...e},l=new Blob([JSON.stringify(r,null,1)],{type:"application/json"}),i=document.createElement("a");i.href=URL.createObjectURL(l),i.download=s,i.click(),URL.revokeObjectURL(i.href)}const T="langevin-foldering-prefs",f="pooled",I="https://spectrum.library.concordia.ca/978684/1/Amayri_PhD_F2014.pdf",B="https://www.cs.cmu.edu/~enron/",F="https://heydamir.design/unslop",g=document.querySelector("#status"),q=document.querySelector("#error"),c=document.querySelector("#app"),p=s=>s.replace(/[&<>"']/g,e=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"})[e]),m=s=>String(s);function N(s){return new Map(s.claims.map(e=>[e.id,e]))}function h(s,e){const a=s.get(e);if(!a)throw new Error(`claim ${e} missing`);return`<p class="claim" id="claim-${e}">${p(a.text)}<span class="claim-meta">Claim ${e}, ${p(a.label)}</span></p>`}function P(s,e,a,n){if(e.compare===f){const[i,C]=n.ci95,$=s.diff_points>C?"above":s.diff_points<i?"below":"inside",u=$==="inside"?"inside the pooled interval":`${$} the pooled interval`;return{kind:"pooled",relation:$,reading:`For ${s.mailbox} the tuned linear SVM's lead sits ${u} of ${m(i)} to ${m(C)} points.`}}const r=a.find(i=>i.mailbox===e.compare),l=s.diff_points>r.diff_points?"larger":"smaller";return{kind:"mailbox",relation:l,other:r,reading:`The tuned linear SVM's lead is ${l} for ${s.mailbox} than for ${r.mailbox}.`}}function z(s,e,a,n){const u=[...s.map(o=>({name:o.mailbox,v:o.diff_points})),{name:"pooled",v:e.diff_points}],k=36+u.length*36+36,w=14,d=o=>116+o/w*496,E=[0,2,4,6,8,10,12,14],[b,S]=e.ci95,y=36+u.length*36;let t=`<svg class="strip" viewBox="0 0 640 ${k}" role="img" aria-labelledby="strip-title strip-desc">`;t+='<title id="strip-title">Tuned linear SVM minus Langevin mixture, in points, per mailbox and pooled</title>',t+=`<desc id="strip-desc">${p(u.map(o=>`${o.name} ${m(o.v)}`).join(", "))}; pooled interval ${m(b)} to ${m(S)}; margin ${m(a)}.</desc>`;for(const o of E)t+=`<line class="grid" x1="${d(o)}" x2="${d(o)}" y1="28" y2="${y}"/><text x="${d(o)}" y="${y+20}" text-anchor="middle" font-size="12">${o}</text>`;return t+=`<rect class="band" x="${d(b)}" y="28" width="${d(S)-d(b)}" height="${y-36+8}" stroke-width="1"/>`,t+=`<line class="zero" x1="${d(0)}" x2="${d(0)}" y1="28" y2="${y}" stroke-width="1.5"/>`,t+=`<line class="margin-line" x1="${d(a)}" x2="${d(a)}" y1="28" y2="${y}" stroke-width="1.5"/>`,t+=`<text x="${d(a)+4}" y="20" font-size="12">margin</text>`,t+=`<text x="${d(b)}" y="20" font-size="12">pooled CI</text>`,u.forEach((o,x)=>{const v=36+x*36+18,M=o.name===n.mailbox,A=o.name===n.compare;t+=`<line class="axis" x1="116" x2="612" y1="${v}" y2="${v}" stroke-width="0.5"/>`,t+=`<text class="${M?"label-selected":""}" x="104" y="${v+4}" text-anchor="end" font-size="13">${p(o.name)}</text>`,o.name==="pooled"?t+=`<rect class="pooled" x="${d(o.v)-6}" y="${v-6}" width="12" height="12"/>`:t+=`<circle class="dot${M?" selected":""}" cx="${d(o.v)}" cy="${v}" r="${M?8:6}"/>`,A&&(t+=`<circle class="ring" cx="${d(o.v)}" cy="${v}" r="11"/>`),t+=`<text class="value${M?" label-selected":""}" x="${d(o.v)+18}" y="${v+4}" font-size="12">${m(o.v)}</text>`}),t+"</svg>"}function H(s){const e=N(s),a=s.cases,n=s.pooled,r=s.margin_points,l=a.map(t=>t.mailbox),i=D(T,{mailbox:l[0],compare:f});l.includes(i.mailbox)||(i.mailbox=l[0]),i.compare!==f&&(!l.includes(i.compare)||i.compare===i.mailbox)&&(i.compare=f);const C=e.get("C6");c.innerHTML=`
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
        <p class="figure">${p(C.display_values[0])} <small>points, Langevin mixture ahead</small></p>
        ${h(e,"C6")}
        <h3>Saved example: where the default SVMs filed each email</h3>
        ${h(e,"C7")}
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
      ${h(e,"C1")}
      <p>The ordering in Table 2.5 holds in this setting: the Langevin mixture is far ahead of the best default-setting SVM (claim C6, in the first folder above). The predictions show why: each default-setting SVM files every test email in the largest training folder, and the default RBF kernel values are nearly constant (claim C7).</p>
    </div>
  </section>

  <section class="section folder" aria-labelledby="close">
    <h2 class="tab" id="close">Thesis numbers against our pipeline: how close we came</h2>
    <div class="folder-body">
      ${h(e,"C11")}
      ${h(e,"C12")}
      <p>So our rerun reproduces the ordering of Table 2.5 but not its levels. Our tokenizer, our chronological protocol, our Gaussian mixture setup and the SVM settings all differ from what the thesis states or leaves open, and this run does not separate their effects.</p>
    </div>
  </section>

  <section class="section folder" aria-labelledby="extension">
    <h2 class="tab" id="extension">Our extension: linear SVM with C tuned on a chronological holdout</h2>
    <div class="folder-body">
      <p class="lead">Because the default SVMs filed every email in one folder, we asked a narrower question before sealing the protocol: does the Langevin mixture's lead survive a linear SVM whose cost C is chosen on a chronological holdout? The answer concerns SVM setup inside our pipeline. It says nothing about the numbers in the thesis.</p>
      ${h(e,"C2")}
      ${h(e,"C3")}
      ${h(e,"C4")}
    </div>
  </section>

  <section class="section folder" aria-labelledby="secondary">
    <h2 class="tab" id="secondary">Same run, secondary comparisons: Gaussian mixture and RBF SVM with gamma 1</h2>
    <div class="folder-body">
      ${h(e,"C8")}
    </div>
  </section>

  <section class="section folder" id="inspector" aria-labelledby="inspector-title" tabindex="-1">
    <h2 class="tab" id="inspector-title">Mailbox inspector: tuned linear SVM minus Langevin mixture, per mailbox</h2>
    <div class="folder-body">
      <p>Pick one of the 4 mailboxes in our cohort to read its difference and the file it comes from, compare it with the pooled result or another mailbox, and download the case record.</p>
      <div class="controls">
        <fieldset>
          <legend>Mailbox</legend>
          <div class="mailboxes">${l.map(t=>`<label><input type="radio" name="mailbox" value="${p(t)}" data-mailbox="${p(t)}">${p(t)}</label>`).join("")}</div>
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
        ${h(e,"C5")}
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
      ${h(e,"C9")}
      ${h(e,"C10")}
      <p>The validator's interval equals ours to the third decimal, so it probably used the same resampling stream. It confirms the procedure and is not an independent estimate. It does not refit the classifiers.</p>
    </div>
  </section>

  <section class="section" aria-labelledby="more">
    <h2 id="more">Limits, evidence and sources</h2>
    <details id="limits">
      <summary>Limits and what was not run</summary>
      ${h(e,"C13")}
      <ul>
        <li>Test emails from folders not yet seen in training count as errors for every method.</li>
        <li>The interval resamples emails within each mailbox; clustering by chronological round is not modelled, so per-mailbox results are shown beside it.</li>
        <li>The question changed after a development run on one other mailbox and before the seal; that mailbox is left out of every number here.</li>
      </ul>
    </details>
    <details>
      <summary>Evidence behind each claim</summary>
      <ul class="evidence-list">${s.claims.map(t=>`<li>Claim ${t.id}, ${p(t.label)}: ${t.evidence.map(o=>`<code>${p(o)}</code>`).join(", ")}</li>`).join("")}</ul>
      <p>Every claim, its label and its evidence files are listed in the study's CLAIMS.md and claims.json. This page loads data.json, which is built only from the validated run and checked field by field against claims.json.</p>
    </details>
    <details>
      <summary>Sources and licenses</summary>
      <ul>
        <li>Thesis: O. Amayri, "Statistical Analysis of Spherical Data: Clustering, Feature Selection and Applications", Ph.D. thesis, Concordia University, 2014. <a href="${I}">PDF at Concordia's Spectrum repository</a>. Copyright of its author; we link to it and do not copy it.</li>
        <li>Data: the Enron email dataset as distributed by CMU, release of May 7, 2015 (<a href="${B}">CMU Enron page</a>). It has no formal license; CMU distributes it as a resource for researchers and asks users to be sensitive to the privacy of the people involved. This page shows no message text.</li>
        <li>Design method: Unslop by Damir Sokolovsky, CC BY 4.0 (<a href="${F}">project page</a>).</li>
      </ul>
    </details>
  </section>`;const $=[...c.querySelectorAll("input[name=mailbox]")],u=c.querySelector("#compare"),k=c.querySelector("#strip"),w=c.querySelector("#play"),d=c.querySelector("#playstate");function E(){u.innerHTML=`<option value="${f}">Pooled result, all 4 mailboxes</option>`+l.filter(t=>t!==i.mailbox).map(t=>`<option value="${p(t)}">${p(t)}</option>`).join(""),u.value=i.compare}function b(){const t=a.find(x=>x.mailbox===i.mailbox),o=P(t,i,a,n);$.forEach(x=>{x.checked=x.value===i.mailbox}),E(),k.innerHTML=z(a,n,r,i),c.querySelector("#case-name").textContent=t.mailbox,c.querySelector("#case-value").textContent=m(t.diff_points),c.querySelector("#case-compare").textContent=o.kind===f?`Pooled over ${n.emails.toLocaleString("en-US")} test emails: ${m(n.diff_points)} points, interval ${m(n.ci95[0])} to ${m(n.ci95[1])}`:`${o.other.mailbox}: ${m(o.other.diff_points)} points`,c.querySelector("#relation").textContent=o.reading,c.querySelector("#case-evidence").textContent=t.evidence}$.forEach(t=>t.addEventListener("change",()=>{i.mailbox=t.value,i.compare===i.mailbox&&(i.compare=f),_(T,i),b()})),u.addEventListener("change",()=>{i.compare=u.value,_(T,i),b()});let S=!0;const y=new R(a.length,1600,t=>{i.mailbox=a[t].mailbox,i.compare===i.mailbox&&(i.compare=f),b()},t=>{S=t==="done",d.textContent=t==="playing"?"Playing":t==="paused"?"Paused":"Done",w.textContent=t==="playing"?"Pause":"Play the 4 mailboxes"});w.addEventListener("click",()=>{if(w.textContent==="Pause"){y.pause();return}S&&y.jump(0),S=!1,y.play()}),j.matches&&(w.hidden=!0,c.querySelector("#motion-note").hidden=!1),c.querySelector("#export").addEventListener("click",()=>{const t=a.find(v=>v.mailbox===i.mailbox),o=P(t,i,a,n),x=o.kind===f?{kind:"pooled",diff_points:n.diff_points,ci95:n.ci95,emails:n.emails,evidence:n.evidence}:{kind:"mailbox",mailbox:o.other.mailbox,diff_points:o.other.diff_points,evidence:o.other.evidence};U(`langevin-foldering-case-${t.mailbox}.json`,{record:"mailbox case record",methods:s.methods,case:t,compare:x,relation:o.relation,reading:o.reading},s,o.kind===f?["C5","C2"]:["C5"])}),b()}const L=document.querySelector("#retry");async function O(s=!1){s&&L.setAttribute("aria-disabled","true"),g.classList.remove("done"),g.setAttribute("aria-busy","true"),g.textContent="Loading saved results",s||(q.hidden=!0);try{const e=await V();if(!Array.isArray(e.cases)||typeof e.pooled!="object")throw new Error("unexpected data shape");H(e),c.hidden=!1,c.setAttribute("data-ready",""),g.setAttribute("aria-busy","false"),g.textContent="Data loaded",g.classList.add("done");const a=document.activeElement===L;if(q.hidden=!0,a){const n=[...document.querySelectorAll("h1")].find(r=>r.getClientRects().length>0);n.tabIndex=-1,n.focus()}}catch{c.hidden=!0,c.removeAttribute("data-ready"),g.setAttribute("aria-busy","false"),g.textContent="",q.hidden=!1}finally{L.removeAttribute("aria-disabled")}}L.addEventListener("click",()=>{L.getAttribute("aria-disabled")!=="true"&&O(!0)});O();
