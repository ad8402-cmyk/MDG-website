(()=>{var s=document,r=s.querySelector("[data-flip]");if(r){let e=r.querySelector(".flip-btn"),i=r.querySelector(".flip-a"),n=r.querySelector(".flip-b");r.classList.add("ready"),n.inert=!0,e.addEventListener("click",()=>{let t=r.classList.toggle("over");e.setAttribute("aria-pressed",String(t)),e.textContent=t?"Turn it back":"Turn the photo over",i.inert=t,n.inert=!t})}try{let e=JSON.parse(sessionStorage.getItem("mdg-estimate")||"null"),i=s.getElementById("f-msg");if(e&&i&&!i.value){i.value=`From the price list:
`+e.lines.map(t=>`- ${t[0]}: ${t[1]}`).join(`
`)+`
Estimate ${e.total}, plus travel.

`,i.rows=Math.min(14,e.lines.length+6);let n=t=>{let l=s.querySelector(`input[name=Services][value="${t}"]`);l&&(l.checked=!0)};(e.kinds.includes("bridal")||e.kinds.includes("single"))&&n("Bridal"),e.kinds.includes("trial")&&n("Trial"),e.kinds.includes("formal")&&n("Formal or event")}}catch{}})();
