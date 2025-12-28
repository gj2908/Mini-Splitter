<template>
  <q-page padding>
    <div class="row q-col-gutter-md">
      <div class="col-12">
        <q-card>
          <q-card-section>
            <div class="text-h6">Dashboard</div>
            <div class="text-subtitle2">Expense Splitter Overview</div>
          </q-card-section>
          <q-card-section>
            <div class="row q-col-gutter-md">
              <div class="col-12 col-md-4">
                <q-card flat bordered>
                  <q-card-section>
                    <div class="text-h6">{{ stats.groups }}</div>
                    <div class="text-subtitle2">Groups</div>
                  </q-card-section>
                </q-card>
              </div>
              <div class="col-12 col-md-4">
                <q-card flat bordered>
                  <q-card-section>
                    <div class="text-h6">{{ stats.expenses }}</div>
                    <div class="text-subtitle2">Total Expenses</div>
                  </q-card-section>
                </q-card>
              </div>
              <div class="col-12 col-md-4">
                <q-card flat bordered>
                  <q-card-section>
                    <div class="text-h6">{{ stats.users }}</div>
                    <div class="text-subtitle2">Users</div>
                  </q-card-section>
                </q-card>
              </div>
            </div>
          </q-card-section>
        </q-card>
      </div>

      <div class="col-12">
        <q-card>
          <q-card-section>
            <div class="text-h6">Recent Groups</div>
          </q-card-section>
          <q-card-section>
            <q-list v-if="groups.length > 0">
              <q-item
                v-for="group in groups.slice(0, 5)"
                :key="group.id"
                clickable
                v-ripple
                @click="$router.push(`/groups/${group.id}`)"
              >
                <q-item-section>
                  <q-item-label>{{ group.name }}</q-item-label>
                  <q-item-label caption>{{ group.description }}</q-item-label>
                </q-item-section>
                <q-item-section side>
                  <q-icon name="chevron_right" />
                </q-item-section>
              </q-item>
            </q-list>
            <div v-else class="text-center q-pa-md text-grey">
              No groups yet. Create your first group!
            </div>
          </q-card-section>
        </q-card>
      </div>
    </div>
  </q-page>
</template>

<script>
import { ref, onMounted } from 'vue'
import { groupsApi, expensesApi, usersApi } from 'src/services/api'
import { useQuasar } from 'quasar'

export default {
  name: 'IndexPage',
  setup() {
    const $q = useQuasar()
    const groups = ref([])
    const stats = ref({
      groups: 0,
      expenses: 0,
      users: 0
    })

    const loadData = async () => {
      try {
        const [groupsRes, expensesRes, usersRes] = await Promise.all([
          groupsApi.getAll(),
          expensesApi.getAll(),
          usersApi.getAll()
        ])
        groups.value = groupsRes.data
        stats.value = {
          groups: groups.value.length,
          expenses: expensesRes.data.length,
          users: usersRes.data.length
        }
      } catch (error) {
        $q.notify({
          type: 'negative',
          message: 'Failed to load dashboard data',
          position: 'top'
        })
      }
    }

    onMounted(() => {
      loadData()
    })

    return {
      groups,
      stats
    }
  }
}
</script>

