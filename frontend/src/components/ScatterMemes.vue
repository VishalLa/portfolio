<script setup>
const memes = [
  { src: '/scatter/plese-hire-me.webp', quote: 'Please hire me.', side: 'left', top: '5%', rotate: '-8deg' },
  { src: '/scatter/good-job.webp', quote: 'Good job!', side: 'right', top: '19%', rotate: '5deg' },
  { src: '/scatter/hah.webp', quote: 'Haha.', side: 'left', top: '33%', rotate: '4deg' },
  { src: '/scatter/what.webp', quote: 'What?', side: 'right', top: '47%', rotate: '-6deg' },
  { src: '/scatter/bep-boop.webp', quote: 'Beep boop.', side: 'left', top: '61%', rotate: '-4deg' },
  { src: '/scatter/copy-code.webp', quote: 'Copy code.', side: 'right', top: '75%', rotate: '7deg' },
  { src: '/scatter/let-me.webp', quote: 'Let me...', side: 'left', top: '89%', rotate: '0deg' },
]
</script>

<template>
  <div class="mx-auto grid max-w-5xl grid-cols-4 gap-2 px-4 pb-2 xl:hidden" aria-hidden="true">
    <figure
      v-for="meme in memes"
      :key="`mobile-${meme.src}`"
      class="min-w-0 rounded-lg border border-dashed border-zinc-400 bg-white/80 p-1 text-center"
    >
      <img :src="meme.src" alt="" class="h-14 w-full object-contain" />
      <figcaption class="hand truncate text-xs">{{ meme.quote }}</figcaption>
    </figure>
  </div>
  <div class="absolute inset-0 z-20 hidden pointer-events-none xl:block" aria-hidden="true">
    <figure
      v-for="meme in memes"
      :key="meme.src"
      class="absolute w-28"
      :style="{
        top: meme.top,
        left: meme.side === 'left' ? 'calc(50% - 32rem - 8rem)' : undefined,
        right: meme.side === 'right' ? 'calc(50% - 32rem - 8rem)' : undefined,
        rotate: meme.rotate,
      }"
    >
      <img :src="meme.src" :alt="meme.quote" class="w-full max-h-32 object-contain drop-shadow-md" />
      <figcaption class="hand mt-1 text-center text-sm">{{ meme.quote }}</figcaption>
    </figure>
  </div>
</template>
