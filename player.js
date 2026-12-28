'use strict';
const teams = ['Zero · Kyo · Iori', 'Terry · Rock · Joe', 'Geese · Haohmaru · Ultra Rugal'];
const byId = id => document.getElementById(id);
const player = byId('player');
const start = byId('start');
const digits = n => String(n).padStart(2, '0');
let index = 0;

function text(parent, tag, label) {
  const node = document.createElement(tag);
  node.textContent = label;
  parent.append(node);
  return node;
}

function loadClip(position, play, jump = false) {
  index = (position + clips.length) % clips.length;
  const clip = clips[index];
  player.pause();
  player.src = 'media/' + clip.id + '.mp4';
  player.poster = 'media/' + clip.id + '.jpg';
  const context = index < 12 && !clip.id.startsWith('team-') ? 'Versus' : 'Training';
  player.setAttribute('aria-label', clip.name + ' — ' + clip.move + ', ' + context + ', silent gameplay');
  byId('name').textContent = clip.name;
  byId('move').textContent = clip.move;
  byId('counter').textContent = context + ' · ' + digits(index + 1) + ' / ' + digits(clips.length);
  Array.from(byId('teams').children).forEach((item, n) => item.setAttribute('aria-pressed', n === clip.team));
  start.setAttribute('aria-label', 'Play ' + clip.name + ' — ' + clip.move);
  start.hidden = play;
  player.controls = play;
  if (jump) {
    byId('screen').scrollIntoView({ block:'center' });
    player.focus({ preventScroll:true });
  }
  if (play) {
    const current = player.src;
    player.play().catch(() => {
      if (player.src === current) start.hidden = false;
    });
  }
}

teams.forEach((name, n) => {
  const node = text(byId('teams'), 'button', name);
  node.className = 'team';
  node.dataset.id = digits(n + 1);
  node.addEventListener('click', () => loadClip(n * 4, true, matchMedia('(max-width:800px)').matches));
});

const extras = byId('extras');
extras.hidden = false;
const bonus = document.createElement('div');
text(bonus, 'h3', 'More from Zero');
const bonusCards = text(bonus, 'div', '');
bonusCards.className = 'cards';
extras.after(bonus);

clips.forEach((clip, i) => {
  const group = clip.id.startsWith('team-') ? extras.querySelector('.cards') : i >= 12 ? bonusCards : byId('fighters');
  const node = document.createElement('button');
  node.className = 'card';
  node.setAttribute('aria-label', 'Play ' + clip.name + ' — ' + clip.move + '. ' + clip.input);
  const preview = new Image();
  preview.alt = '';

  preview.src = 'media/' + clip.id + '.jpg';
  node.append(preview, document.createElement('i'));
  text(node, 'b', clip.name);
  text(node, 'small', clip.move);
  text(node, 'span', clip.input).className = 'tag';
  node.addEventListener('click', () => loadClip(i, true, true));
  group.append(node);
});

start.addEventListener('click', () => {
  start.hidden = true;
  player.controls = true;
  player.play().catch(() => { start.hidden = false; });
});
byId('prev').onclick = () => loadClip(index - 1, true);
byId('next').onclick = () => loadClip(index + 1, true);
player.onended = () => {
  if (index < clips.length - 1) loadClip(index + 1, true);
};
// README previews link to a specific video, with playback under user control.
const requested = new URLSearchParams(location.search).get('clip');
loadClip(Math.max(0, clips.findIndex(c => c.id === requested)), false);
