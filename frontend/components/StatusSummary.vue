<script setup lang="ts">
import { CircleAlert, CircleCheckBig, Clock3, Layers } from '@lucide/vue'
import type { Incident, Status } from '~/types/incidents'

const props = defineProps<{ incidents: Incident[], loaded: boolean }>()
const selected = defineModel<Status | ''>({ required: true })
const cards = [
  { value: '', label: 'Всего инцидентов', icon: Layers },
  { value: 'open', label: 'Открыты', icon: CircleAlert },
  { value: 'in_progress', label: 'В работе', icon: Clock3 },
  { value: 'resolved', label: 'Решены', icon: CircleCheckBig },
] as const

const counts = computed(() => {
  const values = { '': props.incidents.length, open: 0, in_progress: 0, resolved: 0 }
  for (const incident of props.incidents) values[incident.status]++
  return values
})
</script>

<template>
  <section class="summary" aria-label="Инциденты по статусам">
    <button
      v-for="card in cards"
      :key="card.value"
      class="metric"
      :class="card.value"
      :aria-pressed="selected === card.value"
      @click="selected = selected === card.value ? '' : card.value"
    >
      <span class="metric-icon">
        <component :is="card.icon" :size="22" aria-hidden="true" />
      </span>
      <span class="metric-label">{{ card.label }}</span>
      <strong>{{ loaded ? counts[card.value] : '—' }}</strong>
    </button>
  </section>
</template>

<style scoped>
.summary { display: grid; grid-template-columns: repeat(4, 1fr); gap: 18px; }
.metric {
  position: relative;
  text-align: left;
  padding: 22px 24px;
  background: white;
  border-radius: 16px;
  box-shadow: inset 0 0 0 1px var(--border), 0 2px 3px #16244304;
  transition: box-shadow .16s, transform .16s;
}
.metric:hover {
  box-shadow: inset 0 0 0 1px #bcc5f9, 0 3px 8px #27388a0f;
  transform: translateY(-1px);
}
.metric-label {
  display: block;
  font-size: 14px;
  font-weight: 520;
  color: #58647c;
  line-height: 22px;
}
.metric strong {
  display: block;
  margin-top: 12px;
  font-size: 36px;
  font-weight: 660;
  line-height: 41px;
  letter-spacing: -.045em;
}
.metric-icon {
  display: grid;
  place-items: center;
  position: absolute;
  right: 21px;
  top: 21px;
  width: 42px;
  height: 42px;
  border-radius: 13px;
  background: #eef0ff;
  color: var(--accent);
}
.open .metric-icon { background: #fff1e6; color: #ed791e; }
.in_progress .metric-icon { background: #eaf2ff; color: #367ff4; }
.resolved .metric-icon { background: #e3f8f0; color: #0eab77; }
.metric[aria-pressed="true"] {
  color: white;
  background: linear-gradient(115deg, #4054e4, #5862f3);
  box-shadow: 0 3px 8px #4054e41a;
}
.metric[aria-pressed="true"] .metric-label { color: white; }
.metric[aria-pressed="true"] .metric-icon { background: #ffffff25; color: white; }
@media (max-width: 1040px) {
  .summary { gap: 12px; }
  .metric { padding: 18px; }
  .metric-icon { top: auto; bottom: 18px; right: 18px; width: 36px; height: 36px; }
  .metric strong { font-size: 32px; }
}
@media (max-width: 720px) {
  .summary { grid-template-columns: repeat(2, 1fr); gap: 10px; }
  .metric { padding: 14px 16px; border-radius: 13px; }
  .metric-label { font-size: 13px; }
  .metric strong { font-size: 28px; line-height: 34px; margin-top: 5px; }
  .metric-icon { right: 15px; bottom: 14px; width: 32px; height: 32px; border-radius: 10px; }
  .metric-icon svg { width: 19px; }
}
@media (max-width: 355px) {
  .metric { padding-inline: 11px; }
  .metric-label { font-size: 12px; }
}
</style>
