<template>
  <MotionDiv
    class="mx-auto mb-2 flex w-fit items-center gap-2 rounded-full border border-white/20 bg-white/60 px-3 py-1.5 backdrop-blur-md sm:mb-3 sm:px-4 sm:py-2"
    :initial="{ opacity: 0, y: 20 }"
    :animate="{ opacity: 1, y: 0 }"
    :transition="{ duration: 0.6, ease: 'easeOut' }"
  >
    <Sparkles class="h-4 w-4 text-[rgba(30,50,90,0.8)]" :stroke-width="1.5" />
    <span class="text-[14px] font-normal text-[rgba(30,50,90,0.9)]">{{ text }}</span>
  </MotionDiv>
</template>

<script setup>
import { motion } from 'motion-v';
import { Sparkles } from 'lucide-vue-next';

const MotionDiv = motion.div;

defineProps({
  text: { type: String, default: '项目工作台' },
});
</script>
