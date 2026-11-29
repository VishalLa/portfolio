<script setup>
import { ref } from 'vue'
const i = ref(0)
const quotes = [
  { text: 'Must be the water.', image: '/pit-wall/mustbewater.avif' },
  { text: 'Simply lovely.', image: '' },
  { text: 'GP2 engine! GP2!', image: '/pit-wall/gp2-engine.jpg' },
  { text: 'El Plan.', image: '/pit-wall/el-plan.jpg' },
  { text: 'All the time you have to leave-a the space!', image: '/pit-wall/all-the-time-you-have-to-leave-the-saoce.gif' },
  { text: "You give me job i give you this", image: '/pit-wall/you-give-me-job-i-give-you-this.webp' },
  { text: 'We are checking...', image: '/pit-wall/we-are-checking.png' },
  { text: 'This is fine. (the dog, mid-deploy)', image: '/pit-wall/this-is-fine.jpg' },
  { text: 'Works on my machine.', image: '/pit-wall/it-works-on-my-machine.jpg' },
  { text: 'FinSync is one of the biggest projects I have worked on.', image: '' },
  // { text: 'AI is just if-else statements.', image: '' },
]
</script>
<template>
  <div class="card p-4">
    <h3 class="text-sm">Pit wall radio</h3>
    <img v-if="quotes[i].image" :src="quotes[i].image" :alt="quotes[i].text" class="w-full h-36 my-2 object-contain bg-zinc-100" />
    <p class="hand text-2xl my-2 min-h-16" aria-live="polite">"{{ quotes[i].text }}"</p>
    <button class="btn text-sm" @click="i = (i + 1) % quotes.length">Next quote ↻</button>
  </div>
</template>
