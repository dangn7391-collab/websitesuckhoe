// ── TOGGLE PASSWORD VISIBILITY ─────────────────
function togglePw(id, btn) {
  const inp = document.getElementById(id);
  if (!inp) return;
  const isHidden = inp.type === 'password';
  inp.type = isHidden ? 'text' : 'password';
  btn.querySelector('span').textContent = isHidden ? '🙈' : '👁';
}

// ── BMI CALCULATOR ─────────────────────────────
function calcBMI() {
  const h = parseFloat(document.getElementById('height')?.value);
  const w = parseFloat(document.getElementById('weight')?.value);
  const preview = document.getElementById('bmiPreview');
  if (!preview) return;
  if (!h || !w || h < 50 || w < 2) { preview.style.display = 'none'; return; }
  const bmi = w / Math.pow(h / 100, 2);
  const rounded = Math.round(bmi * 10) / 10;
  document.getElementById('bmiVal').textContent = rounded;
  const s = bmiStatus(bmi);
  const statusEl = document.getElementById('bmiStatus');
  statusEl.textContent = s.label;
  statusEl.style.color = s.color;
  preview.style.display = 'flex';
}

function bmiStatus(bmi) {
  if (bmi < 18.5) return { label: '— Thiếu cân', color: '#3b82f6' };
  if (bmi < 25)   return { label: '— Bình thường ✓', color: '#059669' };
  if (bmi < 30)   return { label: '— Thừa cân', color: '#f59e0b' };
  return { label: '— Béo phì', color: '#ef4444' };
}

// ── SLEEP SLIDER ───────────────────────────────
function updateSleep(val) {
  const display = document.getElementById('sleepDisplay');
  const hint    = document.getElementById('sleepHint');
  if (!display) return;
  display.textContent = val + 'h';
  if (val < 6)       hint.textContent = '⚠ Ít hơn 6h – cần ngủ thêm!';
  else if (val <= 9) hint.textContent = '✓ Lý tưởng cho người trưởng thành.';
  else               hint.textContent = 'ℹ Nhiều hơn 9h – có thể cần điều chỉnh.';
}

// ── STRESS TOGGLE ──────────────────────────────
function toggleStress(radio) {
  document.querySelectorAll('.stress-opt').forEach(el => el.classList.remove('stress-opt--active'));
  radio.closest('.stress-opt').classList.add('stress-opt--active');
}

// ── PASSWORD STRENGTH ──────────────────────────
function checkPwStrength(pw) {
  const bar   = document.getElementById('pwBar');
  const label = document.getElementById('pwLabel');
  if (!bar) return;
  let score = 0;
  if (pw.length >= 6)  score++;
  if (pw.length >= 10) score++;
  if (/[A-Z]/.test(pw)) score++;
  if (/[0-9]/.test(pw)) score++;
  if (/[^A-Za-z0-9]/.test(pw)) score++;
  const levels = [
    { pct: '20%', color: '#ef4444', lbl: 'Rất yếu' },
    { pct: '40%', color: '#f97316', lbl: 'Yếu' },
    { pct: '60%', color: '#f59e0b', lbl: 'Trung bình' },
    { pct: '80%', color: '#10b981', lbl: 'Mạnh' },
    { pct: '100%',color: '#059669', lbl: 'Rất mạnh' },
  ];
  const lv = levels[Math.max(0, score - 1)] || levels[0];
  bar.style.width = pw.length ? lv.pct : '0';
  bar.style.background = lv.color;
  label.textContent = pw.length ? lv.lbl : '';
  label.style.color = lv.color;
}

// ── PASSWORD MATCH ─────────────────────────────
function checkPwMatch() {
  const pw  = document.getElementById('password')?.value;
  const cpw = document.getElementById('confirm_password')?.value;
  const msg = document.getElementById('matchMsg');
  if (!msg || !cpw) return;
  if (pw === cpw) {
    msg.textContent = '✓ Khớp';
    msg.style.color = '#059669';
  } else {
    msg.textContent = '✗ Chưa khớp';
    msg.style.color = '#ef4444';
  }
}

// ── INIT ───────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  // init sleep display
  const sleepSlider = document.getElementById('sleep_hours');
  if (sleepSlider) updateSleep(sleepSlider.value);

  // init BMI if values already present (form re-render after error)
  calcBMI();

  // auto-hide toast after 3.5s
  document.querySelectorAll('.toast').forEach(t => {
    setTimeout(() => { t.style.opacity = '0'; t.style.transition = 'opacity 0.5s'; }, 3500);
    setTimeout(() => t.remove(), 4000);
  });
});