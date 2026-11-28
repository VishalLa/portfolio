<script setup>
import { tires } from '../data/portfolioData'
</script>
<template>
  <div class="grid gap-6 md:grid-cols-3">
    <section v-for="t in tires" :key="t.name" class="card p-5">
      <div class="w-16 h-16 rounded-full border-[6px] border-zinc-900 grid place-items-center font-bold mb-3" :class="t.cls">{{ t.name[0] }}</div>
      <h3 class="text-lg">{{ t.name }}</h3>
      <p class="hand text-xl mb-2">{{ t.note }}</p>
      <ul class="flex flex-wrap gap-2 text-xs font-mono">
        <li v-for="s in t.skills" :key="s" class="border border-zinc-900 px-2 py-0.5 bg-zinc-50">{{ s }}</li>
      </ul>
    </section>
  </div>
</template>
