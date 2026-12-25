<script setup lang="ts">
import { ArrowDown, ArrowRight, ArrowUp, ArrowUpDown, Check, LoaderCircle, MapPin } from '@lucide/vue'
import { statusLabels, type Incident } from '~/types/incidents'

const props = defineProps<{ rows: Incident[], pendingId: string, busy: boolean }>()
defineEmits<{ advance: [incident: Incident] }>()

const columns = [
  { key: 'id', label: 'ID' },
  { key: 'title', label: 'Инцидент' },
  { key: 'outlet_id', label: 'Точка' },
  { key: 'priority', label: 'Приоритет' },
  { key: 'status', label: 'Статус' },
  { key: 'updated_at', label: 'Обновлён' },
] as const
type SortKey = typeof columns[number]['key']
const sortKey = ref<SortKey>('id')
const ascending = ref(true)
const statusOrder = Object.keys(statusLabels)
const sorted = computed(() => {
  const key = sortKey.value
  const direction = ascending.value ? 1 : -1
  return [...props.rows].sort((a, b) => {
    if (key === 'status') return direction * (statusOrder.indexOf(a.status) - statusOrder.indexOf(b.status))
    return direction * a[key].localeCompare(b[key], 'ru')
  })
})

function sort({ key }: { key: SortKey }) {
  ascending.value = sortKey.value === key ? !ascending.value : key !== 'updated_at'
  sortKey.value = key
}

const date = new Intl.DateTimeFormat('ru', { day: 'numeric', month: 'short', timeZone: 'Europe/Moscow' })
const time = new Intl.DateTimeFormat('ru', { hour: '2-digit', minute: '2-digit', timeZone: 'Europe/Moscow' })
const fullDate = new Intl.DateTimeFormat('ru', { dateStyle: 'medium', timeStyle: 'medium', timeZone: 'Europe/Moscow' })
const priorityBars = { S1: 3, S2: 2, S3: 1 }
</script>

<template>
  <table aria-label="Список инцидентов">
    <thead>
      <tr>
        <th
          v-for="col in columns"
          :key="col.key"
          scope="col"
          :aria-sort="sortKey === col.key ? (ascending ? 'ascending' : 'descending') : undefined"
        >
          <button @click="sort({ key: col.key })">
            {{ col.label }}
            <component
              :is="sortKey !== col.key ? ArrowUpDown : ascending ? ArrowUp : ArrowDown"
              :size="14"
              aria-hidden="true"
            />
          </button>
        </th>
        <th scope="col" class="action">Действие</th>
      </tr>
    </thead>
    <tbody>
      <tr v-for="incident in sorted" :key="incident.id">
        <td class="code">{{ incident.id }}</td>
        <th scope="row" class="title">{{ incident.title }}</th>
        <td class="outlet">
          <span><MapPin :size="16" aria-hidden="true" />{{ incident.outlet_id }}</span>
        </td>
        <td class="priority">
          <span>
            <span class="bars" :class="incident.priority" aria-hidden="true">
              <i v-for="i in 3" :key="i" :class="{ filled: i <= priorityBars[incident.priority] }" />
            </span>
            {{ incident.priority }}
          </span>
        </td>
        <td class="status">
          <span :class="incident.status">{{ statusLabels[incident.status] }}</span>
        </td>
        <td class="date">
          <time
            :datetime="incident.updated_at"
            :title="'Создан ' + fullDate.format(new Date(incident.created_at)) + ' · Обновлён ' + fullDate.format(new Date(incident.updated_at))"
          >{{ date.format(new Date(incident.updated_at)) }}, {{ time.format(new Date(incident.updated_at)) }}</time>
        </td>
        <td class="action">
          <button
            v-if="incident.next_status"
            class="advance"
            :class="{ resolve: incident.next_status === 'resolved' }"
            :disabled="busy"
            @click="$emit('advance', incident)"
          >
            <template v-if="pendingId === incident.id">
              <LoaderCircle class="spin" :size="16" aria-hidden="true" /> Сохраняем
            </template>
            <template v-else-if="incident.next_status === 'in_progress'">
              Взять в работу <ArrowRight :size="16" aria-hidden="true" />
            </template>
            <template v-else>
              Завершить <Check :size="16" aria-hidden="true" />
            </template>
          </button>
          <span v-else class="dash" aria-label="Нет доступных действий">—</span>
        </td>
      </tr>
    </tbody>
  </table>
</template>

