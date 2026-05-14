<script setup lang="ts"></script>
<template>
  <v-container class="fill-height d-flex align-center justify-center">
    <v-card max-width="480" class="pa-6 text-center" rounded="lg" elevation="2">
      <v-card-title class="text-h5 justify-center">Proxy-сервис</v-card-title>
      <v-card-text class="text-body-1">
        Регистрация, вход и личный кабинет с ключом активации.
      </v-card-text>
      <v-card-actions class="justify-center flex-wrap ga-2">
        <v-btn color="primary" to="/register" variant="elevated">Регистрация</v-btn>
        <v-btn color="primary" to="/login" variant="tonal">Вход</v-btn>
        <v-btn to="/profile" variant="text">Профиль</v-btn>
      </v-card-actions>
    </v-card>
  </v-container>
</template>