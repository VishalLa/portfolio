<script setup>
import { finsyncDemo } from '../data/portfolioData'
const meme = defineModel()
</script>
<template>
  <nav class="sticky top-1.5 z-40 mx-auto max-w-5xl mt-4 card flex items-center justify-between px-4 py-2">
    <strong>VL</strong>
    <div class="hidden sm:flex gap-4 text-sm font-medium">
      <a href="#work">Work</a><a :href="finsyncDemo.url" target="_blank" rel="noopener noreferrer">FinSync ↗</a><a href="#stack">Stack</a><a href="#offtrack">Off-Track</a><a href="#contact">Contact</a>
    </div>
    <label class="flex items-center gap-2 text-sm cursor-pointer">
      <span>{{ meme ? 'Meme mode' : 'Corporate mode' }}</span>
      <input type="checkbox" role="switch" v-model="meme" class="w-5 h-5 accent-yellow-400" />
    </label>
  </nav>
</template>
