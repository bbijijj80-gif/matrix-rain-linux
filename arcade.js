const byId = id => document.getElementById(id);
let deadline = 0, points = 0, streak = 0, best = 0, timer;

function nextTarget() {
  const previous = byId("target").textContent;
  const digits = Array.from("0123456789").filter(digit => digit !== previous);
  byId("target").textContent = digits[Math.floor(Math.random() * digits.length)];
}

function refreshTime() {
  const left = Math.max(0, Math.ceil((deadline - performance.now()) / 1000));
  byId("time").textContent = left + " с";
  if (left === 0) {
    clearInterval(timer);
    deadline = 0;
    best = Math.max(best, points);
    byId("result").textContent = "Раунд окончен. Рекорд за эту сессию — " + best;
    byId("target").textContent = "—";
  }
}

function guess(digit) {
  if (!deadline) return;
  refreshTime();
  if (!deadline) return;
  if (digit === byId("target").textContent) {
    streak++;
    points += streak % 5 === 0 ? 5 : 1;
    nextTarget();
  } else {
    streak = 0;
  }
  byId("score").textContent = "Очки " + points + " · Серия " + streak;
}

for (const digit of "0123456789") {
  const button = document.createElement("button");
  button.textContent = digit;
  button.onclick = () => guess(digit);
  byId("digits").append(button);
}
document.addEventListener("keydown", event => {
  if (!event.repeat && /^\d$/.test(event.key)) guess(event.key);
});
byId("start").onclick = () => {
  clearInterval(timer);
  points = streak = 0;
  deadline = performance.now() + 30000;
  byId("score").textContent = "Очки 0 · Серия 0";
  byId("result").textContent = "";
  byId("start").textContent = "Начать заново";
  nextTarget();
  refreshTime();
  timer = setInterval(refreshTime, 100);
};
