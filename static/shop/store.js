document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.notice').forEach((notice) => {
    window.setTimeout(() => notice.classList.add('notice-hidden'), 4200);
  });

  document.querySelectorAll('.quantity-form input').forEach((input) => {
    input.addEventListener('change', () => {
      const maximum = Number(input.max);
      const value = Number(input.value);
      if (maximum > 0 && value > maximum) input.value = String(maximum);
      if (value < 1) input.value = '1';
    });
  });
});