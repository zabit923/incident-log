import type { Incident, UserId } from '~/types/incidents'

export function useIncidents() {
  const { apiBase } = useRuntimeConfig().public
  const user = ref<UserId>(sessionStorage.getItem('demo-user') === 'm01' ? 'm01' : 'uk')
  const incidents = ref<Incident[]>([])
  const pendingId = ref('')
  const loading = ref(false)
  const lastSync = ref('')
  const error = ref('')
  const offline = ref(false)
  const busy = computed(() => loading.value || !!pendingId.value)

  function requestOptions() {
    return { baseURL: apiBase, headers: { 'X-Demo-User': user.value }, retry: 0, timeout: 8000 }
  }

  function syncTime() {
    return new Date().toLocaleTimeString('ru', { hour: '2-digit', minute: '2-digit', timeZone: 'Europe/Moscow' })
  }

  async function refresh() {
    if (busy.value) return
    loading.value = true
    error.value = ''
    try {
      incidents.value = await $fetch<Incident[]>('/api/incidents/', requestOptions())
      lastSync.value = syncTime()
      offline.value = false
    }
    catch {
      offline.value = true
      error.value = 'Не удалось загрузить инциденты. Проверьте подключение к серверу.'
    }
    finally {
      loading.value = false
    }
  }

  async function advance({ incident }: { incident: Incident }) {
    if (!incident.next_status || busy.value) return
    pendingId.value = incident.id
    error.value = ''
    try {
      const updated = await $fetch<Incident>(`/api/incidents/${encodeURIComponent(incident.id)}/`, {
        ...requestOptions(),
        method: 'PATCH',
        body: { status: incident.next_status },
      })
      incidents.value = incidents.value.map(row => row.id === updated.id ? updated : row)
      lastSync.value = syncTime()
    }
    catch (cause) {
      const { data, statusCode } = cause as { data?: { status?: string[], detail?: string }, statusCode?: number }
      offline.value = !statusCode || statusCode >= 500
      const reason = data?.status?.[0] || data?.detail || 'Не удалось изменить статус. Обновите список.'
      error.value = `${incident.id}: ${reason}`
    }
    finally {
      pendingId.value = ''
    }
  }

  watch(user, () => {
    sessionStorage.setItem('demo-user', user.value)
    incidents.value = []
    lastSync.value = ''
    refresh()
  })

  onMounted(refresh)

  return { user, incidents, loading, busy, pendingId, lastSync, error, offline, refresh, advance }
}
