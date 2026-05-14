<script setup lang="ts">
import { RouterView, useRouter } from 'vue-router'

const router = useRouter()

function logout() {
  localStorage.removeItem('access')
  localStorage.removeItem('refresh')
  router.push('/login')
}
</script>

<template>
  <v-app>
    <v-app-bar color="primary" density="comfortable" flat>
      <v-app-bar-title>Proxy</v-app-bar-title>
      <v-spacer />
      <v-btn to="/" variant="text">Главная</v-btn>
      <v-btn to="/register" variant="text">Регистрация</v-btn>
      <v-btn to="/login" variant="text">Вход</v-btn>
      <v-btn to="/profile" variant="text">Профиль</v-btn>
      <v-btn variant="text" @click="logout">Выход</v-btn>
    </v-app-bar>
    <v-main>
      <RouterView />
    </v-main>
  </v-app>
</template>