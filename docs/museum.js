const images = JSON.parse(document.querySelector('#images').textContent);
const viewer = document.querySelector('dialog');
document.querySelectorAll('[data-zoom]').forEach(link => {
  link.addEventListener('click', event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || !viewer.showModal) return;
    event.preventDefault();
    const image = viewer.querySelector('img');
    image.src = link.href;
    viewer.querySelector("a").href = link.href;
    image.alt = link.querySelector('img').alt;
    viewer.showModal();
  });
});
viewer.querySelector('button').addEventListener('click', () => viewer.close());
viewer.addEventListener('click', event => {
  if (event.target === viewer) viewer.close();
});
document.querySelectorAll('.pair select').forEach(select => {
  select.addEventListener('change', () => {
    const item = images[select.value];
    const figure = select.closest('div').querySelector('figure');
    const img = figure.querySelector('img');
    img.src = item.src;
    img.alt = item.alt;
    const link = figure.querySelector('a');
    link.href = item.href;
    link.textContent = item.title;
  });
});
