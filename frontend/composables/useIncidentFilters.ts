import type { Ref } from 'vue'
import type { Incident, Priority, Status } from '~/types/incidents'

export function useIncidentFilters({ incidents }: { incidents: Ref<Incident[]> }) {
  const search = ref('')
  const outlet = ref('')
  const priority = ref<Priority | ''>('')
  const status = ref<Status | ''>('')

  const filtered = computed(() => !!(search.value || outlet.value || priority.value || status.value))
  const outlets = computed(() => [...new Set(incidents.value.map(row => row.outlet_id))].sort())
  const rows = computed(() => {
    const term = search.value.toLowerCase().trim()
    return incidents.value.filter(row =>
      (!status.value || row.status === status.value)
      && (!priority.value || row.priority === priority.value)
      && (!outlet.value || row.outlet_id === outlet.value)
      && (!term || row.title.toLowerCase().includes(term) || row.id.toLowerCase().includes(term)),
    )
  })

  function clearFilters() {
    search.value = ''
    outlet.value = ''
    priority.value = ''
    status.value = ''
  }

  return { search, outlet, priority, status, filtered, outlets, rows, clearFilters }
}
