<script setup>
import { ref } from 'vue'
import { polaroids } from '../data/portfolioData'
const open = ref(null)
</script>
<template>
  <div class="grid gap-8 md:grid-cols-3">
    <button v-for="p in polaroids" :key="p.caption" class="card p-3 pb-5 text-left" :style="{ rotate: p.tilt + 'deg' }" @click="open = p" :aria-label="p.caption">
      <img v-if="p.src" :src="p.src" :alt="p.caption" class="w-full aspect-square object-contain bg-zinc-100" />
      <div v-else class="w-full aspect-square bg-zinc-100 grid place-items-center hand text-xl">Hand-drawn sketch coming soon</div>
      <p class="hand text-xl mt-3 leading-tight">{{ p.caption }}</p>
    </button>
  </div>
  <div v-if="open" class="fixed inset-0 z-50 bg-black/70 grid place-items-center p-4" @click="open = null" @keydown.esc="open = null" role="dialog" aria-modal="true">
    <div class="card p-4 max-w-md w-full" @click.stop>
      <img v-if="open.src" :src="open.src" :alt="open.caption" class="w-full max-h-[60vh] object-contain" />
      <p class="hand text-2xl mt-3">{{ open.caption }}</p>
      <button class="btn mt-3" @click="open = null" autofocus>Close</button>
    </div>
  </div>
</template>
