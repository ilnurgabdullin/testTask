<template>
  <footer class="footer">
    <div class="footer__inner">
      <p>
        Прототип кабинета покупателя. Все реквизиты, товары и счёт — учебные и не предназначены для реальных платежей.
      </p>
    </div>
  </footer>
</template>

<style scoped>
.footer {
  padding: 20px 20px 28px;
  color: var(--color-text-muted);
  border-top: 1px solid var(--color-border);
  background: var(--color-surface);
}

.footer__inner {
  max-width: var(--container-width);
  margin: 0 auto;
  font-size: var(--text-xs);
  line-height: 1.5;
  text-align: center;
}
</style>
