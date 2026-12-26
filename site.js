const $ = q => document.querySelector(q);
const mobile = $('#mobile');
$('#install').addEventListener('click', () => mobile.showModal());
mobile.addEventListener('click', event => { if (event.target === mobile) {
  const box = mobile.getBoundingClientRect();
  if (event.clientX < box.left || event.clientX > box.right || event.clientY < box.top || event.clientY > box.bottom) mobile.close();
}});

// The two trailers use the old stable media paths. Metadata keeps durations accurate
// when either trailer is replaced; controls remain native and never autoplay on load.
const movies = [...document.querySelectorAll('video')];
for (const movie of movies) {
  movie.addEventListener('play', () => movies.forEach(other => { if (other !== movie) other.pause(); }));
  const showDuration = () => {
    if (!Number.isFinite(movie.duration) || movie.duration <= 0) return;
    const seconds = Math.round(movie.duration);
    const label = String(Math.floor(seconds / 60)).padStart(2, '0') + ':' + String(seconds % 60).padStart(2, '0');
    document.querySelectorAll('[data-duration]').forEach(node => {
      if (node.dataset.duration === movie.id) node.textContent = label;
    });
  };
  movie.addEventListener('loadedmetadata', showDuration);
  movie.addEventListener('durationchange', showDuration);
  if (movie.readyState >= 1) showDuration();
}
document.querySelectorAll('[data-play]').forEach(link => link.addEventListener('click', () => {
  const movie = document.getElementById(link.dataset.play);
  if (movie) movie.play().catch(() => {});
}));

// Lightweight optional ambient particles. Reduced motion is respected on first
// load; pausing is persisted, and hidden/off-screen pages run no animation loop.
const hero = $('.hero'), sky = $('.hero canvas'), g = sky.getContext('2d'), toggle = $('#motion');
const reduced = matchMedia('(prefers-reduced-motion: reduce)');
let stop = reduced.matches, frame, visible = true, elapsed = 0, last = 0;
try { stop = stop || localStorage.getItem('wilds.still') === '1'; } catch {}
function size() { sky.width = hero.clientWidth; sky.height = hero.clientHeight; }
size();
if ('ResizeObserver' in window) new ResizeObserver(size).observe(hero);
else window.addEventListener('resize', size);
function animate(t) {
  frame = requestAnimationFrame(animate);
  if (last && t - last < 42) return;
  elapsed += last ? Math.min(60,t-last)/1000 : 0;
  last = t;
  const w = sky.width, h = sky.height;
  g.clearRect(0,0,w,h);
  for (let i=0;i<(w<700?14:35);i++) {
    const p=(i*.618+elapsed*(.025+i%5*.006))%1;
    const x=(i*173+w*.3+Math.sin(elapsed*.7+i)*16+p*53)%w, y=h*(1-p*.9);
    g.fillStyle='#ffdc82'; g.globalAlpha=Math.max(0,Math.sin(p*Math.PI)*(.28+.26*Math.sin(elapsed*2+i)));
    g.beginPath(); g.arc(x,y,.75+i%3*.45,0,Math.PI*2); g.fill();
  }
  g.globalAlpha=1;
}
function sync() {
  cancelAnimationFrame(frame);
  last=0;
  hero.classList.toggle('still',stop);
  toggle.textContent=stop?'Pornește efectele':'Pauză efecte';
  toggle.setAttribute('aria-pressed',String(stop));
  if (g && (stop || !visible || document.hidden)) {
    hero.style.removeProperty('--x'); hero.style.removeProperty('--y');
    g.clearRect(0,0,sky.width,sky.height);
  } else if (g) frame=requestAnimationFrame(animate);
}
toggle.addEventListener('click',()=> { stop=!stop; try {localStorage.setItem('wilds.still',stop?'1':'0');} catch {} sync(); });
hero.addEventListener('pointermove',event=>{
  if(stop||event.pointerType!=='mouse')return;
  hero.style.setProperty('--x',(0.5-event.clientX/hero.clientWidth)*12+'px');
  hero.style.setProperty('--y',(.5-(event.clientY-hero.getBoundingClientRect().top)/hero.clientHeight)*8+'px');
});
hero.addEventListener('pointerleave',()=> { hero.style.removeProperty('--x');hero.style.removeProperty('--y'); });
document.addEventListener('visibilitychange',sync);
reduced.addEventListener('change',()=> {stop=reduced.matches;sync();});
if ('IntersectionObserver' in window) new IntersectionObserver(([entry])=>{visible=entry.isIntersecting;sync();}).observe(hero);
sync();
