<script setup>
import { ref } from 'vue'
import { quotes } from '../data/portfolioData'
const i = ref(0)
</script>
<template>
  <div class="card p-4">
    <h3 class="text-sm">Pit wall radio</h3>
    <p class="hand text-2xl my-2 min-h-16" aria-live="polite">"{{ quotes[i] }}"</p>
    <button class="btn text-sm" @click="i = (i + 1) % quotes.length">Next quote ↻</button>
  </div>
</template>
