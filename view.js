const caseTitle=i=>en?creditStudy[i].title:creditStudy[i].vn
function chapterLinks(){
 return '<div class="cp-links"><a href="#studies"><small>CREDIT RWA</small><h2>'+t('Chiến lược vốn và RWA','RWA and capital strategy')+'</h2>'+t('9 phân tích từ khoản vay đến kế hoạch vốn','Nine studies from loans to capital plans')+' ↗</a><a href="#report"><small>POWER BI</small><h2>'+t('Báo cáo bổ sung','Supplementary report')+'</h2>'+t('9 trang và 46 công thức DAX','9 pages and 46 DAX measures')+' ↗</a></div>'
}
function capitalStudies(){
 return '<div class="cp-text"><small>CAPITAL STRATEGY</small><h1>'+t('Tăng trưởng đến đâu thì cần bổ sung vốn?','When does growth require fresh capital?')+'</h1><p>'+t('Tôi so sánh hai cách phân bổ tín dụng theo mục tiêu CAR nội bộ 11,5%. Phép tính tĩnh trả lời cho thời điểm hiện tại. Kế hoạch ba năm tính thêm tác động của dự phòng và lợi nhuận giữ lại. Công bố ngân hàng ở phần cuối là dữ liệu đối chiếu riêng.','I tested two lending mixes against an internal 11.5% CAR target. The static result covers one date. The three-year projection also captures provisions and retained earnings. Bank disclosures are a separate comparison.')+'</p>'+
 creditStudy.map((p,i)=>'<article><small>'+p.scope+'</small><h2>'+caseTitle(i)+'</h2><p>'+(en?p.headline:p.vi+' '+p.action)+'</p><a href="#report" data-study="'+i+'">'+t('Mở phân tích','Explore analysis')+' ↗</a>　<a href="'+p.source+'">'+t('Dữ liệu tổng hợp','Source aggregates')+' ↗</a></article>').join('')+
 '</div>'
}

