'use strict';

const {summary:S,planning:P,disclosures:B,loans:L,sensitivity:X,rules:R,issues:Q,stamp}=BASEL;
const $=s=>document.querySelector(s),main=$('main'), keys=['cet1','tier1','car'],names=['CET1','Tier 1','CAR'];
const state={growth:15,scenario:'adverse',period:'after',seg:'all',q:'',sort:'customer_rwa',dir:'desc',page:0,id:'S001',effect:'change',scope:'separate',bank:'VIB',time:'annual',shock:6,stress:15,haircut:0,moveSeg:'all',sign:'abs'};
let en=new URLSearchParams(location.search).get('lang')==='en';
const t=(a,b)=>en?b:a;
const fmt=(x,n=2)=>x==null||x===''?'—':Number(x).toLocaleString(en?'en-US':'vi-VN',{minimumFractionDigits:n,maximumFractionDigits:n});
const pct=x=>fmt(x)+'%',bn=x=>fmt(+x/1e9),mil=x=>fmt(+x/1e6,3),unit=()=>t('tỷ đồng','VND bn'),year=y=>t('Năm ','Year ')+y;
const labels=()=>({home:t('Tổng quan','Overview'),banks:t('Đối soát VIB','VIB review'),loans:t('Khoản vay','Loans'),bridge:t('Biến động RWA','RWA bridge'),plan:t('Kế hoạch vốn','Capital plan'),stress:t('Sức chịu đựng','Stress tests'),studies:t('Phân tích vốn','Capital studies'),report:'Power BI',proof:t('Kiểm định & tài liệu','Checks & files')});
const segs=()=>({all:t('Tất cả','All'),sme:'SME',corporate:t('Doanh nghiệp khác','Other corporate'),retail:t('Bán lẻ','Retail'),residential:t('Nhà ở','Housing')});
const scen=()=>({base:t('Cơ sở','Base'),adverse:t('Bất lợi','Adverse'),severe:t('Nghiêm trọng','Severe')});
const select=(k,label,opts)=>`<label>${label}<select id="${k}" data-set="${k}">${Object.entries(opts).map(([v,a])=>`<option value="${v}" ${v==state[k]?'selected':''}>${a}</option>`).join('')}</select></label>`;
const link=(url,label,cl='btn')=>`<a class="${cl}" href="${url}">${label}</a>`;
const jump=(id,title)=>`<button class="rowlink" data-loan="${id}">${title||id}</button>`;
const stats=rows=>`<div class="stats">${rows.map(([a,b,c])=>`<div><small>${a}</small><strong>${b}</strong><small>${c||''}</small></div>`).join('')}</div>`;
const card=(title,body,cls='')=>`<section class="card ${cls}"><h3>${title}</h3>${body}</section>`;
const info=(s,w=false)=>`<div class="call ${w?'warn':''}">${s}</div>`;
const bar=(label,value,ratio)=>`<div class="line"><span>${label}</span><b>${value}</b></div><div class="bar"><i style="width:${Math.min(100,Math.abs(ratio)*100)}%;${ratio<0?'background:#ba563e':''}"></i></div>`;
const table=(cols,rows,cls='')=>`<div class="scroll" tabindex="0"><table class="${cls}"><thead><tr>${cols.map(h=>`<th scope="col">${h}</th>`).join('')}</tr></thead><tbody>${rows.map(r=>`<tr>${r.map(x=>`<td>${x}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
const heading=(k,h,p)=>`<div class="kicker">${k}</div><h1>${h}</h1><p class="lead">${p}</p>`;
const sim=()=>t('Mô phỏng độc lập · Không phải dự báo VIB','Synthetic portfolio · Not a VIB forecast');
const detail=(a,b)=>`<details><summary>${a}</summary>${b}</details>`;
const idmap=period=>Object.fromEntries(L[period].map(x=>[x.facility_id,x]));
const book={before:idmap('before'),after:idmap('after')};
const action=(k,s)=>`<button data-action="${k}">${s}</button>`;
function download(rows,name){
 if(!rows.length)return;
 const clean=v=>'"'+String(v??'').replaceAll('"','""')+'"';
 const csv=[Object.keys(rows[0]),...rows.map(r=>Object.values(r))].map(r=>r.map(clean).join(',')).join('\r\n');
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['\ufeff'+csv],{type:'text/csv;charset=utf-8'}));a.download=name+'.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1500);
}
function plot(choice){
 const target=100*P.limits.car,series=[choice.years,choice.funded].map(rows=>[+P.opening.car_pct,...rows.map(r=>+r.car_pct)]);
 const vals=[...series.flat(),target],lo=Math.min(...vals),hi=Math.max(...vals),x=i=>42+143*i,y=n=>170-123*(n-lo)/(hi-lo);
 const line=(a,color)=>`<polyline fill="none" stroke="${color}" stroke-width="3" points="${a.map((n,i)=>`${x(i)},${y(n)}`).join(' ')}"/>${a.map((n,i)=>`<circle cx="${x(i)}" cy="${y(n)}" r="5" stroke="#103e39" stroke-width="2" fill="${color}"/>`).join('')}`;
 return `<svg class="plot" viewBox="0 0 516 221" role="img" aria-label="CAR ${series[0].map(pct).join(' · ')}">${[47,88,129,170].map(a=>`<path d="M14 ${a} H502" stroke="#ffffff20"/>`).join('')}<path d="M14 ${y(target)} H502" stroke="#ffbc80" stroke-width="2" stroke-dasharray="6 5"/>${+choice.equity_vnd?line(series[1],'#94c8ff'):''}${line(series[0],'#d6f6b6')}${series[0].map((n,i)=>`<g text-anchor="middle" fill="white" font-size="15"><text x="${x(i)}" y="${y(n)+(n<target&&target-n<(hi-lo)*.22?21:-13)}" font-weight="600">${pct(n)}</text><text x="${x(i)}" y="211" fill="#d1e3df">${i?year(i):t('Ban đầu','Start')}</text></g>`).join('')}</svg><div class="legend"><span>${t('Không tăng vốn','No injection')}</span>${+choice.equity_vnd?`<span>+${bn(choice.equity_vnd)} ${unit()}</span>`:''}<span>${t('Mục tiêu','Target')} ${pct(target)}</span></div>`;
}
function home(){
 const a=P.choices.adverse[15];
 return `<div class="hero"><div>${heading('Basel III · Credit RWA & Capital Planning',t('CAR thay đổi qua từng năm ra sao?','How does CAR evolve year by year?'),t('Theo dõi đường đi của CAR nếu dư nợ tăng 15% mỗi năm mà không tăng vốn. Bạn có thể điều chỉnh tăng trưởng và kịch bản để xác định năm đầu tiên cần can thiệp.','Track CAR with 15% annual lending growth and no capital injection. Vary growth and stress assumptions to locate the first year that requires action.'))}
 <div class="actions">${link('#plan',t('Thử kịch bản →','Compare plans →'),'btn primary')}${link('#banks',t('Đối soát dữ liệu VIB','Review VIB data'))}</div></div>
 <section class="card dark"><div class="kicker">${sim()}</div><div class="line"><h2>${t('Tỷ lệ an toàn vốn','Capital adequacy ratio')}</h2><small>2026 – 2029</small></div>${plot(a)}</section></div>
 ${stats([[t('Khoản vay giả lập','Synthetic facilities'),fmt(S.after.facilities,0),'30/09/2026'],[t('RWA khách hàng','Customer RWA'),bn(S.after.customer_rwa),unit()],[t('CAR năm thứ hai','Year two CAR'),pct(a.years[1].car_pct),t('Bất lợi · trước tăng vốn','Adverse · before injection')],[t('Vốn cần thêm','Capital needed'),bn(a.equity_vnd),unit()]])}
 <div class="line" style="margin-top:36px"><h2>${t('Kiểm tra từng kết luận','Explore the evidence')}</h2>${link('Executive-Summary.pdf',t('Bản tóm tắt · PDF ↗','Decision brief · PDF ↗'),'')}</div>
 <div class="tiles">${Object.entries(labels()).filter(([k])=>!['home','studies','report'].includes(k)).map(([k,v],i)=>`<a class="tile" href="#${k}"><h3>${v}</h3><p>${[
 t('Tính lại CAR từ công bố VIB và so sánh bốn ngân hàng.','Reconcile VIB disclosures and compare four banks.'),
 t('Từ cam kết ngoại bảng và dự phòng đến RWA của S001.','Trace S001 from commitments and provisions to credit RWA.'),
 t('Khoản vay nào làm RWA tăng mạnh nhất giữa hai kỳ?','Identify the facilities driving the largest changes.'),
 t('So sánh tăng vốn và giảm tăng trưởng qua ba năm.','Compare an equity injection with slower growth.'),
 t('Tìm điểm vi phạm khi nợ xấu tăng hoặc giá nhà giảm.','Find the first breach under credit and housing stress.'),
 t('Tải Excel, bộ dữ liệu mẫu, quy tắc và báo cáo kiểm tra.','Download workbooks, data, rules and test reports.')][i]}</p><b>${t('Mở','Explore')} →</b></a>`).join('')}</div>
 <p>${t('Dữ liệu công bố và danh mục giả lập được xử lý riêng. Mô hình chỉ bao phủ một số quy tắc của TT14.','Public disclosures and simulated loans are separate. Only selected TT14 rules are modelled.')}</p>`;
}


function whatIf(){
 const r=book[state.period][state.id]||book.after[state.id]||book.before[state.id];
 const n=+$('#undrawn').value,prov=+$('#provision').value;
 const app=r.appraisal?+$('#appraisal').value:0;
 const fields=Array.from(document.querySelectorAll('#experiment input'));
 if(fields.some(e=>!e.checkValidity()||!Number.isSafeInteger(+e.value)))return $('#result').textContent=t('Dùng số nguyên VND trong phạm vi.','Use whole VND within bounds.');
 const gross=+r.principal + +r.accrued + n*r.ccf_pct/100;
 let weight=+r.rw_pct,ltv='';
 if(app){
  const ratio=(+r.principal+n)*100/app;
  const h=[40,60,80,90,100].filter(v=>ratio>=v).length;
  weight=app<gross?100:(r.repayment_source==='from_property'?[30,40,50,70,80,100]:[25,30,40,50,60,80])[h];
  ltv='LTV '+pct(ratio)+' · ';
 }
 const rwa=Math.max(0,gross-prov)*weight/100;
 $('#result').textContent=ltv+'RW '+weight+'% · RWA '+mil(rwa)+' · Δ '+mil(rwa-r.customer_rwa)+' '+t('triệu đồng','VND m');
}
function experiment(r){
 const input=(id,name,v,lock=false,min=0)=>`<label>${name}<input id="${id}" type="number" min="${min}" max="100000000000000" required step="1" value="${v}" ${lock?'readonly':''}></label>`;
 return detail(t('Thử đổi thông số · VND','Try different inputs · VND'),`<div id="experiment" class="controls">${input('undrawn',t('Cam kết','Undrawn'),r.undrawn,!+r.ccf_pct||r.segment==='retail')}${input('provision',t('Dự phòng','Provision'),r.specific_provision)}${r.appraisal?input('appraisal',t('Định giá','Appraisal'),r.appraisal,false,1):''}</div>
 <output id="result" class="line" aria-live="polite">RWA ${mil(r.customer_rwa)} ${t('triệu đồng','VND m')}</output><p class="note">${t('Ước tính riêng khoản này, giữ nguyên nhóm và loại cam kết. Không thay đổi danh mục hay kế hoạch.','Single-loan estimate with fixed class and commitment type. Does not update the portfolio or plan.')}</p>`);
}

function loanDetail(id){
 const old=book.before[id],cur=book.after[id],r=book[state.period][id]||cur||old;
 if(!r)return '';
 const code=n=>String(n||'—');
 const value=(key,f=mil)=>[old,cur].map(a=>a&&a[key]!==''?f(a[key]):'—');
 const item=(a,k,f)=>[a,...value(k,f)];
 return `<div class="line"><h2>${id}</h2><small>${r.obligor_id} · ${segs()[r.segment]}</small></div>
 ${table([t('Triệu đồng','VND m'),'30/06','30/09'],[
 item(t('Gốc','Principal'),'principal'),item(t('Lãi, phí','Accrued'),'accrued'),item(t('Cam kết','Undrawn'),'undrawn'),
 item('CCF','ccf_pct',pct),item(t('Giá trị E','Gross E'),'gross_e'),item(t('Dự phòng','Provision'),'specific_provision'),item(t('Sau dự phòng','Net exposure'),'net_e'),
 ...(r.segment==='residential'?[item(t('Định giá','Appraisal'),'appraisal'),item('LTV','ltv_pct',pct),item(t('Trả nợ từ nhà','Property income'),'repayment_source',s=>s==='from_property'?t('Có','Yes'):t('Không','No'))]:[]),
 ...(r.segment==='corporate'?['revenue','assets','borrowings','equity'].map((k,i)=>item([t('Doanh thu','Revenue'),t('Tài sản','Assets'),t('Tổng vay','Borrowings'),t('Vốn CSH','Equity')][i],k)):[]),
 item(t('Trọng số','Weight'),'rw_pct',pct),item('RWA','customer_rwa')])}
 <b>${r===cur?'30/09':'30/06'} · ${t('Cách tính','Calculation')}</b>
 <div class="code">E = ${mil(r.principal)} + ${mil(r.accrued)} + ${mil(r.undrawn)} × ${r.ccf_pct}%<br>RWA = max(0, ${mil(r.gross_e)} − ${mil(r.specific_provision)}) × ${r.rw_pct}% = <b>${mil(r.customer_rwa)}</b></div>
 <small>${r.commitment} · TT14 ${t('Điều','Art.')} ${code(r.ccf_citation)} / ${r.weight_rule||r.rw_citation}</small>
 <p>${({sme:t('SME đã được phân loại trước.','SME classification is an input.'),retail:t('Kiểm tra tổng dư nợ danh nghĩa theo khách hàng trước CCF.','Retail limits use pre-CCF balances by borrower.'),corporate:t('Tra ma trận doanh thu và tỷ lệ tổng vay trên tài sản.','Use the revenue and borrowings-to-assets matrix.'),residential:t('LTV dùng gốc và cam kết danh nghĩa chia giá định giá.','LTV uses principal and nominal commitments divided by appraisal.')})[r.segment]}</p>${experiment(r)}${link('#proof',t('Tra quy tắc →','Inspect rules →'),'')}`;
}
function loanRows(){
 const s=state;
 return L[s.period].filter(r=>(s.seg==='all'||r.segment===s.seg)&&[r.facility_id,r.obligor_id].some(x=>x.toLowerCase().includes(s.q.toLowerCase()))).sort((a,b)=>((+a[s.sort])-(+b[s.sort]))*(s.dir==='asc'?1:-1));
}
function loanPanel(){
 const rows=loanRows(),n=rows.length,start=state.page*10,tot=k=>rows.reduce((a,r)=>a+Number(r[k]),0);
 if(!n)return info(t('Không tìm thấy khoản vay. Hãy đổi mã hoặc bộ lọc.','No loans found. Change the ID or filter.'));
 if(!rows.some(x=>x.facility_id===state.id))state.id=rows[start].facility_id;
 const total=tot('net_e'),rwa=tot('customer_rwa');
 return stats([[t('Số khoản','Facilities'),fmt(n,0)],[t('Giá trị trước dự phòng','Gross exposure'),bn(tot('gross_e')),unit()],['RWA',bn(rwa),unit()],['RWA / Net E',total?pct(100*rwa/total):'—']])+
 `<div class="split">${card(t('Danh mục · triệu đồng','Portfolio · VND m'),table(['ID','E','LTV','RW','RWA'],rows.slice(start,start+10).map(r=>[jump(r.facility_id),mil(r.gross_e),r.ltv_pct?pct(r.ltv_pct):t('Không áp dụng','N/A'),r.rw_pct+'%',mil(r.customer_rwa)]))+
 `<div class="line">${start?action('prev','← '+t('Trước','Previous')):''}${start+1}–${Math.min(start+10,n)} / ${n}${start+10<n?action('next',t('Sau','Next')+' →'):''}${action('csv',t('Tải bộ lọc CSV','Filtered CSV'))}</div>`)}
 <section id="loan-detail" class="card">${loanDetail(state.id)}</section></div>
 <div class="grid">${card(t('RWA theo phân khúc','RWA by segment'),'<p>'+unit()+'</p>'+Object.entries(segs()).slice(1).map(([k,v])=>{const a=rows.filter(r=>r.segment===k),sum=a.reduce((s,r)=>s+Number(r.customer_rwa),0);return bar(v,bn(sum),sum/(rwa||1))}).join(''))}
 ${card(t('Tập trung RWA','RWA concentration'),'<p>'+t('Tỷ trọng trong kết quả đã lọc.','Share of filtered RWA.')+'</p>'+[1,5,10,25].map(k=>{const share=rows.map(r=>+r.customer_rwa).sort((a,b)=>b-a).slice(0,k).reduce((a,b)=>a+b,0)/(rwa||1);return bar('Top '+k,pct(share*100),share)}).join(''))}</div>`;
}
function loans(){
 return heading(sim(),t('Tra cứu khoản vay','Facility explorer'),t('Tìm mã khoản hoặc khách hàng. Chọn một dòng để xem cả hai kỳ.','Search by loan or borrower. Select a facility to compare both dates.'))+
 `<div class="controls"><label>${t('Tìm mã','Search ID')}<input type="search" id="query" maxlength="64" placeholder="S001"></label>
 ${select('period',t('Kỳ','Snapshot'),{before:'30/06/2026',after:'30/09/2026'})}${select('seg',t('Phân khúc','Segment'),segs())}
 ${select('sort',t('Sắp xếp','Sort'),{customer_rwa:'RWA',gross_e:'Gross E',ltv_pct:'LTV',rw_pct:'RW'})}
 ${select('dir',t('Thứ tự','Order'),{desc:t('Giảm dần','Descending'),asc:t('Tăng dần','Ascending')})}
 ${action('clear',t('Đặt lại','Reset'))}</div><div id="panel">${loanPanel()}</div>`;
}
function moves(){
 const {effect,moveSeg,sign}=state;
 return L.moves.filter(r=>(moveSeg==='all'||(r.segment_after||r.segment_before)===moveSeg)&&(sign==='abs'?+r[effect]!==0:sign==='up'?+r[effect]>0:+r[effect]<0)).sort((a,b)=>Math.abs(+b[effect])-Math.abs(+a[effect]));
}
function bridge(){
 const {rwa_steps:r,car_bps:c}=S.bridge;
 const lab={change:t('Tổng thay đổi','Net movement'),entries:t('Khoản mới','Entries'),exits:t('Tất toán','Exits'),exposure_effect:t('Số dư','Exposure'),weight_effect:t('Trọng số','Weight')};
 const steps=Object.keys(lab).slice(1),rows=moves(),sum=rows.reduce((a,b)=>a+Number(b[state.effect]),0);
 let prev=+S.before.customer_rwa;
 const bars=[['start',0,prev],...steps.map(k=>{const a=prev;prev+=+r[k];return [k,a,prev]}),['end',0,prev]];
 const x=v=>158+(v-860e9)/60e9*395;
 return heading(sim(),t('RWA tăng từ đâu?','What changed credit RWA?'),t('Tháng 6 → tháng 9 năm 2026. Tính tác động số dư theo trọng số cũ, rồi đổi trọng số trên số dư mới.','June → September 2026. Apply the old weight to the exposure change, then reweight the closing exposure.'))+
 `<div class="split">${card(t('RWA khách hàng · tỷ đồng','Customer RWA · VND bn'),
 `<svg viewBox="0 0 666 284" role="img" aria-label="RWA bridge">${bars.map(([k,a,b],i)=>`<g transform="translate(0 ${14+i*42})" font-size="16" fill="#123839"><text y="20">${lab[k]|| (i?'30/09':'30/06')}</text><rect x="${a?x(Math.min(a,b)):158}" y="3" height="21" width="${a?Math.abs(x(b)-x(a)):x(b)-158}" fill="${!a?'#173f45':b>a?'#078274':'#c4623d'}"/><text x="660" text-anchor="end" y="20">${a&&b>a?'+':''}${bn(b-a)}</text>${i<5?`<path d="M${x(b)} 24 v21" stroke="#708e82" stroke-dasharray="3 2"/>`:''}</g>`).join('')}<text x="158" y="278" font-size="14">${t('Trục bắt đầu tại 860 tỷ','Axis starts at VND 860bn')}</text></svg><div class="actions">${steps.map(k=>`<button data-driver="${k}">${lab[k]}</button>`).join("")}</div>`)}
 ${card(t('Tác động đến CAR','CAR decomposition'),table([t('Yếu tố','Driver'),'bp'],[[t('Vốn tự có','Own funds'),fmt(c.capital)],['RWA',fmt(c.rwa)],[t('Tổng','Net'),fmt(c.total)]] )+info(t('Chênh lệch chưa giải thích','Unexplained residual')+' = '+fmt(+S.after.customer_rwa-prev,0)+' VND')+`<p>${t('RWA ngoài danh mục tăng thêm','Other RWA increased by')} ${bn(r.other_rwa)} ${unit()}. ${t('Đổi vốn trước, sau đó đổi mẫu số.','Change capital first, then the denominator.')}</p>`)}</div>
 <div class="controls">${select('moveSeg',t('Phân khúc','Segment'),segs())}${select('effect',t('Yếu tố','Driver'),lab)}${select('sign',t('Hướng','Direction'),{abs:t('Cả hai','Both'),up:t('Tăng','Increase'),down:t('Giảm','Decrease')})}${action('moveCsv','CSV ↓')}</div>`+
 card(`Top 10 · ${lab[state.effect]} · ${unit()}`,`<p>${t('Tổng bộ lọc','Filtered total')} · ${rows.length} ${t('khoản','loans')} · ${bn(sum)} ${unit()}</p>`+table(['ID',t('Nhóm','Segment'),'30/06','30/09',...steps.map(k=>lab[k]),'Δ RWA'],rows.slice(0,10).map(r=>[jump(r.facility_id),segs()[r.segment_after||r.segment_before],...[r.before,r.after,...steps.map(k=>r[k]),r.change].map(v=>fmt(v/1e9,4))]))+`<small>${t('Chọn mã để xem nguyên nhân. Số liệu đối chiếu trước làm tròn.','Open the ID for both snapshots. Reconciliation precedes rounding.')}</small>`);
}

const gridOptions=arr=>Object.fromEntries(arr.map(x=>[x,x+'%']));
const rates=()=>[t('Nợ xấu phát sinh','New NPL'),t('Phục hồi','Cure'),t('Xóa nợ','Write-off'),t('Bao phủ nợ xấu','Coverage'),t('Biên trước dự phòng','Pre-provision margin'),t('Tỷ lệ cổ tức','Payout')];
function ledger(rows){
 return table([t('Năm','Year'),...names,...names.map(n=>'Δ '+n+' (bp)'),...names.map(n=>'Δ '+n+' ('+unit()+')')],rows.map(r=>[r.year,...keys.map(k=>pct(r[k+'_pct'])),...keys.map(k=>fmt((r[k+'_pct']-P.limits[k]*100)*100,1)),...keys.map(k=>bn(r[k+'_buffer_vnd']))]));
}
function plan(){
 const g=state.growth,series=P.choices[state.scenario],a=series[g],best=a.maximum_growth_pct,b=series[best],params=P.assumptions.scenarios[state.scenario];
 return heading(sim(),t('Tăng vốn hay giảm tăng trưởng?','Raise equity or slow growth?'),t('So sánh ba năm theo cùng giả định. Khoảng dư âm báo hiệu vi phạm.','Compare three years under the same assumptions. Negative headroom signals a breach.'))+
 `<div class="controls">${select('scenario',t('Kịch bản','Scenario'),scen())}${select('growth',t('Tăng dư nợ mỗi năm','Annual loan growth'),gridOptions(Object.keys(series)))}${action('pathCsv',t('Tải đối chiếu CSV','Download comparison'))}${link('assumptions.json',t('Giả định ↓','Assumptions ↓'))}</div>
 <div class="grid"><div class="card dark"><div class="kicker">${scen()[state.scenario]} · ${g}%</div><h2>${t('CAR trong ba năm','Three-year CAR')}</h2>${plot(a)}</div>
 ${card(t('Ràng buộc vốn','Capital constraints'),table([t('Ngưỡng','Threshold'),t('Mục tiêu','Target'),t('Thấp nhất','Minimum')],keys.map((k,i)=>[names[i],pct(P.limits[k]*100),pct(Math.min(...a.years.map(r=>+r[k+'_pct'])))]))+
 info(a.first_breach?t(`Tỷ lệ vốn lần đầu dưới ngưỡng ở năm ${a.first_breach}. ${a.binding_ratio.toUpperCase()} năm ${a.binding_year} quyết định số vốn bổ sung.`,`Capital first falls below target in year ${a.first_breach}. Year ${a.binding_year} ${a.binding_ratio.toUpperCase()} determines the required injection.`):t('Đạt cả ba ngưỡng trong ba năm.','All three limits met for three years.'),!!a.first_breach)+`<small>${t('Giả định năm thứ tư của lộ trình CCB. CAR 11,5% là mục tiêu nội bộ giả lập.','Year four CCB assumed. 11.5% is a simulated internal CAR target.')}</small>`)}</div>
 <div class="grid">${card(t('A · Giữ tăng trưởng','A · Maintain growth'),`<h2>${g}% &nbsp; / &nbsp; +${bn(a.equity_vnd)} ${unit()}</h2><p>${t('Bổ sung vốn chủ trước năm đầu, không giả định thu nhập từ vốn mới.','Inject equity upfront with no extra earnings on new funds.')}</p>`)}
 ${card(t('B · Không tăng vốn','B · No equity issue'),`<h2>${b?best+'%':t('Không khả thi','No feasible rate')}</h2><p>${t('Tăng trưởng cao nhất đạt trên lưới 0–30%, bước 1 điểm %.','Highest feasible rate tested from 0 to 30% in one-point steps.')}</p>`)}</div>
 <div class="card"><h2>${t('Tỷ lệ và khoảng dư','Ratios and headroom')}</h2>
 <p>${t('Trước tăng vốn','Without equity')} · ${g}%</p>${ledger(a.years)}
 ${detail('A · '+t('Sau tăng vốn','With equity'),ledger(a.funded))}
 ${b?detail('B · '+best+'%',ledger(b.years)):''}
 ${detail(t('Giả định chuyển kỳ','Annual assumptions'),table(['%',1,2,3],['new_npl_pct','cure_pct','writeoff_pct','npl_coverage_pct','pre_provision_margin_pct','dividend_payout_pct'].map((k,i)=>[rates()[i],...params[k].map(pct)])))}
 ${detail(t('Dòng vốn và dự phòng','Capital and provisions'),table([unit(),1,2,3],['opening_drawn','originations','closing_drawn','new_npl','closing_npl','closing_provision','ppop','provision_expense','profit_after_tax','retained_earnings','car_capital','total_rwa'].map(k=>[k,...a.years.map(r=>bn(r[k+'_vnd']))])))}
 <div class="actions">${link('#stress',t('C · Đổi cơ cấu →','C · Change mix →'))}${link('capital-plan.csv','CSV · '+t('Toàn bộ','Full ledger'))}</div></div>`;
}
const growths=Object.keys(X.breaks);
function stress(){
 const g=state.stress,point=X.grid.find(x=>x.growth==g&&x.new_npl_pct==state.shock),bound=X.breaks[g];
 const mixes=X.mixes.filter(x=>x.growth==g&&x.haircut==state.haircut);
 const mixNames={balanced:t('Cân bằng','Balanced'),sme_led:t('Ưu tiên SME','SME-led'),mortgage_led:t('Ưu tiên nhà ở','Housing-led')};
 return heading(sim(),t('Khi nào không còn đủ vốn?','Where does capital run short?'),t('Tăng tỷ lệ phát sinh nợ xấu mỗi năm trên dư nợ đang trả đúng hạn. Các giả định khác giữ ở kịch bản cơ sở.','Vary the annual inflow into non-performing loans on opening performing balances. All other inputs follow the base case.'))+
 `<div class="controls">${select('stress',t('Tăng dư nợ','Loan growth'),gridOptions(growths))}${link('reverse.csv','CSV ↓')}</div>
 <div class="card"><h3>${t('Hàng là tăng trưởng dư nợ, cột là tỷ lệ nợ xấu phát sinh','Rows show loan growth, columns show annual new NPL rates')}</h3>
 <p>${t('Chọn ô để xem năm đầu vi phạm và mức vốn cần thêm. ✓ đạt cả ba năm.','Choose a cell to inspect the first breach year and funding gap. ✓ means all three years pass.')}</p>
 ${table(['% ↓ / →',...Array.from({length:11},(_,i)=>i+'%')],growths.map(v=>[v+'%',...X.grid.filter(x=>x.growth==v).map(x=>`<button class="${x.first_breach?'y'+x.first_breach:'pass'}" aria-label="${t('Tăng','Growth')} ${v}%, NPL ${x.new_npl_pct}% · ${x.first_breach?year(x.first_breach):'OK'}" data-cell="${v}-${x.new_npl_pct}" aria-pressed="${x===point}">${x.first_breach?year(x.first_breach):'✓'}</button>`)]),'heat')}
 ${info(bound.first_fail?t(`Tăng ${g}% · ${bound.last_pass?bound.last_pass.new_npl_pct+'% vẫn đạt. ':''}${bound.first_fail.new_npl_pct}% là mức phát sinh nợ xấu đầu tiên khiến tỷ lệ vốn dưới ngưỡng.`,`Growth ${g}% · ${bound.last_pass?bound.last_pass.new_npl_pct+'% still passes. ':''}${bound.first_fail.new_npl_pct}% is the first NPL inflow that puts capital below target.`):t('Chưa vi phạm trên lưới đã thử.','No breach on this grid.'))}
 ${stats([[t('Phát sinh','Inflow'),point.new_npl_pct+'%',t('Mỗi năm','Each year')],[t('Dưới ngưỡng vốn','Below capital target'),point.first_breach?year(point.first_breach):t('Không','Never'),point.ratios.toUpperCase()],[t('CAR thấp nhất','Minimum CAR'),pct(point.min_car)],[t('Vốn cần thêm','Equity needed'),bn(point.capital),unit()]])}
 <small>${t('Quét toàn bộ lưới, bước 1 điểm %. Không nội suy. Tỷ lệ phát sinh khác tỷ lệ nợ xấu cuối kỳ.','Full grid scan in one-point increments without interpolation. Inflow is different from closing NPL stock.')}</small></div>
 <section class="card block"><h2>${t('C · So sánh cơ cấu giải ngân','C · Compare origination mixes')}</h2>
 <p>${t('Phân tích riêng theo kịch bản bất lợi. Giá nhà được điều chỉnh một lần trên định giá gốc của từng khoản đang hoạt động. Không cộng cú sốc vào nợ xấu lần nữa.','Separate adverse scenario. Revalue each performing mortgage once against its original appraisal. No extra haircut on non-performing balances.')}</p>
 <div class="controls">${select('haircut',t('Mức giảm giá nhà','House price fall'),gridOptions([0,20]))}<b>${t('Tăng trưởng','Growth')} ${g}%</b>${link('mix.csv','CSV ↓')}</div>
 ${table([t('Cơ cấu','Mix'),'SME / Retail / Home %','CAR 1','CAR 2','CAR 3',t('Vốn thêm','Equity')+' · '+unit()],Object.keys(mixNames).map(k=>{const xs=mixes.filter(x=>x.mix===k);return [mixNames[k],S.mix_pct_sme_retail_mortgage[k].join(' / '),...[0,1,2].map(i=>xs[i]?pct(xs[i].car_pct):'—'),bn(xs[0].capital)]}))}
 <small>${t('Chỉ so sánh yêu cầu vốn. Chưa đánh giá lợi nhuận, nhu cầu tín dụng hay rủi ro tập trung.','Compares capital needs only. Profitability, demand and concentration risk are outside scope.')}</small></section>`;
}

const ref=r=>link(r.source_url+'#page='+parseInt(r.source_pdf_pages),'PDF '+r.source_pdf_pages+' ↗','');
const filtered=()=>B.filter(r=>(state.bank==='all'||r.bank===state.bank)&&r.scope===state.scope&&(state.time==='all'||(state.time==='annual'?r.period.endsWith('12-31')&&r.period<'2026':r.period.startsWith('2026')))).sort((a,b)=>b.period.localeCompare(a.period)||a.bank.localeCompare(b.bank));

function banks(){
 const sample=B.find(x=>x.bank==='VIB'&&x.period==='2021-12-31'&&x.scope==='separate'),rows=filtered();
 const banks=['VIB','Techcombank','VPBank','VietinBank'];
 return heading(t('Dữ liệu công bố · Không dùng số giả lập','Public disclosures · No simulated figures'),t('VIB công bố CAR 11,70%. Đối chiếu thế nào?','How does VIB’s reported 11.70% reconcile?'),t('VIB riêng lẻ · 31/12/2021 · TT41. Cùng vốn tự có nhưng hai cách xác định mẫu số cho hai kết quả khác nhau.','VIB standalone · 31 Dec 2021 · TT41. The same capital divided by two different denominators produces two ratios.'))+
 `<div class="grid"><section class="card dark"><div class="kicker">${t('Tổng RWA công bố','Reported total RWA')}</div><h2>${pct(11.72)}</h2><p>${fmt(28934,0)} ÷ ${fmt(246795,0)} × 100</p>
 <div class="kicker">${t('Cộng lại từ cấu phần','Rebuilt from components')}</div><h2>${pct(11.70)}</h2><p>${fmt(28934,0)} ÷ ${fmt(247283,0)} × 100</p><a style="color:#d6f6b6" href="${sample.source_url}#page=5">${t('Xem báo cáo gốc trang 5–6','Source report, pages 5–6')} ↗</a></section>
 ${card(t('Kiểm tra mẫu số','Denominator check')+' · '+unit(),table([t('Cấu phần','Component'),unit()],[[t('Tín dụng','Credit'),fmt(221359,0)],[t('Đối tác','Counterparty'),574],[t('Hoạt động và thị trường','Operational and market'),fmt(12.5,1)+' × ('+fmt(2003,0)+' + 25)'],[t('Tổng tính lại','Reconstructed total'),fmt(247283,0)],[t('Công bố trừ tính lại','Reported less reconstructed'),'−488']]))}</div>
 ${info(t('Đối soát số liệu công bố. CAR tính từ các cấu phần khớp với CAR công bố sau khi làm tròn. Chênh lệch 488 tỷ vượt dung sai kiểm tra 14 tỷ của dự án. Giữ nguyên số gốc, chưa xác định nguyên nhân.','Disclosure reconciliation. The reconstructed denominator matches reported CAR after rounding. The VND 488bn gap exceeds the project tolerance of VND 14bn. Source figures are preserved. The cause remains unresolved.'),true)}
 <section class="card block"><h2>${t('So sánh bốn ngân hàng giai đoạn 2021–2025','Four banks over five year-ends')}</h2><p>${t('40 quan sát cuối năm 2021–2025 gồm hai phạm vi. Tổng 70 khi tính thêm các kỳ khác. Đổi bộ lọc cho các bảng bên dưới.','40 year-end observations in 2021–25 across two scopes, 70 including other dates. Filters apply to tables below.')}</p>
 <div class="controls">${select('scope',t('Phạm vi','Scope'),{separate:t('Riêng lẻ','Standalone'),consolidated:t('Hợp nhất','Consolidated')})}</div>
 ${table(['CAR · TT41',2021,2022,2023,2024,2025],banks.map(b=>[b,...[2021,2022,2023,2024,2025].map(y=>pct(B.find(r=>r.bank===b&&r.period===y+'-12-31'&&r.scope===state.scope).published_car_pct))]))}
 <div class="controls">${select('bank',t('Ngân hàng','Bank'),{all:t('Tất cả','All'),...Object.fromEntries(banks.map(b=>[b,b]))})}${select('time',t('Kỳ','Period'),{annual:t('Cuối năm 2021–25','Year-ends 2021–25'),recent:'2026',all:t('Mọi kỳ','All dates')})}${action('bankCsv','CSV ↓')}</div>
 ${table([t('Kỳ','Period'),t('Nguồn','Source'),t('Khung','Basis'),'CAR',t('Tái tính','Recalc.'),t('Vốn','Capital'),'RWA','Δ RWA',t('Dung sai','Tolerance'),t('Kiểm tra','Check')],rows.map(r=>[r.bank+' · '+r.period,ref(r),r.framework,pct(r.published_car_pct),r.recalculated_car_pct?pct(r.recalculated_car_pct):'—',fmt(r.own_funds_vnd_bn,2),fmt(r.total_rwa_vnd_bn,2)+(r.rwa_total_kind==='derived'?'*':''),fmt(r.rwa_component_gap_vnd_bn,4),r.rwa_total_kind==='derived'||!r.rwa_component_gap_vnd_bn?'—':fmt(r.bank==='VPBank'?2:r.source_unit.includes('triệu')?.014:14,3),({matched:t('Khớp','Matched'),matched_derived:t('Tái lập','Derived'),ratio_only:t('Chỉ có tỷ lệ','Ratio only'),matched_component_gap:t('Lệch RWA','RWA gap'),car_mismatch_component_gap:t('Chênh lệch công bố','Disclosure gap')})[r.check]]))}
 <p class="note">${t('Đơn vị tỷ đồng. Δ RWA = tổng công bố trừ tổng cấu phần. * Suy ra từ cấu phần. Dấu — là thiếu dữ liệu. Không nối hai khung báo cáo thành cùng chuỗi.','VND bn. Δ RWA = published total less components. * Derived total. Dashes indicate missing inputs. Treat TT41 and TT14 separately.')}</p>
 ${link('research.html#phan-tich',t('Phân rã CAR và trường hợp Techcombank →','CAR attribution & Techcombank case (VI) →'),'')}</section>`;
}
function proof(){
 const files=[
 ['Executive-Summary.pdf',t('Đề xuất vốn','Decision brief')],['RWA-Calculation.xlsx',t('Tính RWA và đối chiếu','RWA & bridge')],['Capital-Planning.xlsx',t('So sánh vốn','Capital comparison')],['Data-Quality.xlsx',t('Kiểm soát dữ liệu','Data quality')],['Regulatory-Mapping.xlsx',t('Đối chiếu quy tắc','Rules register')],['Validation-Report.pdf',t('Kết quả kiểm tra','Validation findings')],['Technical-Documentation.pdf',t('Phương pháp','Methodology')],['snapshot-after.csv',t('Dữ liệu mẫu kỳ cuối','Sample closing book')],['snapshot-before.csv',t('Dữ liệu mẫu kỳ đầu','Sample opening book')],['movement-by-facility.csv',t('Biến động từng khoản','Facility changes')],['annual-bank-disclosures.csv',t('Công bố cuối năm','Year-end panel')],['bank-disclosures.csv',t('Mọi kỳ báo cáo','Full bank dataset')]];
 return heading(t('Hồ sơ kiểm chứng','Evidence library'),t('Từ dữ liệu đến kết quả','From inputs to decisions'),t('Dữ liệu khoản vay là giả lập. Chỉ kiểm tra tệp riêng bằng Python trên máy cá nhân. Không nhập dữ liệu khách hàng lên website.','Loans are synthetic. Validate private inputs locally with Python only. Never upload customer information.'))+
 `<div class="tiles">${files.map(([f,title])=>`<a class="tile" href="${f}" download><small>${f.split('.').pop().toUpperCase()}</small><h3>${title} ↓</h3><small>${f}</small></a>`).join('')}</div>
 <section class="card"><h2>${t('Đối chiếu đầu vào','Input reconciliation')}</h2>${table([t('Kỳ','Date'),t('Số dòng','Records'),t('Đã đọc','Parsed'),unit()],Object.entries(BASEL.audit).map(([k,v])=>[k==='after'?'30/09/2026':'30/06/2026',v.read,v.parsed,bn(v.principal)]))}
 ${info(t('Kiểm tra dữ liệu đầu vào đạt yêu cầu. Hệ thống phát hiện đủ 12 lỗi được tạo có chủ đích trong bộ mẫu riêng. Các dòng này không tham gia tính vốn.','Input checks worked as intended. A separate test file triggered 12 expected exceptions. These rows are excluded from capital calculations.'))}
 ${detail(t('Mở danh sách lỗi mẫu','Review example issues'),table(['ID',t('Kỳ','Period'),t('Dòng','Line'),t('Trường','Field'),t('Mã','Code'),t('Khắc phục','Action')],Q.map(x=>[x.facility_id,x.period,x.line,x.field,x.code,x.action])))}
 <div class="controls">${link('examples/bad-before.csv',t('Mẫu có lỗi A ↓','Invalid sample A ↓'))}${link('examples/bad-after.csv',t('Mẫu có lỗi B ↓','Invalid sample B ↓'))}${link('examples/exceptions.csv',t('12 lỗi mẫu ↓','12 test exceptions ↓'))}${link('examples/before.csv','Clean A ↓')}${link('examples/after.csv','Clean B ↓')}</div>
 <div class="code">python -m basel --before examples/before.csv --after examples/after.csv --assumptions data/planning-scenarios.json --capital data/capital.json --out out/local</div>
 ${link('https://github.com/susayold/basel-iii/blob/main/docs/v2.md',t('Hướng dẫn và từ điển dữ liệu ↗','Guide and data dictionary ↗'),'')}</section>
 <section class="card block"><h2>${t('Phạm vi và kiểm thử TT14','TT14 scope and tests')}</h2><p>${t('Đối chiếu một phần với văn bản ban hành 30/06/2025. Không xác nhận tuân thủ toàn bộ. Vốn và rủi ro ngoài danh mục là đầu vào.','Selected provisions checked against the 30 June 2025 text. This is not a compliance certification. Capital and other risks are external inputs.')}</p>
 ${table(['ID',t('Điều','Article'),t('Hàm','Function'),t('Trạng thái','Status'),t('Kiểm thử','Test')],R.map(r=>[r.rule_id,link(r.source,r.article+' ↗',''),r.function,r.status,r.test]))}
 <div class="actions">${link('rules.csv','CSV ↓')}${link('https://github.com/susayold/basel-iii/actions','GitHub Actions ↗')}${link('https://github.com/susayold/basel-iii/tree/main/tests',t('Mã kiểm thử ↗','Tests ↗'))}</div></section>`;
}
const views={home,banks,loans,bridge,plan,stress,proof,studies:capitalStudies,report:reportShell};
function current(){const k=location.hash.slice(1);return Object.hasOwn(views,k)?k:'home'}
function render(focus){
 const k=current();document.documentElement.lang=en?'en':'vi';
 $('nav').innerHTML=Object.entries(labels()).map(([id,name])=>`<a href="#${id}" ${id===k?'aria-current="page"':''}>${name}</a>`).join('');
 $('#lang').innerText=en?'VI':'EN';
 $('#build').textContent='V2 · '+stamp;
 main.innerHTML=(k==="home"?businessCover(en):"")+views[k]()+(k==='home'?chapterLinks():'');if(k==='report')mountCreditStudy();if(k==='home'){const heading=main.querySelector('.hero h1');if(heading)heading.outerHTML='<h2>'+heading.innerHTML+'</h2>'}
 if($('#query'))$('#query').value=state.q;
 if(k==='stress'){
   const box=$('.heat').parentElement,cell=$('.heat [aria-pressed=true]');
   box.scrollLeft=cell.offsetLeft-box.offsetLeft-box.clientWidth/2;
 }
 if(focus)$(focus)?.focus({preventScroll:true});
}
main.addEventListener('input',e=>{
 if(e.target.closest('#experiment'))whatIf();
 if(e.target.id==='query'){
  state.q=e.target.value.trim();state.page=0;$('#panel').innerHTML=loanPanel();
 }
});
main.addEventListener('change',e=>{
 const k=e.target.dataset.set;if(!k)return;
 state[k]=e.target.value;state.page=0;render('#'+k);
});
main.addEventListener('click',e=>{
 const el=e.target.closest('button');if(!el)return;
 const {loan,cell,action:a}=el.dataset;
 if(el.dataset.driver){state.effect=el.dataset.driver;state.sign='abs';state.moveSeg='all';render('#effect');$('#effect').scrollIntoView({block:'center'});return}
 if(loan){
  state.id=loan;
  if(current()!=='loans'){
   Object.assign(state,{seg:'all',q:loan,page:0,period:book.after[loan]?'after':'before'});
   location.hash='loans';
  }else{
   $('#loan-detail').innerHTML=loanDetail(loan);
   if(innerWidth<=950)$('#loan-detail').scrollIntoView({block:'start'});
  }
 }else if(cell){
  [state.stress,state.shock]=cell.split('-');const scroll=$('.heat').parentElement.scrollLeft;
  render(`[data-cell="${cell}"]`);$('.heat').parentElement.scrollLeft=scroll;
 }else if(a==='csv')download(loanRows(),'loans-'+state.period);
 else if(a==='moveCsv')download(moves(),'movements');
 else if(a==='bankCsv')download(filtered(),'banks');
 else if(a==='pathCsv'){
  const all=P.choices[state.scenario],c=all[state.growth],b=all[c.maximum_growth_pct];
  download([c.years,c.funded,b?.years||[]].flatMap((rows,i)=>rows.map(r=>({option:['original','injection','max_growth'][i],...r}))),'alternatives');
 }else if(a==='clear'){
  Object.assign(state,{seg:'all',q:'',id:'S001',page:0,period:'after'});render('#query');
 }else if(a==='prev'||a==='next'){
  state.page+=a==='prev'?-1:1;state.id=loanRows()[10*state.page].facility_id;render(`[data-action="${a}"]`);
 }
});
$('#lang').onclick=()=>{en=!en;const url=new URL(location.href);url.searchParams.set('lang',en?'en':'vi');history.replaceState(null,'',url);render('#lang')};
if(['ke-hoach-von','du-lieu','phan-tich','mo-phong','thuc-hanh'].includes(location.hash.slice(1))) location.replace('research.html'+location.hash);
$('#skip').onclick=e=>{e.preventDefault();main.focus();main.scrollIntoView()};
window.onhashchange=()=>{render();main.focus({preventScroll:true});window.scrollTo(0,0)};
render();

function businessCover(eng){
 const tr=(a,b)=>eng?b:a,content=[
  "Vietnam   /   Kế hoạch vốn|Vietnam   /   Capital planning",
  "Tăng dư nợ 15% hay giữ vốn dự phòng?|Grow lending by 15% or preserve capital?",
  "Trong kịch bản bất lợi, ngân hàng giả lập không còn đạt mục tiêu CAR 11,5% từ năm thứ hai. Tôi so sánh hai lựa chọn trong kế hoạch ba năm, tăng vốn ngay hoặc hạ tăng trưởng xuống 11% mỗi năm.|Under stress, the simulated bank falls below its internal 11.5% CAR target in year two. I compared two three-year plans, raising capital upfront or slowing annual growth to 11%.",
  "So sánh phương án vốn|Compare capital plans",
  "plan",
  "RWA tín dụng · Kế hoạch ba năm · Kiểm tra sức chịu đựng|Credit RWA · Three-year planning · Stress testing",
  "Mô phỏng danh mục|Portfolio simulation",
  [
    "Danh mục|Portfolio",
    "Vốn tập trung ở đâu?|Where is capital tied up?",
    "Khối SME chiếm 487,30 trong 912,89 tỷ đồng RWA tín dụng khách hàng. Tôi tách ảnh hưởng của dư nợ, hệ số rủi ro và thay đổi danh mục.|SMEs account for VND 487.30bn of VND 912.89bn in customer credit RWA. I separated balance movements, changes in risk weights and portfolio turnover.",
    "Phân rã biến động|Explore the RWA bridge",
    "bridge"
  ],
  [
    "Sức chịu đựng|Stress",
    "Ranh giới giữa 11% và 12%|The step from 11% to 12%",
    "Trong kịch bản bất lợi, CAR cuối kỳ giảm từ 11,64% xuống 11,44% khi tăng trưởng thêm một điểm phần trăm. Tôi tìm điểm cần bổ sung vốn.|In the adverse plan, final CAR falls from 11.64% to 11.44% when growth increases by one percentage point. I located the point where fresh equity becomes necessary.",
    "Thử cú sốc|Apply a shock",
    "stress"
  ],
  [
    "Đối chiếu|Benchmark",
    "Đặt kết quả vào bối cảnh|Put the plan in context",
    "Tôi đối chiếu công bố hợp nhất cuối năm 2025 của bốn ngân hàng. Mục tiêu 11,5% chỉ là giả định nội bộ của danh mục mô phỏng.|I reconciled year-end 2025 consolidated figures from four banks. The 11.5% hurdle applies only to the simulated portfolio.",
    "Đọc công bố|Review disclosures",
    "banks"
  ]
]
 const get=x=>x.split('|')[eng?1:0]
 return `<section class="biz rwa"><div class="cover"><div class="copy"><div class="ey">${get(content[0])}</div>
 <h1 class="title">${get(content[1])}</h1><p>${get(content[2])}</p>
 <a class="go" href="#${content[4]}">${get(content[3])} <span>→</span></a></div>
 <div class="art"><div class="k">${tr('Kịch bản bất lợi','Adverse scenario')}<span>2026 – 2029</span></div>
<div class="big">${tr('8,70 tỷ ₫','VND 8.70bn')}</div><p>${tr('vốn cần bổ sung ngay nếu tăng dư nợ 15% mỗi năm.','in upfront equity for 15% annual loan growth.')}</p>
<svg viewBox="0 0 432 192" role="img" aria-label="CAR / Growth"><path d="M28 87H410" stroke="var(--lit)" stroke-dasharray="5 5"/><text x="410" y="79" text-anchor="end">${tr('Mục tiêu 11,5%','Target 11.5%')}</text>
<path d="M40 46L110 70L180 94L390 164" stroke="var(--soft)" fill="none" stroke-width="3"/>
${[[40,46,'10%','11.85%'],[110,70,'11%','11.64%'],[180,94,'12%','11.44%'],[390,164,'15%','10.86%']].map(([x,y,g,c])=>`<circle cx="${x}" cy="${y}" r="5" fill="${y>87?'var(--lit)':'var(--soft)'}"/><text x="${x}" y="${y-13}" text-anchor="middle">${eng?c:c.replace('.',',')}</text><text x="${x}" y="187" text-anchor="middle">${g}</text>`).join('')}</svg>
<div class="sub">${tr('Trục ngang là tăng trưởng dư nợ hằng năm. Đường biểu diễn CAR cuối năm thứ ba trước khi bổ sung vốn.','Annual lending growth on the horizontal axis. The line shows year-three CAR before any capital injection.')}</div></div></div>
 <div class="by"><span>${get(content[5])}</span><a href="#report">${tr('Báo cáo Power BI','Power BI report')}　↗</a></div>
 <div class="story">${content.slice(7).map(([tag,title,p,label,link,id],i)=>`<div><span class="k">0${i+1}　/　${get(tag)}</span><h3>${get(title)}</h3><p>${get(p)}</p><a href="#${link}" ${id!=null?'data-study="'+id+'"':''}>${get(label)} →</a></div>`).join('')}</div>
 <div class="next">${get(content[6])}</div></section>`
}
