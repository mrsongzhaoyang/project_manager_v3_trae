<template>
  <nav
    class="relative z-10 flex w-full shrink-0 items-center justify-between px-4 sm:px-6 md:px-10"
    :class="compact ? 'py-2.5 sm:py-3 md:py-4' : 'py-3 sm:py-4 md:py-5'"
  >
    <div class="hidden flex-1 md:block" />
    <ul class="hidden items-center gap-8 text-sm font-normal text-[rgb(45,45,45)] md:flex">
      <li
        v-for="item in centerItems"
        :key="item.label"
        class="group flex cursor-pointer items-center gap-1 transition-opacity hover:opacity-70"
      >
        <span>{{ item.label }}</span>
        <ChevronRight
          v-if="item.dropdown"
          class="h-4 w-4 transition-transform group-hover:translate-x-0.5"
          :stroke-width="1.5"
        />
      </li>
    </ul>
    <div class="md:hidden">
      <span class="text-xl font-normal tracking-tighter text-[rgba(30,50,90,0.9)]">{{ mobileTitle }}</span>
    </div>
    <div class="flex flex-1 justify-end">
      <MotionButton
        :while-hover="{ scale: 1.02 }"
        :while-press="{ scale: 0.98 }"
        type="button"
        class="group flex items-center gap-2 rounded-full bg-[rgba(30,50,90,0.8)] py-1.5 pl-2 pr-4 text-white transition-colors hover:bg-[rgba(30,50,90,1)] md:gap-3 md:py-2 md:pr-6"
        @click="goCta"
      >
        <div
          class="flex items-center justify-center rounded-full bg-white/20 p-1 md:p-1.5"
        >
          <ArrowUpRight class="h-4 w-4 text-white md:h-5 md:w-5" :stroke-width="1.5" />
        </div>
        <span class="text-xs font-normal md:text-sm">{{ ctaLabel }}</span>
      </MotionButton>
    </div>
  </nav>
</template>

<script setup>
import { useRouter } from 'vue-router';
import { motion } from 'motion-v';
import { ArrowUpRight, ChevronRight } from 'lucide-vue-next';

const MotionButton = motion.button;

const props = defineProps({
  mobileTitle: { type: String, default: 'PM' },
  ctaLabel: { type: String, required: true },
  ctaRoute: { type: [String, Object], required: true },
  compact: { type: Boolean, default: false },
});

const router = useRouter();

const centerItems = [
  { label: '项目流', dropdown: false },
  { label: '权限与审计', dropdown: true },
  { label: '开发者', dropdown: false },
  { label: '治理与规范', dropdown: true },
];

function goCta() {
  router.push(props.ctaRoute);
}
</script>
