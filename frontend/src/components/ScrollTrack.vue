<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
const p = ref(0)
const on = () => { const h = document.documentElement; p.value = (h.scrollTop / Math.max(1, h.scrollHeight - h.clientHeight)) * 100 }
onMounted(() => addEventListener('scroll', on, { passive: true }))
onUnmounted(() => removeEventListener('scroll', on))
</script>
<template>
  <div class="fixed top-0 left-0 w-full h-1.5 bg-zinc-200 z-50" aria-hidden="true">
    <div class="h-full bg-red-500" :style="{ width: p + '%' }"></div>
    <span class="absolute -top-1 text-lg" :style="{ left: `calc(${p}% - 14px)`, transform: 'scaleX(-1)' }">🏎️</span>
  </div>
</template>
