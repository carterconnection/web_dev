const menuBtn = document.querySelector('.menu-btn');
const nav = document.querySelector('.site-nav');

menuBtn?.addEventListener('click', () => {
  nav?.classList.toggle('open');
});
