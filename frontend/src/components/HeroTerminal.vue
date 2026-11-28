<script setup>
import { hero, links } from '../data/portfolioData'
defineProps({ meme: Boolean })
const API = import.meta.env.VITE_API_URL || ''
</script>
<template>
  <div class="term">
    <div class="dots"></div>
    <div class="p-5 pt-1 space-y-2">
      <p class="text-emerald-400">$ whoami</p>
      <h1 class="text-4xl sm:text-5xl text-white">{{ hero.name }}</h1>
      <p class="text-yellow-300">{{ meme ? hero.title.m : hero.title.c }}</p>
      <p class="text-slate-300 max-w-xl">{{ meme ? hero.sub.m : hero.sub.c }}</p>
      <div class="flex flex-wrap gap-3 pt-3 text-slate-900">
        <a class="btn" :href="API + '/get-resume'">{{ meme ? hero.cta.m : hero.cta.c }}</a>
        <a class="btn !bg-white" :href="links.github" target="_blank" rel="noopener">GitHub</a>
        <a class="btn !bg-white" :href="links.linkedin" target="_blank" rel="noopener">LinkedIn</a>
        <a class="btn !bg-white" :href="links.kaggle" target="_blank" rel="noopener">Kaggle</a>
      </div>
    </div>
  </div>
</template>
