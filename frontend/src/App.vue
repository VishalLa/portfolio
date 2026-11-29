<script setup>
import { ref } from 'vue'
import ScrollTrack from './components/ScrollTrack.vue'
import Navbar from './components/Navbar.vue'
import HeroTerminal from './components/HeroTerminal.vue'
import PitWallRadio from './components/PitWallRadio.vue'
import ProjectCard from './components/ProjectCard.vue'
import TireStack from './components/TireStack.vue'
import SketchGallery from './components/SketchGallery.vue'
import ChatWidget from './components/ChatWidget.vue'
import ScatterMemes from './components/ScatterMemes.vue'
import { experience, projects, margin, contact, links, finsyncDemo } from './data/portfolioData'
const meme = ref(false)
const offTrack = location.pathname !== '/'
</script>
<template>
  <main v-if="offTrack" class="min-h-screen grid place-items-center text-center p-6">
    <div class="card p-8 max-w-md">
      <h1 class="text-3xl">You went off track</h1>
      <p class="hand text-2xl my-3">5-second time penalty.</p>
      <a href="/" class="btn inline-block">Rejoin track</a>
    </div>
  </main>
  <template v-else>
    <ScrollTrack /><Navbar v-model="meme" />
    <div class="relative">
      <ScatterMemes v-if="meme" />
      <main class="mx-auto max-w-5xl px-4 py-10 space-y-16">
        <section class="grid gap-6 md:grid-cols-[1fr_16rem] items-start">
          <HeroTerminal :meme="meme" />
          <div class="space-y-6">
            <PitWallRadio />
            <p class="hand text-2xl -rotate-2">{{ meme ? margin.m : margin.c }}</p>
          </div>
        </section>
        <section id="work" class="space-y-6">
          <h2 class="text-3xl">Experience and projects</h2>
          <div class="term p-5 text-sm">
            <p class="text-emerald-400 mb-2">{{ experience.role }}</p>
            <ul class="space-y-1 list-disc pl-5"><li v-for="e in experience.items" :key="e.c">{{ meme ? e.m : e.c }}</li></ul>
          </div>
          <div class="grid gap-6 md:grid-cols-2"><ProjectCard v-for="p in projects" :key="p.name" :project="p" :meme="meme" /></div>
        </section>
        <section id="finsync" class="card p-6 space-y-4 scroll-mt-24">
          <div>
            <h2 class="text-3xl">Try FinSync</h2>
            <p class="mt-2">Use the demo account to explore saved reconciliation runs. Demo access should be limited to viewing runs.</p>
          </div>
          <dl class="grid gap-2 sm:grid-cols-[8rem_1fr]">
            <dt class="font-semibold">Username</dt>
            <dd class="font-mono">{{ finsyncDemo.username || 'Demo credentials coming soon' }}</dd>
            <dt class="font-semibold">Password</dt>
            <dd class="font-mono">{{ finsyncDemo.password || 'Demo credentials coming soon' }}</dd>
          </dl>
          <a class="btn inline-block" :href="finsyncDemo.url" target="_blank" rel="noopener noreferrer">Open FinSync in a new tab ↗</a>
        </section>
        <section id="stack" class="space-y-6"><h2 class="text-3xl">Tech stack, by tire compound</h2><TireStack /></section>
        <section id="offtrack" class="space-y-6"><h2 class="text-3xl">Off-Track</h2><SketchGallery /></section>
        <section id="contact" class="card p-6 text-center space-y-3">
          <h2 class="text-3xl">Contact</h2>
          <p>{{ meme ? contact.m : contact.c }}</p>
          <a class="btn inline-block" :href="'mailto:' + links.email">{{ links.email }}</a>
        </section>
      </main>
    </div>
    <ChatWidget />
  </template>
</template>