<style scoped>
table { width: 100%; border-collapse: collapse; text-align: left; }
th, td { padding: 0 15px; }
tr > :first-child { padding-left: 25px; }
tr > :last-child { padding-right: 25px; }
thead { background: #f8f9fc; border-block: 1px solid var(--border); }
thead th, thead button { font-size: 13px; font-weight: 550; color: #606c83; }
thead button { display: flex; align-items: center; gap: 6px; height: 48px; }
thead svg { opacity: 0; }
th[aria-sort] svg, th:hover svg, th:focus-within svg { opacity: 1; }
thead button:hover, th[aria-sort] svg { color: var(--accent); }
tbody tr { border-bottom: 1px solid var(--border); transition: background .15s; }
tbody tr:hover { background: #fafbff; }
tbody td, .title {
  color: #37445d;
  height: 81px;
  font-size: 14px;
  font-weight: 490;
  white-space: nowrap;
}
.title {
  color: var(--text);
  width: 28%;
  font-size: 15px;
  font-weight: 570;
  white-space: normal;
  overflow-wrap: anywhere;
  line-height: 1.45;
  padding-block: 12px;
}
.code, .date { color: var(--muted); font-variant-numeric: tabular-nums; }
.code { font-weight: 540; }
.date { font-weight: 430; font-size: 13px; }
.outlet > span, .priority > span, .status > span { display: inline-flex; align-items: center; gap: 7px; vertical-align: middle; }
.outlet svg { color: #8390a5; }
.priority { font-weight: 580; }
.bars { display: inline-flex; align-items: end; gap: 2px; height: 14px; }
.bars i { width: 4px; background: #dce2ed; height: 6px; border-radius: 1.2px; }
.bars i:nth-child(2) { height: 10px; }
.bars i:nth-child(3) { height: 14px; }
.bars .filled { background: currentColor; }
.S1 { color: #f05559; }
.S2 { color: #f3a322; }
.S3 { color: #5191ef; }
.status > span { border-radius: 20px; font-size: 13px; font-weight: 540; padding: 6px 11px; }
.status > span::before { content: ''; width: 7px; height: 7px; border-radius: 50%; background: var(--dot); }
.open { background: #fff1e5; color: #b4510c; --dot: #f7852e; }
.in_progress { background: #eaf2ff; color: #2764c9; --dot: #438afa; }
.resolved { background: #e3f7ef; color: #087c56; --dot: #17b17e; }
.action { text-align: right; }
.advance {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  width: 149px;
  min-height: 37px;
  border-radius: 9px;
  font-size: 13px;
  font-weight: 560;
  background: var(--accent);
  border: 1px solid var(--accent);
  color: white;
  transition: background .15s, border-color .15s;
}
.advance:hover:not(:disabled) { background: #3143d6; border-color: #3143d6; }
.advance:disabled { opacity: .6; }
.resolve { background: white; border-color: #cdd4f8; color: var(--accent); }
.resolve:hover:not(:disabled) { background: #eff1ff; border-color: #a7b0f3; }
.dash { display: inline-block; text-align: center; color: #99a4b9; width: 149px; }

@media (max-width: 1130px) {
  th, td { padding-inline: 9px; }
  tr > :first-child { padding-left: 18px; }
  tr > :last-child { padding-right: 18px; }
  .title { width: 25%; font-size: 14px; }
  .advance, .dash { width: 137px; }
}
@media (max-width: 940px) {
  table, tbody { display: block; }
  thead { display: none; }
  tbody { border-top: 1px solid var(--border); }
  tbody tr {
    display: grid;
    grid-template-columns: auto auto 1fr auto;
    grid-template-areas: "code outlet priority status" "title title title title" "date date date action";
    align-items: center;
    gap: 13px 15px;
    padding: 17px 20px;
  }
  tbody td, .title, tr > :first-child, tr > :last-child { height: auto; padding: 0; }
  .title { grid-area: title; font-size: 16px; width: auto; }
  .outlet { grid-area: outlet; }
  .priority { grid-area: priority; }
  .status { grid-area: status; text-align: right; }
  .code { grid-area: code; }
  .date { grid-area: date; }
  .action { grid-area: action; }
  .dash { display: none; }
}
@media (max-width: 480px) {
  tbody tr { padding: 16px; gap: 12px 10px; }
  tbody td { font-size: 13px; }
  .status > span { font-size: 12px; padding: 5px 9px; }
  .outlet > span, .priority > span { gap: 5px; }
  .date { font-size: 12px; }
}
@media (max-width: 370px) {
  tbody tr { grid-template-columns: auto auto 1fr auto; gap: 10px 6px; padding-inline: 11px; }
  .outlet svg { display: none; }
}
</style>
