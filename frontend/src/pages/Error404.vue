<template>
  <div class="fullscreen flex flex-center">
    <div class="text-center">
      <div class="text-h2" style="opacity: 0.4">404</div>
      <div class="text-h4 q-mt-md">Oops. Nothing here...</div>
      <q-btn
        color="primary"
        style="width: 200px"
        label="Go Home"
        to="/"
        no-caps
        class="q-mt-lg"
      />
    </div>
  </div>
</template>

<script>
export default {
  name: 'Error404'
}
</script>

