<script setup>
import { ref, nextTick } from 'vue'
import { mockAnswers } from '../data/portfolioData'
const API = import.meta.env.VITE_API_URL
const open = ref(false), sarcastic = ref(false), busy = ref(false), input = ref(''), box = ref(null)
const sid = crypto.randomUUID()
const msgs = ref([{ role: 'assistant', content: "Hi, I'm Mini-Vishal. Ask about my projects, skills or availability." }])

async function send() {
  const text = input.value.trim().slice(0, 440)
  if (!text || busy.value) return
  input.value = ''
  const history = msgs.value.slice(1).slice(-10)
  msgs.value.push({ role: 'user', content: text })
  busy.value = true
  let answer
  try {
    if (!API) throw new Error('no api')
    const message = sarcastic.value ? `Answer in a playful, sarcastic, meme-friendly tone: ${text}` : text
    const r = await fetch(`${API}/chat`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ message, history, session_id: sid }) })
    if (!r.ok) throw new Error(String(r.status))
    answer = (await r.json()).answer
  } catch {
    const pool = mockAnswers[sarcastic.value ? 'sarcastic' : 'professional']
    answer = pool[Math.floor(Math.random() * pool.length)]
  }
  msgs.value.push({ role: 'assistant', content: answer })
  busy.value = false
  await nextTick(); box.value.scrollTop = box.value.scrollHeight
}
</script>
<template>
  <div class="fixed bottom-4 right-4 z-40">
    <button v-if="!open" class="btn" @click="open = true">Ask Mini-Vishal</button>
    <section v-else class="term w-[min(92vw,22rem)] flex flex-col h-[28rem]" aria-label="Chat with Mini-Vishal">
      <header class="flex items-center justify-between px-3 py-2 border-b border-slate-700 text-sm">
        <span>Mini-Vishal</span>
        <label class="flex items-center gap-1 text-xs"><input type="checkbox" v-model="sarcastic" class="accent-yellow-400" />{{ sarcastic ? 'Sarcastic' : 'Professional' }}</label>
        <button @click="open = false" aria-label="Close chat">✕</button>
      </header>
      <div ref="box" class="flex-1 overflow-y-auto p-3 space-y-2 text-sm" aria-live="polite">
        <p v-for="(m, i) in msgs" :key="i" :class="m.role === 'user' ? 'text-right text-yellow-300' : 'text-slate-200'">{{ m.content }}</p>
        <p v-if="busy" class="text-slate-400">We are checking...</p>
      </div>
      <form class="flex gap-2 p-2 border-t border-slate-700" @submit.prevent="send">
        <input v-model="input" maxlength="440" placeholder="Ask a question" class="flex-1 bg-slate-800 px-2 py-1 rounded text-sm" />
        <button class="btn !py-1 text-slate-900 text-sm">Send</button>
      </form>
    </section>
  </div>
</template>
