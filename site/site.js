const menu = document.querySelector('.mobile');
menu.addEventListener('click', (event) => {
  if (event.target.closest('a')) menu.open = false;
});
document.addEventListener('keydown', (event) => {
  if (event.key === 'Escape' && menu.open) {
    menu.open = false;
    menu.querySelector('summary').focus();
  }
});

const choices = document.querySelector('.choices');
if (choices) {
  const buttons = choices.querySelectorAll('button');
  function show(example) {
    for (const button of buttons) {
      const active = button === example;
      button.setAttribute('aria-pressed', String(active));
      document.getElementById(button.getAttribute('aria-controls')).hidden = !active;
    }
  }
  for (const button of buttons) button.addEventListener('click', () => show(button));
  show(buttons[0]);
  choices.hidden = false;
}
