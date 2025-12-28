<template>
  <q-page padding>
    <div class="row q-col-gutter-md">
      <div class="col-12">
        <div class="row items-center q-mb-md">
          <div class="col">
            <div class="text-h5">Groups</div>
          </div>
          <div class="col-auto">
            <q-btn
              color="primary"
              label="Create Group"
              icon="add"
              @click="showCreateDialog = true"
            />
          </div>
        </div>
      </div>

      <div class="col-12">
        <q-list v-if="groups.length > 0" bordered separator>
          <q-item
            v-for="group in groups"
            :key="group.id"
            clickable
            v-ripple
            @click="$router.push(`/groups/${group.id}`)"
          >
            <q-item-section avatar>
              <q-avatar color="primary" text-color="white" icon="group" />
            </q-item-section>
            <q-item-section>
              <q-item-label>{{ group.name }}</q-item-label>
              <q-item-label caption>{{ group.description || 'No description' }}</q-item-label>
              <q-item-label caption>
                {{ group.member_ids ? group.member_ids.length : 0 }} members
              </q-item-label>
            </q-item-section>
            <q-item-section side>
              <q-icon name="chevron_right" />
            </q-item-section>
          </q-item>
        </q-list>
        <q-card v-else>
          <q-card-section class="text-center text-grey">
            No groups yet. Create your first group!
          </q-card-section>
        </q-card>
      </div>
    </div>

    <!-- Create Group Dialog -->
    <q-dialog v-model="showCreateDialog">
      <q-card style="min-width: 350px">
        <q-card-section>
          <div class="text-h6">Create New Group</div>
        </q-card-section>

        <q-card-section class="q-pt-none">
          <q-input
            v-model="newGroup.name"
            label="Group Name"
            outlined
            dense
            :rules="[val => !!val || 'Group name is required']"
          />
          <q-input
            v-model="newGroup.description"
            label="Description"
            outlined
            dense
            class="q-mt-md"
            type="textarea"
          />
        </q-card-section>

        <q-card-actions align="right" class="text-primary">
          <q-btn flat label="Cancel" v-close-popup />
          <q-btn flat label="Create" @click="createGroup" :loading="creating" />
        </q-card-actions>
      </q-card>
    </q-dialog>
  </q-page>
</template>

<script>
import { ref, onMounted } from 'vue'
import { groupsApi } from 'src/services/api'
import { useQuasar } from 'quasar'

export default {
  name: 'GroupsPage',
  setup() {
    const $q = useQuasar()
    const groups = ref([])
    const showCreateDialog = ref(false)
    const creating = ref(false)
    const newGroup = ref({
      name: '',
      description: '',
      member_ids: []
    })

    const loadGroups = async () => {
      try {
        const response = await groupsApi.getAll()
        groups.value = response.data
      } catch (error) {
        $q.notify({
          type: 'negative',
          message: 'Failed to load groups',
          position: 'top'
        })
      }
    }

    const createGroup = async () => {
      if (!newGroup.value.name) {
        $q.notify({
          type: 'warning',
          message: 'Please enter a group name',
          position: 'top'
        })
        return
      }

      creating.value = true
      try {
        await groupsApi.create(newGroup.value)
        $q.notify({
          type: 'positive',
          message: 'Group created successfully',
          position: 'top'
        })
        showCreateDialog.value = false
        newGroup.value = { name: '', description: '', member_ids: [] }
        loadGroups()
      } catch (error) {
        $q.notify({
          type: 'negative',
          message: 'Failed to create group',
          position: 'top'
        })
      } finally {
        creating.value = false
      }
    }

    onMounted(() => {
      loadGroups()
    })

    return {
      groups,
      showCreateDialog,
      newGroup,
      creating,
      createGroup
    }
  }
}
</script>

