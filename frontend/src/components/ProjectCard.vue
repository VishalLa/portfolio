<script setup>
defineProps({ project: Object, meme: Boolean })
</script>
<template>
  <article class="card p-5 flex flex-col gap-3" :class="meme ? 'bg-yellow-100' : ''">
    <h3 class="text-xl">{{ project.name }}</h3>
    <p>{{ meme ? project.m : project.c }}</p>
    <ul class="flex flex-wrap gap-2 text-xs font-mono">
      <li v-for="t in project.tech" :key="t" class="border border-zinc-900 px-2 py-0.5">{{ t }}</li>
    </ul>
    <a :href="project.url" target="_blank" rel="noopener" class="underline font-medium mt-auto">View on GitHub</a>
  </article>
</template>
