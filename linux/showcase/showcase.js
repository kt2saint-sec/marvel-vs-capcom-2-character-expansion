// Each video and chapter is also directly accessible with scripts disabled.
const videos = document.querySelectorAll('video');
for (const video of videos) {
  video.addEventListener('play', () => {
    for (const other of videos) {
      if (other !== video && !other.paused) other.pause();
    }
  });
}
for (const link of document.querySelectorAll('a[data-start]')) {
  const video = link.closest('article, section').querySelector('video');
  link.addEventListener('click', event => {
    if (event.button || event.ctrlKey || event.shiftKey || event.metaKey || event.altKey || video.error) return;
    event.preventDefault();
    video.currentTime = Number(link.dataset.start);
    const bounds = video.getBoundingClientRect();
    if (bounds.top < 0 || bounds.bottom > window.innerHeight) {
      video.scrollIntoView({ block: 'center' });
    }
    video.focus({ preventScroll: true });
    video.play().catch(error => {
      if (error.name === 'NotSupportedError') window.location.assign(link.href);
    });
  });
}
