<script setup lang="ts">
import { Check, ChevronDown } from '@lucide/vue'
import type { UserId } from '~/types/incidents'

defineProps<{ disabled: boolean }>()
const user = defineModel<UserId>({ required: true })
const accounts = {
  uk: { name: 'Руководитель УК', scope: 'Все точки', initials: 'УК' },
  m01: { name: 'Менеджер M01', scope: 'Точка M01', initials: 'М1' },
}
const expanded = ref(false)
const root = ref<HTMLElement>()
const trigger = ref<HTMLButtonElement>()

function close() {
  expanded.value = false
  trigger.value?.focus()
}

function dismiss(event: Event) {
  if (!root.value?.contains(event.target as Node)) expanded.value = false
}

onMounted(() => {
  document.addEventListener('pointerdown', dismiss)
  document.addEventListener('focusin', dismiss)
})
onBeforeUnmount(() => {
  document.removeEventListener('pointerdown', dismiss)
  document.removeEventListener('focusin', dismiss)
})
</script>

<template>
  <div ref="root" class="user" @keydown.esc="close">
    <button
      ref="trigger"
      class="user-button"
      :aria-expanded="expanded"
      :disabled="disabled"
      title="Сменить пользователя"
      @click="expanded = !expanded"
    >
      <span class="avatar" aria-hidden="true">{{ accounts[user].initials }}</span>
      <span class="details">
        <strong>{{ accounts[user].name }}</strong>
        <span>{{ accounts[user].scope }}</span>
      </span>
      <ChevronDown :size="17" aria-hidden="true" />
    </button>
    <div v-if="expanded" class="menu">
      <span class="menu-title">Тестовый пользователь</span>
      <button
        v-for="(account, id) in accounts"
        :key="id"
        :aria-pressed="user === id"
        :disabled="disabled"
        @click="user = id; close()"
      >
        <span class="avatar" aria-hidden="true">{{ account.initials }}</span>
        <span class="details">
          <strong>{{ account.name }}</strong>
          <span>{{ account.scope }}</span>
        </span>
        <Check v-if="user === id" :size="17" aria-hidden="true" />
      </button>
    </div>
  </div>
</template>

<style scoped>
.user { position: relative; }
.user-button, .menu button {
  display: flex;
  align-items: center;
  text-align: left;
  gap: 11px;
  border-radius: 9px;
}
.user-button > svg { margin-left: 10px; color: var(--muted); }
.user-button[aria-expanded="true"] > svg { transform: rotate(180deg); }
.avatar {
  display: grid;
  place-items: center;
  width: 39px;
  height: 39px;
  border-radius: 50%;
  color: #404ecc;
  background: #e9ecff;
  font-weight: 680;
  font-size: 14px;
}
.details { display: grid; gap: 3px; }
.details strong { font-weight: 610; font-size: 14px; }
.details span, .menu-title { color: var(--muted); font-size: 12px; }
.menu {
  position: absolute;
  top: calc(100% + 13px);
  right: 0;
  z-index: 3;
  width: 262px;
  padding: 7px;
  background: white;
  border-radius: 14px;
  border: 1px solid var(--border);
  box-shadow: 0 12px 40px #1822481a;
}
.menu-title { display: block; padding: 8px 10px; }
.menu button { width: 100%; padding: 10px; }
.menu button:hover, .menu button[aria-pressed="true"] { background: #f5f7ff; }
.menu svg { margin-left: auto; color: var(--accent); }
.user-button:hover strong { color: var(--accent); }

@media (max-width: 580px) {
  .user-button { gap: 7px; }
  .user-button .avatar { display: none; }
  .user-button > svg { margin-left: 0; }
  .user-button strong { font-size: 13px; }
}
</style>
