<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { api, apiErrorMessage } from '@/api/client'

interface Profile {
  email: string
  is_active: boolean
  activation_key: string | null
  activation_key_expires: string | null
  created_at: string
  updated_at: string
}

const profile = ref<Profile | null>(null)
const loading = ref(true)
const snackbar = ref(false)
const snackbarText = ref('')
const snackbarColor = ref<'success' | 'error'>('success')

const pwdDialog = ref(false)
const oldPassword = ref('')
const newPassword = ref('')
const newPasswordConfirm = ref('')
const pwdLoading = ref(false)

async function loadProfile() {
  loading.value = true
  try {
    const { data } = await api.get<Profile>('/api/profile/')
    profile.value = data
  } catch (e) {
    snackbarText.value = apiErrorMessage(e)
    snackbarColor.value = 'error'
    snackbar.value = true
  } finally {
    loading.value = false
  }
}

async function refreshKey() {
  try {
    const { data } = await api.post<{ detail: string }>('/api/profile/refresh-key/')
    snackbarText.value = data.detail
    snackbarColor.value = 'success'
    snackbar.value = true
    await loadProfile()
  } catch (e) {
    snackbarText.value = apiErrorMessage(e)
    snackbarColor.value = 'error'
    snackbar.value = true
  }
}

async function changePassword() {
  pwdLoading.value = true
  try {
    const { data } = await api.put<{ detail: string }>('/api/profile/change-password/', {
      old_password: oldPassword.value,
      new_password: newPassword.value,
      new_password_confirm: newPasswordConfirm.value,
    })
    snackbarText.value = data.detail
    snackbarColor.value = 'success'
    snackbar.value = true
    pwdDialog.value = false
    oldPassword.value = ''
    newPassword.value = ''
    newPasswordConfirm.value = ''
  } catch (e) {
    snackbarText.value = apiErrorMessage(e)
    snackbarColor.value = 'error'
    snackbar.value = true
  } finally {
    pwdLoading.value = false
  }
}

onMounted(loadProfile)
</script>

<template>
  <v-container>
    <v-row justify="center">
      <v-col cols="12" md="8" lg="6">
        <v-card rounded="lg" elevation="2">
          <v-card-title class="text-h6">Личный кабинет</v-card-title>
          <v-card-text>
            <v-progress-linear v-if="loading" indeterminate class="mb-4" />
            <template v-else-if="profile">
              <v-list density="comfortable">
                <v-list-item title="Email" :subtitle="profile.email" />
                <v-list-item title="Активен" :subtitle="profile.is_active ? 'да' : 'нет'" />
                <v-list-item
                  title="Ключ активации"
                  :subtitle="profile.activation_key || '— (использован или не выдан)'"
                />
                <v-list-item
                  v-if="profile.activation_key_expires"
                  title="Ключ действителен до"
                  :subtitle="profile.activation_key_expires"
                />
              </v-list>
              <div class="d-flex flex-wrap ga-2 mt-4">
                <v-btn color="primary" variant="elevated" @click="refreshKey">Обновить ключ</v-btn>
                <v-btn color="secondary" variant="tonal" @click="pwdDialog = true">Сменить пароль</v-btn>
              </div>
            </template>
          </v-card-text>
        </v-card>
      </v-col>
    </v-row>

    <v-dialog v-model="pwdDialog" max-width="480">
      <v-card>
        <v-card-title>Смена пароля</v-card-title>
        <v-card-text>
          <v-text-field v-model="oldPassword" label="Текущий пароль" type="password" autocomplete="current-password" />
          <v-text-field v-model="newPassword" label="Новый пароль" type="password" autocomplete="new-password" />
          <v-text-field
            v-model="newPasswordConfirm"
            label="Повтор нового пароля"
            type="password"
            autocomplete="new-password"
          />
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="pwdDialog = false">Отмена</v-btn>
          <v-btn color="primary" :loading="pwdLoading" @click="changePassword">Сохранить</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <v-snackbar v-model="snackbar" :color="snackbarColor" timeout="4000">
      {{ snackbarText }}
    </v-snackbar>
  </v-container>
</template>