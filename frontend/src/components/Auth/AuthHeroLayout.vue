<template>
  <!-- 整页锁在 100dvh：页脚贴在 Hero 底部，中间仅必要时滚动，避免「忘记密码」被顶到屏外 -->
  <div
    class="font-helvetica box-border flex h-[100dvh] max-h-[100dvh] w-full flex-col overflow-hidden bg-[#f0f0f0] p-2 antialiased sm:p-3 md:p-4"
  >
    <section
      class="group relative flex min-h-0 flex-1 flex-col overflow-hidden rounded-2xl bg-white/10 shadow-none sm:rounded-[1.5rem] md:rounded-[3rem]"
    >
      <video
        class="pointer-events-none absolute inset-0 z-0 h-full min-h-full w-full object-cover object-[65%] lg:object-center"
        autoplay
        muted
        loop
        playsinline
        src="https://d8j0ntlcm91z4.cloudfront.net/user_38xzZboKViGWJOttwIXH07lWA1P/hf_20260428_193507_4286c423-2fd9-4efd-92bd-91a939453fc1.mp4"
      />
      <div
        class="pointer-events-none absolute inset-0 z-[1] bg-gradient-to-b from-white/25 via-white/10 to-white/30"
      />

      <div class="relative z-10 flex min-h-0 flex-1 flex-col">
        <HeroNavbarAuth
          :mobile-title="brandShort"
          :cta-label="ctaLabel"
          :cta-route="ctaRoute"
          :compact="dense"
        />

        <!-- 仅标题+表单区滚动；矮屏、长文案、注册多字段时不会把底部链接顶没 -->
        <div
          class="min-h-0 flex-1 overflow-y-auto overscroll-y-contain [scrollbar-gutter:stable]"
        >
          <div
            class="mx-auto flex w-full max-w-4xl flex-col items-center px-3 pb-2 pt-0 text-center sm:px-5 sm:pb-3 sm:pt-1 md:px-6 md:pb-5 md:pt-3"
          >
            <HeroBadgeRivr v-if="!dense" :text="badgeText" />

            <MotionH1
              class="mb-1 max-w-[96vw] font-normal leading-[1.15] tracking-tight text-[#5E6470] sm:mb-2 md:leading-[1.05]"
              :class="
                dense
                  ? 'text-[clamp(1.1rem,2.8vw+0.45rem,1.65rem)] md:text-[clamp(1.35rem,2vw+0.75rem,2.25rem)]'
                  : 'text-[clamp(1.35rem,3.8vw+0.65rem,3.25rem)] md:text-[clamp(1.75rem,2.5vw+1rem,5rem)]'
              "
              :initial="{ opacity: 0, scale: 0.98 }"
              :animate="{ opacity: 1, scale: 1 }"
              :transition="{ duration: 0.8, delay: 0.2 }"
            >
              {{ headline }}
            </MotionH1>

            <MotionP
              class="max-w-xl px-0.5 font-normal text-[#5E6470] opacity-90"
              :class="
                dense
                  ? 'line-clamp-2 text-[11px] leading-snug sm:text-xs sm:leading-snug md:line-clamp-none md:text-sm'
                  : 'text-xs leading-snug sm:text-sm sm:leading-relaxed md:text-base md:leading-relaxed lg:text-lg'
              "
              :initial="{ opacity: 0 }"
              :animate="{ opacity: 1 }"
              :transition="{ duration: 0.8, delay: 0.4 }"
            >
              {{ subline }}
            </MotionP>

            <MotionDiv
              class="auth-glass-panel w-full max-w-md rounded-xl border border-white/40 bg-white/45 shadow-[0_24px_80px_rgba(30,50,90,0.08)] backdrop-blur-xl sm:rounded-[1.25rem] md:rounded-[1.5rem]"
              :class="
                dense
                  ? 'mt-2 p-3 sm:mt-3 sm:p-4 md:p-5'
                  : 'mt-3 p-4 sm:mt-5 sm:p-5 md:mt-6 md:p-7'
              "
              :initial="{ opacity: 0, y: 16 }"
              :animate="{ opacity: 1, y: 0 }"
              :transition="{ duration: 0.65, delay: 0.45, ease: 'easeOut' }"
            >
              <slot />
            </MotionDiv>
          </div>
        </div>

        <footer
          class="shrink-0 border-t border-white/25 bg-white/25 px-3 py-2.5 text-center backdrop-blur-md sm:py-3 md:px-6"
          style="padding-bottom: max(0.625rem, env(safe-area-inset-bottom))"
        >
          <div
            class="flex flex-wrap items-center justify-center gap-x-2 gap-y-1 text-[11px] leading-tight text-[#5E6470]/90 sm:text-xs"
          >
            <slot name="footer" />
          </div>
        </footer>
      </div>
    </section>
  </div>
</template>

<script setup>
import { motion } from 'motion-v';
import HeroNavbarAuth from './HeroNavbarAuth.vue';
import HeroBadgeRivr from './HeroBadgeRivr.vue';

defineProps({
  brandShort: { type: String, default: 'PM' },
  badgeText: { type: String, default: '项目工作台' },
  headline: { type: String, required: true },
  subline: { type: String, required: true },
  ctaLabel: { type: String, required: true },
  ctaRoute: { type: [String, Object], required: true },
  /** 注册等多字段页：压缩 Hero 与表单区高度，尽量不出现滚动条 */
  dense: { type: Boolean, default: false },
});

const MotionH1 = motion.h1;
const MotionP = motion.p;
const MotionDiv = motion.div;
</script>
