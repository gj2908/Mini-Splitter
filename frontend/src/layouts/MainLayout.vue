<template>
  <q-layout view="hHh lpR fFf">
    <q-header elevated class="bg-primary text-white">
      <q-toolbar>
        <q-toolbar-title>
          <q-avatar>
            <img src="logo.png" />
          </q-avatar>
          Expense Splitter
        </q-toolbar-title>
      </q-toolbar>
      <q-tabs v-model="tab" class="text-white">
        <q-route-tab to="/" icon="home" label="Dashboard" />
        <q-route-tab to="/groups" icon="group" label="Groups" />
        <q-route-tab to="/users" icon="person" label="Users" />
      </q-tabs>
    </q-header>

    <q-page-container>
      <router-view />
    </q-page-container>
  </q-layout>
</template>

<script>
import { ref } from 'vue'

export default {
  name: 'MainLayout',
  setup() {
    return {
      tab: ref('home')
    }
  }
}
</script>

