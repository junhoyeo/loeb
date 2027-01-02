window.va = window.va || function () { (window.vaq = window.vaq || []).push(arguments); };
document.documentElement.classList.add('js');

function reveal(pages, shown) {
  pages.dataset.live = '';
  for (const page of pages.children) page.toggleAttribute('data-shown', page === shown);
}

function choose(tab, focus) {
  for (const other of tab.parentElement.children) {
    const current = other === tab;
    other.setAttribute('aria-selected', String(current));
    other.tabIndex = current ? 0 : -1;
  }
  const page = document.getElementById(tab.getAttribute('aria-controls'));
  reveal(page.parentElement, page);
  if (focus) tab.focus();
}

for (const list of document.querySelectorAll('[role=tablist]')) {
  const tabs = [...list.children];
  list.hidden = false;
  choose(tabs[0]);
  for (const tab of tabs) tab.addEventListener('click', () => choose(tab));
  list.addEventListener('keydown', event => {
    const move = { ArrowLeft: -1, ArrowRight: 1 }[event.key];
    if (!move) return;
    event.preventDefault();
    choose(tabs[(tabs.indexOf(document.activeElement) + move + tabs.length) % tabs.length], true);
  });
}

for (const button of document.querySelectorAll('[data-go]')) {
  button.addEventListener('click', () => {
    choose(document.getElementById(`tab-${button.dataset.go}`));
    const page = document.getElementById(button.dataset.go);
    const next = button.classList.contains('letter') ? '.letter' : '.chain [data-picked]';
    page.querySelector(next).focus({ preventScroll: true });
  });
}

for (const stepper of document.querySelectorAll('.stepper')) {
  const steps = [...stepper.querySelectorAll('.track button')];
  const states = stepper.querySelector('.states');
  function go(index) {
    steps.forEach((step, i) => {
      step.toggleAttribute('data-done', i < index);
      if (i === index) step.setAttribute('aria-current', 'step');
      else step.removeAttribute('aria-current');
    });
    reveal(states, states.children[index]);
  }
  steps.forEach((step, i) => step.addEventListener('click', () => go(i)));
  go(1);
}

for (const box of document.querySelectorAll('.command')) {
  const button = document.createElement('button');
  button.type = 'button';
  button.className = 'copy';
  button.textContent = 'copy';
  button.addEventListener('click', async () => {
    await navigator.clipboard.writeText(box.querySelector('code').textContent.trim());
    button.innerHTML = '<span class="stamp">copied</span>';
    setTimeout(() => { button.textContent = 'copy'; }, 1400);
  });
  box.append(button);
}
