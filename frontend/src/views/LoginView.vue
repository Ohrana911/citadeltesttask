<script setup lang="ts">
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { api, apiErrorMessage } from '@/api/client'

const route = useRoute()
const router = useRouter()
const email = ref('')
const password = ref('')
const loading = ref(false)
const errorMsg = ref('')

async function submit() {
  errorMsg.value = ''
  loading.value = true
  try {
    const { data } = await api.post<{ access: string; refresh: string }>('/api/login/', {
      email: email.value,
      password: password.value,
    })
    localStorage.setItem('access', data.access)
    localStorage.setItem('refresh', data.refresh)
    const redirect = typeof route.query.redirect === 'string' ? route.query.redirect : '/profile'
    await router.push(redirect)
  } catch (e) {
    errorMsg.value = apiErrorMessage(e)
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
          <v-card-title class="text-h6">Вход</v-card-title>
          <v-card-text>
            <v-form @submit.prevent="submit">
              <v-text-field v-model="email" label="Email" type="email" autocomplete="username" required />
              <v-text-field
                v-model="password"
                label="Пароль"
                type="password"
                autocomplete="current-password"
                required
              />
              <v-alert v-if="errorMsg" type="error" class="mb-4" density="compact" variant="tonal">
                {{ errorMsg }}
              </v-alert>
              <v-btn type="submit" color="primary" block :loading="loading">Войти</v-btn>
            </v-form>
          </v-card-text>
        </v-card>
      </v-col>
    </v-row>
  </v-container>
</template>