const button = document.getElementById('loadReplay');
const container = document.getElementById('replayFrame');
button?.addEventListener('click', () => {
  if (!container.firstElementChild) {
    const iframe = document.createElement('iframe');
    iframe.src = 'replay/';
    iframe.title = 'FR3 四工件法兰覆盖交互回放';
    iframe.setAttribute('allowfullscreen', '');
    container.append(iframe);
  }
  container.hidden = !container.hidden;
  button.setAttribute('aria-expanded', String(!container.hidden));
  button.textContent = container.hidden ? '在本页显示动画' : '收起动画';
});
