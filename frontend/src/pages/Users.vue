<template>
  <q-page padding>
    <div class="row q-col-gutter-md">
      <div class="col-12">
        <div class="row items-center q-mb-md">
          <div class="col">
            <div class="text-h5">Users</div>
          </div>
          <div class="col-auto">
            <q-btn
              color="primary"
              label="Add User"
              icon="add"
              @click="showCreateDialog = true"
            />
          </div>
        </div>
      </div>

      <div class="col-12">
        <q-list v-if="users.length > 0" bordered separator>
          <q-item v-for="user in users" :key="user.id || user._id">
            <q-item-section avatar>
              <q-avatar color="primary" text-color="white">
                {{ user.name.charAt(0).toUpperCase() }}
              </q-avatar>
            </q-item-section>
            <q-item-section>
              <q-item-label>{{ user.name }}</q-item-label>
              <q-item-label caption v-if="user.email">{{ user.email }}</q-item-label>
              <q-item-label caption v-if="user.phone">{{ user.phone }}</q-item-label>
            </q-item-section>
            <q-item-section side>
              <q-btn
                flat
                round
                icon="delete"
                color="negative"
                @click="deleteUser(user.id || user._id)"
              />
            </q-item-section>
          </q-item>
        </q-list>
        <q-card v-else>
          <q-card-section class="text-center text-grey">
            No users yet. Add your first user!
          </q-card-section>
        </q-card>
      </div>
    </div>

    <!-- Create User Dialog -->
    <q-dialog v-model="showCreateDialog">
      <q-card style="min-width: 350px">
        <q-card-section>
          <div class="text-h6">Add New User</div>
        </q-card-section>

        <q-card-section class="q-pt-none">
          <q-input
            v-model="newUser.name"
            label="Name"
            outlined
            dense
            :rules="[val => !!val || 'Name is required']"
          />
          <q-input
            v-model="newUser.email"
            label="Email"
            outlined
            dense
            class="q-mt-md"
            type="email"
          />
          <q-input
            v-model="newUser.phone"
            label="Phone"
            outlined
            dense
            class="q-mt-md"
          />
        </q-card-section>

        <q-card-actions align="right" class="text-primary">
          <q-btn flat label="Cancel" v-close-popup />
          <q-btn flat label="Add" @click="createUser" :loading="creating" />
        </q-card-actions>
      </q-card>
    </q-dialog>
  </q-page>
</template>

<script>
import { ref, onMounted } from 'vue'
import { usersApi } from 'src/services/api'
import { useQuasar } from 'quasar'

export default {
  name: 'UsersPage',
  setup() {
    const $q = useQuasar()
    const users = ref([])
    const showCreateDialog = ref(false)
    const creating = ref(false)
    const newUser = ref({
      name: '',
      email: '',
      phone: ''
    })

    const loadUsers = async () => {
      try {
        const response = await usersApi.getAll()
        users.value = response.data
      } catch (error) {
        $q.notify({
          type: 'negative',
          message: 'Failed to load users',
          position: 'top'
        })
      }
    }

    const createUser = async () => {
      if (!newUser.value.name) {
        $q.notify({
          type: 'warning',
          message: 'Please enter a name',
          position: 'top'
        })
        return
      }

      creating.value = true
      try {
        await usersApi.create(newUser.value)
        $q.notify({
          type: 'positive',
          message: 'User created successfully',
          position: 'top'
        })
        showCreateDialog.value = false
        newUser.value = { name: '', email: '', phone: '' }
        loadUsers()
      } catch (error) {
        $q.notify({
          type: 'negative',
          message: 'Failed to create user',
          position: 'top'
        })
      } finally {
        creating.value = false
      }
    }

    const deleteUser = async (userId) => {
      $q.dialog({
        title: 'Confirm',
        message: 'Are you sure you want to delete this user?',
        cancel: true,
        persistent: true
      }).onOk(async () => {
        try {
          await usersApi.delete(userId)
          $q.notify({
            type: 'positive',
            message: 'User deleted successfully',
            position: 'top'
          })
          loadUsers()
        } catch (error) {
          $q.notify({
            type: 'negative',
            message: 'Failed to delete user',
            position: 'top'
          })
        }
      })
    }

    onMounted(() => {
      loadUsers()
    })

    return {
      users,
      showCreateDialog,
      newUser,
      creating,
      createUser,
      deleteUser
    }
  }
}
</script>

