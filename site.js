const $=q=>document.querySelector(q)
$('#install').onclick=()=>$('#mobile').showModal()
$('.watch').onclick=()=>$('#base').play().catch(()=>{})
const movies=document.querySelectorAll('video')
for(const v of movies)v.onplay=()=>movies.forEach(x=>{if(x!==v)x.pause()})
const hero=$('.hero'),sky=$('canvas'),g=sky.getContext('2d'),toggle=$('#motion')
const reduced=matchMedia('(prefers-reduced-motion: reduce)')
let stop=reduced.matches,id,visible=true,start=0,last=0
try{stop=stop||localStorage.getItem('wilds.still')==='1'}catch{}
function size(){sky.width=hero.clientWidth;sky.height=hero.clientHeight}
new ResizeObserver(size).observe(hero)
function animate(t){
 id=requestAnimationFrame(animate)
 if(t-last<33)return
 start+=Math.min(50,t-last)/1000;last=t
 const w=sky.width,h=sky.height
 g.clearRect(0,0,w,h)
 for(let i=0;i<(w<700?19:54);i++){
  const p=(i*.618+start*(.032+i%5*.006))%1
  const x=(i*173+w*.3+Math.sin(start*.7+i)*16+p*53)%w,y=h*(1-p*.9)
  g.fillStyle='#ffdc82';g.globalAlpha=Math.sin(p*Math.PI)*(.38+.33*Math.sin(start*2+i))
  g.beginPath();g.arc(x,y,.75+i%3*.55,0,Math.PI*2);g.fill()
 }
}
function sync(){
 cancelAnimationFrame(id)
 hero.classList.toggle('still',stop)
 toggle.textContent=stop?'▶  Pornește efectele':'Ⅱ  Pauză efecte'
 toggle.setAttribute('aria-pressed',String(stop))
 if(stop){hero.removeAttribute('style');g.clearRect(0,0,sky.width,sky.height)}
 else if(visible&&!document.hidden)id=requestAnimationFrame(animate)
}
toggle.onclick=()=>{stop=!stop;try{localStorage.setItem('wilds.still',stop?'1':'0')}catch{}sync()}
hero.onpointermove=e=>{
 if(stop||e.pointerType!=='mouse')return
 hero.style.setProperty('--x',(0.5-e.clientX/hero.clientWidth)*20+'px')
 hero.style.setProperty('--y',(.5-(e.clientY-hero.getBoundingClientRect().top)/hero.clientHeight)*14+'px')
}
document.addEventListener('visibilitychange',sync)
reduced.onchange=()=>{stop=reduced.matches;sync()}
new IntersectionObserver(([entry])=>{visible=entry.isIntersecting;sync()}).observe(hero)
sync()
