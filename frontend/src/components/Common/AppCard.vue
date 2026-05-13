<template>
  <section class="pm-card">
    <header v-if="title || $slots.header" class="pm-card__head">
      <slot name="header">
        <h3 class="pm-card__title">{{ title }}</h3>
      </slot>
    </header>
    <div class="pm-card__body">
      <slot />
    </div>
    <footer v-if="$slots.footer" class="pm-card__foot">
      <slot name="footer" />
    </footer>
  </section>
</template>

<script setup>
defineProps({
  title: { type: String, default: '' },
});
</script>

<style scoped lang="scss">
@use '@/assets/styles/variables.scss' as *;
@use '@/assets/styles/mixins.scss' as *;

.pm-card {
  @include pm-card;
  padding: 20px;
}

.pm-card__head {
  margin-bottom: 16px;
  padding-bottom: 0;
}

.pm-card__title {
  margin: 0;
  font-size: 18px;
  font-weight: 500;
  letter-spacing: -0.02em;
  color: rgba(30, 50, 90, 0.92);
}

.pm-card__body {
  color: $pm-text-main;
}

.pm-card__foot {
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid $pm-border;
}
</style>
