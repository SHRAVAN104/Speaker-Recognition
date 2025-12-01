/* ============================
   ELEMENT SELECTORS
============================ */
const dropArea = document.getElementById('drop-area');
const fileInput = document.getElementById('fileInput');
const fileStatus = document.getElementById('file-status');
const loading = document.getElementById('loading');
const submitBtn = document.getElementById('submitBtn');
const themeToggle = document.getElementById('themeToggle');
const nebula = document.getElementById("nebula-bg");

let audioCtx = null;
let analyser = null;
let audioBufferSource = null;

/* ============================
   THEME TOGGLE
============================ */
themeToggle.addEventListener('click', () => {
  const html = document.documentElement;
  const current = html.getAttribute('data-theme') || 'dark';
  const next = current === 'dark' ? 'light' : 'dark';
  html.setAttribute('data-theme', next);
  themeToggle.textContent = next === 'dark' ? '🌙' : '☀️';
});

/* ============================
   DRAG & DROP
============================ */
['dragenter','dragover'].forEach(ev => {
  dropArea.addEventListener(ev, e => {
    e.preventDefault();
    dropArea.classList.add('glow');
  });
});

['dragleave','dragend','drop'].forEach(ev => {
  dropArea.addEventListener(ev, e => {
    e.preventDefault();
    if(ev === 'drop') {
      const file = e.dataTransfer.files[0];
      if(file) handleFile(file);
    }
    dropArea.classList.remove('glow');
  });
});

fileInput.addEventListener('change', () => {
  if(fileInput.files[0]) handleFile(fileInput.files[0]);
});

function handleFile(file){
  fileStatus.classList.remove('hidden');
  fileStatus.textContent = `✔ ${file.name}`;
  prepareAudio(file);
}

/* ============================
   AUDIO LOADING (NO VISUALS)
============================ */
function prepareAudio(file){
  stopAudio();

  if(!audioCtx) 
    audioCtx = new (window.AudioContext || window.webkitAudioContext)();

  const reader = new FileReader();
  reader.onload = async function(ev){
    const arrayBuffer = ev.target.result;
    const decoded = await audioCtx.decodeAudioData(arrayBuffer);

    audioBufferSource = audioCtx.createBufferSource();
    audioBufferSource.buffer = decoded;

    // analyser exists only to avoid breaking code
    analyser = audioCtx.createAnalyser();
    analyser.fftSize = 2048;

    const gain = audioCtx.createGain();
    gain.gain.value = 0.0; 

    audioBufferSource.connect(analyser);
    analyser.connect(gain);
    gain.connect(audioCtx.destination);

    audioBufferSource.start(0);
  };
  reader.readAsArrayBuffer(file);
}

function stopAudio(){
  if(audioBufferSource){
    try{ audioBufferSource.stop(0); }catch(e){}
    audioBufferSource.disconnect();
    audioBufferSource = null;
  }
}

/* ============================
   SUBMIT BUTTON → LOADING
============================ */
submitBtn.addEventListener('click', () => {
  loading.classList.remove('hidden');
  setTimeout(()=> loading.classList.add('hidden'), 2000);
});

/* ============================
   🌌 SCROLL-REACTIVE NEBULA
============================ */
window.addEventListener("scroll", () => {
  const scroll = window.scrollY;
  const pct = Math.min(1, scroll / 1200);

  const hue1 = 210 + pct * 80;
  const hue2 = 200 + pct * 40;

  nebula.style.background = `
    radial-gradient(circle at ${50 + pct * 25}% ${50 - pct * 25}%,
      hsl(${hue1}, 75%, 55%),
      hsl(${hue2}, 85%, 8%)
    )
  `;
});

/* ============================
   PARALLAX REVEAL ANIMATION
============================ */
const revealSections = document.querySelectorAll('.parallax-section');

const observer = new IntersectionObserver((entries) => {
  entries.forEach(entry => {
    if(entry.isIntersecting){
      entry.target.classList.add('parallax-visible');
    }
  });
}, {
  threshold: 0.2
});

revealSections.forEach(sec => observer.observe(sec));
