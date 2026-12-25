<script setup lang="ts">
import {
  ChartNoAxesColumn, ChevronDown, CircleAlert, CircleDot, Clock3, Inbox,
  RefreshCw, RotateCcw, Search, Store, X,
} from '@lucide/vue'
import { statusLabels } from '~/types/incidents'

const {
  user, incidents, loading, busy, pendingId, lastSync, error, offline, refresh, advance,
} = useIncidents()
const {
  search, outlet, priority, status, filtered, outlets, rows, clearFilters,
} = useIncidentFilters({ incidents })

watch(user, clearFilters)
</script>

<template>
  <div>
    <header class="topbar">
      <div class="container bar-inner">
        <img class="brand" src="/logo.svg" width="40" height="40" alt="">
        <span class="connection" :class="{ offline, connecting: loading }">
          {{ loading ? 'Подключение' : offline ? 'Нет связи' : 'Подключено' }}
        </span>
        <UserSwitcher v-model="user" :disabled="busy" />
      </div>
    </header>

    <main class="container">
      <div class="heading">
        <h1>Журнал инцидентов</h1>
        <div class="sync">
          <span v-if="lastSync">Обновлено в {{ lastSync }}</span>
          <button class="refresh" :disabled="busy" aria-label="Обновить список" @click="refresh">
            <RefreshCw :size="16" :class="{ spin: loading }" aria-hidden="true" />
            <span>Обновить</span>
          </button>
        </div>
      </div>

      <StatusSummary v-model="status" :incidents="incidents" :loaded="!!lastSync" />

      <div v-if="error" class="error" role="alert">
        <CircleAlert :size="19" aria-hidden="true" />
        <span>{{ error }}</span>
        <button :disabled="busy" @click="refresh">Обновить</button>
      </div>

      <section class="panel" aria-label="Журнал" :aria-busy="busy">
        <div class="toolbar" role="search" aria-label="Фильтры инцидентов">
          <div class="field search">
            <Search :size="18" aria-hidden="true" />
            <input v-model="search" type="search" aria-label="Поиск по ID или названию" placeholder="Поиск по ID или названию">
            <button v-if="search" aria-label="Очистить поиск" @click="search = ''">
              <X :size="15" aria-hidden="true" />
            </button>
          </div>
          <label class="field" :class="{ active: outlet }">
            <Store :size="17" aria-hidden="true" />
            <select v-model="outlet" aria-label="Точка">
              <option value="">Все точки</option>
              <option v-for="id in outlets" :key="id" :value="id">{{ id }}</option>
            </select>
            <ChevronDown :size="16" aria-hidden="true" />
          </label>
          <label class="field" :class="{ active: priority }">
            <ChartNoAxesColumn :size="18" aria-hidden="true" />
            <select v-model="priority" aria-label="Приоритет">
              <option value="">Все приоритеты</option>
              <option v-for="p in ['S1', 'S2', 'S3']" :key="p" :value="p">{{ p }}</option>
            </select>
            <ChevronDown :size="16" aria-hidden="true" />
          </label>
          <label class="field" :class="{ active: status }">
            <CircleDot :size="17" aria-hidden="true" />
            <select v-model="status" aria-label="Статус">
              <option value="">Все статусы</option>
              <option v-for="(label, value) in statusLabels" :key="value" :value="value">{{ label }}</option>
            </select>
            <ChevronDown :size="16" aria-hidden="true" />
          </label>
          <button class="reset" :disabled="!filtered" @click="clearFilters">
            <RotateCcw :size="16" aria-hidden="true" />Сбросить
          </button>
        </div>

        <IncidentTable
          v-if="rows.length"
          :rows="rows"
          :pending-id="pendingId"
          :busy="busy || !!error"
          @advance="advance({ incident: $event })"
        />
        <div v-else class="empty" role="status">
          <template v-if="loading">
            <RefreshCw class="spin" :size="25" aria-hidden="true" /> Загрузка инцидентов…
          </template>
          <template v-else-if="!lastSync && error">
            <CircleAlert :size="30" aria-hidden="true" /> Данные недоступны
          </template>
          <template v-else>
            <Inbox :size="34" aria-hidden="true" />
            {{ filtered ? 'Ничего не найдено' : 'Инцидентов пока нет' }}
            <button v-if="filtered" @click="clearFilters">Сбросить фильтры</button>
          </template>
        </div>

        <footer class="panel-footer">
          <span aria-live="polite">{{ lastSync ? `Показано ${rows.length} из ${incidents.length}` : 'Нет данных' }}</span>
          <span><Clock3 :size="14" aria-hidden="true" /> Время по Москве</span>
        </footer>
      </section>
    </main>
  </div>
</template>
