<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { api, apiErrorMessage } from '@/api/client'

const router = useRouter()
const email = ref('')
const password = ref('')
const passwordConfirm = ref('')
const loading = ref(false)
const message = ref('')
const alertType = ref<'success' | 'error' | 'info'>('info')

async function submit() {
  message.value = ''
  loading.value = true
  try {
    const { data } = await api.post('/api/register/', {
      email: email.value,
      password: password.value,
      password_confirm: passwordConfirm.value,
    })
    message.value = data.detail || 'Готово'
    alertType.value = 'success'
    setTimeout(() => router.push('/login'), 1500)
  } catch (e) {
    message.value = apiErrorMessage(e)
    alertType.value = 'error'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <v-container class="fill-height" fluid>
    <v-row justify="center" align="center">
      <v-col cols="12" sm="8" md="5" lg="4">
        <v-card rounded="lg" elevation="2">
          <v-card-title class="text-h6">Регистрация</v-card-title>
          <v-card-text>
            <v-form @submit.prevent="submit">
              <v-text-field v-model="email" label="Email" type="email" autocomplete="email" required />
              <v-text-field
                v-model="password"
                label="Пароль"
                type="password"
                autocomplete="new-password"
                required
              />
              <v-text-field
                v-model="passwordConfirm"
                label="Подтверждение пароля"
                type="password"
                autocomplete="new-password"
                required
              />
              <v-alert v-if="message" :type="alertType" class="mb-4" density="compact" variant="tonal">
                {{ message }}
              </v-alert>
              <v-btn type="submit" color="primary" block :loading="loading">Зарегистрироваться</v-btn>
            </v-form>
          </v-card-text>
        </v-card>
      </v-col>
    </v-row>
  </v-container>
</template>