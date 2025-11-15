// static/script.js
// Poster-mode interactions: motivations, confetti, timer, chest, ring drawing

const PROD_EMOJIS = ["📚","⏳","📈","🎯","💡"];

function startMotivations(){
  const box = document.getElementById('motivation-box');
  if(!box) return;
  let i=0;
  setInterval(()=>{ box.innerText = PROD_EMOJIS[i%PROD_EMOJIS.length] + " " + box.dataset.base; i++; }, 3500);
}

document.addEventListener('DOMContentLoaded', ()=>{
  startMotivations();
  // reveal animation
  document.querySelectorAll('.panel').forEach((el,i)=>{
    el.style.opacity = 0; el.style.transform = 'translateY(8px)';
    setTimeout(()=>{ el.style.transition = 'all 420ms ease'; el.style.opacity = 1; el.style.transform = 'translateY(0)'; }, 120 + i*70);
  });
  updateTimerUI();
});

// CONFETTI
function launchConfetti(){
  const box = document.getElementById('confetti');
  if(!box) return;
  box.innerHTML = '';
  for(let i=0;i<120;i++){
    const p = document.createElement('div');
    p.className = 'confetti-piece';
    p.style.left = (Math.random()*100) + '%';
    p.style.background = 'hsl(' + Math.floor(Math.random()*360) + ',100%,50%)';
    p.style.animationDelay = (Math.random()*1.2) + 's';
    box.appendChild(p);
  }
  setTimeout(()=> box.innerHTML = '', 3800);
}

// CHEST open
let chestOpened = false;
function openChest(){
  if(chestOpened) return;
  chestOpened = true;
  const img = document.getElementById('chestImg');
  if(img) img.src = '/static/icons/chest-open.png';
  setTimeout(()=>alert('🎁 You earned +50 XP!'),500);
}

// AVATAR grow
function growAvatar(){
  const el = document.getElementById('teamAvatar');
  if(!el) return;
  el.classList.add('grow');
  setTimeout(()=> el.classList.remove('grow'),900);
}

// play sound helper
function tryPlaySound(url){
  try{ const a = new Audio(url); a.volume = 0.25; a.play(); } catch(e){}
}

/* TIMER */
let timerInterval = null;
let timeLeft = 25 * 60;
let running = false;

function formatTime(s){ const m = Math.floor(s/60); const sec = s%60; return String(m).padStart(2,'0') + ':' + String(sec).padStart(2,'0'); }
function updateTimerUI(){ const d = document.getElementById('timerDisplay'); if(d) d.innerText = formatTime(timeLeft); }

function startTimer(){
  if(running) return;
  running = true;
  timerInterval = setInterval(()=>{
    if(timeLeft > 0){ timeLeft--; updateTimerUI(); }
    else { clearInterval(timerInterval); running=false; tryPlaySound('/static/applause.mp3'); alert('⏰ Time is up — report your progress!'); }
  }, 1000);
}
function pauseTimer(){ if(timerInterval) clearInterval(timerInterval); running=false; }
function resetTimer(){ pauseTimer(); timeLeft = 25*60; updateTimerUI(); }

/* Progress ring drawer (call with drawRing('progressRing', percent)) */
function drawRing(id, targetPercent){
  const canvas = document.getElementById(id);
  if(!canvas) return;
  const ctx = canvas.getContext('2d');
  const center = canvas.width/2;
  const radius = center - 12;
  let cur = 0;
  function draw(p){
    ctx.clearRect(0,0,canvas.width,canvas.height);
    ctx.beginPath(); ctx.arc(center,center,radius,0,Math.PI*2); ctx.lineWidth = 12; ctx.strokeStyle = '#2b2b2b'; ctx.stroke();
    ctx.beginPath(); ctx.arc(center,center,radius,-Math.PI/2,-Math.PI/2 + (Math.PI*2)*(p/100)); ctx.lineWidth = 12; ctx.strokeStyle = '#FFDD57'; ctx.lineCap = 'round'; ctx.stroke();
  }
  function step(){
    if(cur < targetPercent){ cur += 1; draw(cur); document.getElementById('ringLabel').innerText = cur + '%'; requestAnimationFrame(step); }
  }
  draw(0); step();
}

