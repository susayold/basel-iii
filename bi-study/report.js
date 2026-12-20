(()=>{
const [key,en,vi,scope,vscope,accent,items]=["Advisory", "Capital and liquidity stress tests", "Sức chịu đựng vốn và thanh khoản", "Simulated bank · 15% annual growth", "Ngân hàng mô phỏng · tăng trưởng 15% mỗi năm", "#255582", [["Capital", "Vốn", "Under severe stress, CAR falls to 9.98% in year one, already below the internal 12% target. The capital gap grows from VND 22.27bn to 133.22bn by year three. Reassess growth before the first shortfall.", "Kịch bản nghiêm trọng kéo CAR xuống 9,98% ngay năm đầu, dưới mục tiêu nội bộ 12%. Thiếu hụt vốn tăng từ 22,27 lên 133,22 tỷ đồng vào năm thứ ba. Cần điều chỉnh kế hoạch tăng trưởng trước khi phát sinh thiếu hụt đầu tiên.", "01-Capital-challenge.png"], ["Liquidity", "Thanh khoản", "Under adverse conditions, LCR falls to 77.71% while NSFR stands at 99.68%. The immediate gap is VND 39bn in liquid assets versus VND 3bn in stable funding. Plan the liquidity buffer separately from longer-term refinancing.", "Kịch bản bất lợi đưa LCR về 77,71% và NSFR về 99,68%. Thiếu hụt tài sản thanh khoản chất lượng cao là 39 tỷ đồng, so với 3 tỷ đồng vốn ổn định. Ưu tiên dự trữ thanh khoản trước mắt và lập kế hoạch riêng cho nguồn vốn dài hạn.", "02-Liquidity-sensitivity.png"], ["Markets", "Thị trường", "A 300 bp rate shock combined with a 10% FX decline produces an estimated VND 8.88bn loss, twice the adverse case. Review duration and open currency positions before sizing hedges. This first-order estimate omits convexity and existing hedges.", "Khi lãi suất tăng 300 điểm cơ bản và tỷ giá giảm 10%, tổn thất ước tính là 8,88 tỷ đồng, gấp đôi kịch bản bất lợi. Cần rà lại độ nhạy lãi suất và trạng thái ngoại tệ mở. Ước tính tuyến tính này chưa tính độ lồi và các giao dịch phòng ngừa.", "03-Market-exposure.png"]]];
const base=new URL('.',document.currentScript.src);
const host=document.createElement('div');host.id='bi-study';host.style.cssText='display:block;width:100%;min-width:0;scroll-margin-top:95px;clear:both';
const r=host.attachShadow({mode:'open'});
r.innerHTML=`<style>
*{box-sizing:border-box}section{--a:${accent};font:16px/1.55 "Segoe UI",Arial,sans-serif;text-align:left;color:#162f3c;background:white;border:1px solid #dae3e7;border-radius:18px;margin:48px auto;max-width:1136px;width:96%;overflow:hidden;box-shadow:0 12px 34px #14314409}
header,article{padding:clamp(16px,3vw,32px)}header{padding-bottom:16px}small,b{color:var(--a);font-weight:700;letter-spacing:.11em;font-size:12px}h2{margin:10px 0 6px;font:700 clamp(23px,3vw,34px)/1.17 Georgia,serif}p{margin:0}header p{color:#516574;font-size:14px}button{font:600 14px/1.35 "Segoe UI",Arial;cursor:pointer;background:transparent;border:0;color:var(--a);border-radius:7px;padding:10px 13px}button:hover{background:#edf3f7}button:focus-visible{outline:3px solid #d98b29}button[aria-pressed=true]{background:var(--a);color:white}nav{display:flex;flex-wrap:wrap;gap:5px;padding:0 2% 16px}#lang{float:right;border:1px solid #d7e1e6;padding:5px 10px}img{display:block;width:100%;height:auto;aspect-ratio:16/9}.expand{display:block;width:100%;padding:0;cursor:zoom-in}article{border-top:3px solid var(--a);background:#f7fafa}article p{margin-top:9px;max-width:90ch;font-size:clamp(16px,1.6vw,19px)}dialog{border:0;padding:0;max-width:98vw;width:min(98vw,164vh);max-height:98vh;overflow:auto}dialog::backdrop{background:#081822ed}dialog button{display:block;margin-left:auto}@media(max-width:650px){section{margin:24px auto;width:100%}nav button{font-size:13px;padding:8px}dialog img{width:1050px}dialog button{position:sticky;left:0;margin:0}}
</style><section><header><button id="lang"></button><small>POWER BI &nbsp; / &nbsp; <span></span></small><h2></h2><p></p></header><nav></nav><button class="expand"><img width="1776" height="999" loading="lazy"></button><article aria-live="polite"><b></b><p></p></article><dialog><button></button><img></dialog></section>`;
const q=s=>r.querySelector(s);
let i=0,v=0,manual=false;
function show(){
 const item=items[i],label=item[v],url=new URL(item[4],base).href;
 q('span').textContent=(i+1)+' / '+items.length;
 q('#lang').textContent=v?'English':'Tiếng Việt';
 q('section').lang=v?'vi':'en';q('h2').textContent=v?vi:en;
 q('header p').textContent=(v?vscope:scope)+(v?' · Ảnh báo cáo gốc. Chọn ảnh để phóng to.':' · Report screenshots. Select an image to enlarge.');
 q('nav').setAttribute('aria-label',v?'Trang báo cáo':'Report pages');
 items.forEach((x,j)=>{let btn=q('nav').children[j];if(!btn){btn=document.createElement('button');q('nav').append(btn);btn.onclick=()=>{i=j;show()}}
 btn.textContent=x[v];btn.setAttribute('aria-pressed',String(i===j))});
 q('.expand img').alt='Power BI · '+label;q('.expand img').src=url;
 q('article b').textContent=(v?'NHẬN XÉT':'KEY INSIGHT')+'   /   '+label.toUpperCase();q('article p').textContent=item[2+v];
 q('dialog button').textContent=v?'Đóng ×':'Close ×';
}
q('.expand').onclick=()=>{q('dialog img').src=q('.expand img').src;q('dialog img').alt=q('.expand img').alt;q('dialog').showModal();q('dialog').scrollLeft=0};
q('dialog').onclick=()=>q('dialog').close();
q('#lang').onclick=()=>{manual=true;v=1-v;show()};
function mount(){
 if(!host.isConnected){
 let mark=document.querySelector('#artifacts')||document.querySelector('main .project-next');
 if(mark)mark.before(host);
 else if(document.querySelector('main'))document.querySelector('main').append(host);
 else if(document.querySelector('footer'))document.querySelector('footer').before(host);
 else document.body.append(host);
 }
 if(!manual){v=Number(document.documentElement.lang.startsWith('vi'));show()}
 if(location.hash==='#bi-study')host.scrollIntoView()
}
document.addEventListener('DOMContentLoaded',mount,{once:true});
new MutationObserver(()=>{if(!host.isConnected||!manual&&v!==Number(document.documentElement.lang.startsWith('vi')))mount()}).observe(document.documentElement,{attributes:true,attributeFilter:['lang'],childList:true,subtree:true});
if(document.readyState==='complete')mount();
})();