let cpIndex=0,cpFilter,cpDesign=false
document.addEventListener('click',event=>{
 const target=event.target.closest('[data-study]')
 if(target){cpIndex=+target.dataset.study;cpFilter=undefined;cpDesign=false}
})
function reportShell(){
 return `<div class="cp-text"><small>VIETNAM CAPITAL　/　POWER BI</small><h1>${t("Chiến lược vốn và RWA","RWA and capital strategy")}</h1>
 <p>${t("Tôi lập trình bản tương tác để minh họa báo cáo Power BI bằng dữ liệu tổng hợp. Tab Ảnh mẫu hiển thị thiết kế dự kiến. Để xem báo cáo trong Power BI Desktop, bạn có thể","I built this interactive web preview from the study aggregates. Design previews show the planned layouts. To inspect the report in Power BI Desktop, you can")} <a href="mailto:nguyen28052005@gmail.com?subject=Capital%20PBIX">${t("xin file PBIX qua email","request the PBIX by email")} ↗</a>.</p></div>
 <div id="cp-board"></div><div id="cp-comment"></div><div class="cp-dax"><h2>46 DAX measures</h2>
 <input type="search" aria-label="DAX" placeholder="${t("Tìm công thức","Search measures")}">
 ${creditStudy.flatMap(p=>Object.entries(p.dax).map(([name,dax])=>`<details><summary>${name}</summary><pre>${name} = ${dax}</pre></details>`)).join('')}</div>`
}
function mountCreditStudy(){
 const el=$('#cp-board')
 const formatStudy=(n,f)=>f.endsWith('%')?fmt(n*100,2)+'%':fmt(n,f.split('.')[1]?.length||0)
 function draw(){
  const p=creditStudy[cpIndex],k=p.dims.length,ms=p.metrics
  const choice=cpFilter??p.default
  const rows=p.rows.filter(r=>choice==='All'||r[k-1]===choice)
  const sum=j=>rows.reduce((s,r)=>s+r[k+j],0)
  const card=j=>{
   let value=sum(j),label=ms[j]
   if(p.anchor && choice==='All'){
    value=rows.find(r=>r[0]===p.anchor)[k+j]
    label=p.anchor+' · '+label
   }
   if(p.ratios[j]){const [a,b]=p.ratios[j];value=sum(a)/sum(b)}
   return `<div><small>${label}</small><strong>${formatStudy(value,p.formats[j])}</strong></div>`
  }
  function chart([title,...js]){
   const max=Math.max(...rows.flatMap(r=>js.map(j=>r[k+j])))||1
   return `<div class="cp-chart"><b>${title}</b><div class="cp-key">${js.map((j,i)=>`<span class="tone${i}">● ${ms[j]}</span>`).join('')}</div>
    ${rows.map(r=>`<div class="cp-bar"><span>${r[0]}</span><div>${js.map((j,i)=>`<div title="${ms[j]} · ${formatStudy(r[k+j],p.formats[j])}"><i class="tone${i}" style="width:${Math.max(0,100*r[k+j]/max)}%"></i></div>`).join('')}</div><span>${js.map(j=>formatStudy(r[k+j],p.formats[j])).join(' / ')}</span></div>`).join('')}</div>`
  }
  el.innerHTML=`<div class="cp-tabs">${creditStudy.map((a,i)=>`<button data-index="${i}" aria-pressed="${i===cpIndex}">${a.id} · ${caseTitle(i)}</button>`).join('')}</div>
   <div class="cp-actions"><button data-change="-1" aria-label="Previous">←</button>${p.id} / 09<button data-change="1" aria-label="Next">→</button>
   <button id="cp-mode">${cpDesign?t('Tương tác','Interactive'):t('Ảnh mẫu','Design preview')}</button>
   <button id="cp-expand">${document.fullscreenElement?t('Thoát','Exit'):t('Toàn màn hình','Full screen')}</button></div>
   ${cpDesign?`<img alt="${p.title}" src="capital-${p.id}.png">`:`<div class="cp-sheet">
   <div class="cp-top"><div><small>${p.id}　/　${p.scope}</small><h2>${caseTitle(cpIndex)}</h2></div>
   <label>${p.filter} <select>${[...(k===1?['All']:[]),...p.options].map(x=>`<option ${x===choice?'selected':''}>${x}</option>`).join('')}</select></label></div>
   <div class="cp-numbers">${p.cards.map(card).join('')}</div><div class="cp-charts">${p.charts.map(chart).join('')}</div>
   <div class="cp-table"><table><thead><tr>${p.dims.concat(ms).map(x=>`<th>${x}</th>`).join('')}</tr></thead><tbody>${rows.map(r=>`<tr>${r.slice(0,k).concat(ms.map((_,j)=>formatStudy(r[k+j],p.formats[j]))).map(v=>`<td>${v}</td>`).join('')}</tr>`).join('')}</tbody></table></div></div>`}`
  const active=el.querySelector('[aria-pressed=true]')
  active.parentElement.scrollLeft=active.offsetLeft-30
  $('#cp-comment').innerHTML=`<small>${t('NHẬN ĐỊNH TRÊN MẪU GỐC','ORIGINAL STUDY FINDING')}　/　${p.id}</small><h2>${en?p.headline:p.vi}</h2><p>${en?['Compare the shortfall under both lending mixes.','Separate large exposures from high RWA density.','Check exposure changes before attributing the increase to risk weights.','Track the lowest CAR across all years.','Reconcile provisions to retained earnings before setting dividends.','Evaluate lower growth alongside a capital injection.','Treat the crossing point as a scenario threshold, not a forecast.','Reassess the funding need after collateral stress.','Compare banks on the same date and reporting perimeter.'][cpIndex]:p.action}</p><a href="${p.source}">${t('Nguồn dữ liệu','Source aggregates')} ↗</a>`
 }
 function step(i){cpIndex=(i+9)%9;cpFilter=undefined;draw()}
 el.onchange=e=>{cpFilter=e.target.value;draw()}
 el.onclick=e=>{
  const b=e.target.closest('button')
  if(!b)return
  if(b.dataset.index)step(+b.dataset.index)
  if(b.dataset.change)step(cpIndex+Number(b.dataset.change))
  if(b.id==='cp-mode'){cpDesign=!cpDesign;draw()}
  if(b.id==='cp-expand'){if(document.fullscreenElement)document.exitFullscreen();else if(el.requestFullscreen)el.requestFullscreen();else el.classList.toggle('cp-wide')}
 }
 el.onfullscreenchange=draw
 el.onkeydown=e=>{if(e.target.tagName!=='SELECT'&&['ArrowLeft','ArrowRight'].includes(e.key)){e.preventDefault();step(cpIndex+(e.key==='ArrowRight'?1:-1));el.focus({preventScroll:true})}}
 el.tabIndex=0
 $('.cp-dax input').oninput=e=>document.querySelectorAll('.cp-dax details').forEach(d=>d.hidden=!d.textContent.toLowerCase().includes(e.target.value.trim().toLowerCase()))
 draw()
}