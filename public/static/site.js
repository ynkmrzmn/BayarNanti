// Small behaviours shared by every page. Everything here also works without JavaScript, just less smoothly.
{
  // apply the currency picker as soon as it changes (without JavaScript, a Set button appears instead)
  const pick = document.getElementById('currency-pick');
  if (pick) pick.addEventListener('change', () => pick.form.submit());

  // close the options menu when clicking elsewhere or pressing Escape
  const menu = document.querySelector('details.menu');
  if (menu) {
    document.addEventListener('click', e => { if (menu.open && !menu.contains(e.target)) menu.open = false; });
    document.addEventListener('keydown', e => {
      if (e.key === 'Escape' && menu.open) { menu.open = false; menu.querySelector('summary').focus(); }
    });
  }
}
