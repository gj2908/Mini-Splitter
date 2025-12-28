<template>
  <q-page padding>
    <div class="row q-col-gutter-md">
      <div class="col-12">
        <q-btn
          flat
          icon="arrow_back"
          label="Back"
          @click="$router.push('/groups')"
          class="q-mb-md"
        />
        <div class="text-h5">{{ group.name }}</div>
        <div class="text-subtitle2 text-grey">{{ group.description }}</div>
      </div>

      <!-- Debts Section -->
      <div class="col-12 col-md-6">
        <q-card>
          <q-card-section>
            <div class="text-h6">Settlements</div>
          </q-card-section>
          <q-card-section>
            <q-list v-if="debts.length > 0" bordered separator>
              <q-item v-for="(debt, index) in debts" :key="index">
                <q-item-section>
                  <q-item-label>
                    <strong>{{ getUserName(debt.from_user) }}</strong> owes
                    <strong>{{ getUserName(debt.to_user) }}</strong>
                  </q-item-label>
                  <q-item-label caption class="text-h6 text-primary">
                    ${{ debt.amount.toFixed(2) }}
                  </q-item-label>
                </q-item-section>
              </q-item>
            </q-list>
            <div v-else class="text-center text-grey q-pa-md">
              No debts. All settled up!
            </div>
          </q-card-section>
        </q-card>
      </div>

      <!-- Expenses Section -->
      <div class="col-12 col-md-6">
        <q-card>
          <q-card-section>
            <div class="row items-center">
              <div class="col">
                <div class="text-h6">Expenses</div>
              </div>
              <div class="col-auto">
                <q-btn
                  color="primary"
                  icon="add"
                  label="Add Expense"
                  @click="showExpenseDialog = true"
                  size="sm"
                />
              </div>
            </div>
          </q-card-section>
          <q-card-section>
            <q-list v-if="expenses.length > 0" bordered separator>
              <q-item v-for="expense in expenses" :key="expense.id">
                <q-item-section>
                  <q-item-label>{{ expense.description }}</q-item-label>
                  <q-item-label caption>
                    Paid by {{ getUserName(expense.paid_by) }} • 
                    ${{ expense.amount.toFixed(2) }}
                  </q-item-label>
                  <q-item-label caption>
                    {{ formatDate(expense.date) }}
                  </q-item-label>
                </q-item-section>
                <q-item-section side>
                  <q-btn
                    flat
                    round
                    icon="delete"
                    color="negative"
                    @click="deleteExpense(expense.id)"
                  />
                </q-item-section>
              </q-item>
            </q-list>
            <div v-else class="text-center text-grey q-pa-md">
              No expenses yet. Add your first expense!
            </div>
          </q-card-section>
        </q-card>
      </div>
    </div>

    <!-- Add Expense Dialog -->
    <q-dialog v-model="showExpenseDialog">
      <q-card style="min-width: 400px">
        <q-card-section>
          <div class="text-h6">Add Expense</div>
        </q-card-section>

        <q-card-section class="q-pt-none">
          <q-input
            v-model="newExpense.description"
            label="Description"
            outlined
            dense
            :rules="[val => !!val || 'Description is required']"
          />
          <q-input
            v-model.number="newExpense.amount"
            label="Amount"
            outlined
            dense
            type="number"
            step="0.01"
            class="q-mt-md"
            :rules="[val => val > 0 || 'Amount must be greater than 0']"
          />
          <q-select
            v-model="newExpense.paid_by"
            :options="memberOptions"
            label="Paid By"
            outlined
            dense
            class="q-mt-md"
            emit-value
            map-options
            :rules="[val => !!val || 'Please select who paid']"
          />
          <div class="q-mt-md">
            <div class="text-subtitle2 q-mb-sm">Split Among</div>
            <q-checkbox
              v-for="member in group.member_ids"
              :key="member"
              v-model="newExpense.shareUserIds"
              :val="member"
              :label="getUserName(member)"
            />
          </div>
        </q-card-section>

        <q-card-actions align="right" class="text-primary">
          <q-btn flat label="Cancel" v-close-popup />
          <q-btn flat label="Add" @click="addExpense" :loading="adding" />
        </q-card-actions>
      </q-card>
    </q-dialog>
  </q-page>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { groupsApi, expensesApi, debtsApi, usersApi } from 'src/services/api'
import { useQuasar } from 'quasar'
import { useRoute } from 'vue-router'

export default {
  name: 'GroupDetailPage',
  setup() {
    const $q = useQuasar()
    const route = useRoute()
    const group = ref({})
    const expenses = ref([])
    const debts = ref([])
    const users = ref([])
    const showExpenseDialog = ref(false)
    const adding = ref(false)
    const newExpense = ref({
      description: '',
      amount: 0,
      paid_by: null,
      shareUserIds: []
    })

    const memberOptions = computed(() => {
      return (group.value.member_ids || []).map(id => ({
        label: getUserName(id),
        value: id
      }))
    })

    const loadUsers = async () => {
      try {
        const response = await usersApi.getAll()
        users.value = response.data
      } catch (error) {
        console.error('Failed to load users:', error)
      }
    }

    const getUserName = (userId) => {
      const user = users.value.find(u => u.id === userId || u._id === userId)
      return user ? user.name : 'Unknown'
    }

    const formatDate = (date) => {
      if (!date) return ''
      const d = new Date(date)
      return d.toLocaleDateString()
    }

    const loadGroup = async () => {
      try {
        const response = await groupsApi.getById(route.params.id)
        group.value = response.data
        if (group.value.member_ids && group.value.member_ids.length > 0) {
          newExpense.value.shareUserIds = [...group.value.member_ids]
        }
      } catch (error) {
        $q.notify({
          type: 'negative',
          message: 'Failed to load group',
          position: 'top'
        })
      }
    }

    const loadExpenses = async () => {
      try {
        const response = await expensesApi.getAll(route.params.id)
        expenses.value = response.data
        loadDebts()
      } catch (error) {
        $q.notify({
          type: 'negative',
          message: 'Failed to load expenses',
          position: 'top'
        })
      }
    }

    const loadDebts = async () => {
      try {
        const response = await debtsApi.getGroupDebts(route.params.id)
        debts.value = response.data
      } catch (error) {
        console.error('Failed to load debts:', error)
      }
    }

    const addExpense = async () => {
      if (!newExpense.value.description || !newExpense.value.amount || !newExpense.value.paid_by) {
        $q.notify({
          type: 'warning',
          message: 'Please fill all required fields',
          position: 'top'
        })
        return
      }

      if (!newExpense.value.shareUserIds || newExpense.value.shareUserIds.length === 0) {
        $q.notify({
          type: 'warning',
          message: 'Please select at least one person to split the expense',
          position: 'top'
        })
        return
      }

      adding.value = true
      try {
        const shareAmount = newExpense.value.amount / newExpense.value.shareUserIds.length
        const shares = newExpense.value.shareUserIds.map(userId => ({
          user_id: userId,
          amount: shareAmount,
          paid_share: userId === newExpense.value.paid_by ? newExpense.value.amount : 0,
          owed_share: shareAmount
        }))

        await expensesApi.create({
          description: newExpense.value.description,
          amount: newExpense.value.amount,
          group_id: route.params.id,
          paid_by: newExpense.value.paid_by,
          shares: shares
        })

        $q.notify({
          type: 'positive',
          message: 'Expense added successfully',
          position: 'top'
        })

        showExpenseDialog.value = false
        newExpense.value = {
          description: '',
          amount: 0,
          paid_by: null,
          shareUserIds: group.value.member_ids ? [...group.value.member_ids] : []
        }

        loadExpenses()
      } catch (error) {
        $q.notify({
          type: 'negative',
          message: 'Failed to add expense',
          position: 'top'
        })
      } finally {
        adding.value = false
      }
    }

    const deleteExpense = async (expenseId) => {
      $q.dialog({
        title: 'Confirm',
        message: 'Are you sure you want to delete this expense?',
        cancel: true,
        persistent: true
      }).onOk(async () => {
        try {
          await expensesApi.delete(expenseId)
          $q.notify({
            type: 'positive',
            message: 'Expense deleted successfully',
            position: 'top'
          })
          loadExpenses()
        } catch (error) {
          $q.notify({
            type: 'negative',
            message: 'Failed to delete expense',
            position: 'top'
          })
        }
      })
    }

    onMounted(async () => {
      await loadUsers()
      await loadGroup()
      await loadExpenses()
    })

    return {
      group,
      expenses,
      debts,
      users,
      showExpenseDialog,
      newExpense,
      adding,
      memberOptions,
      getUserName,
      formatDate,
      addExpense,
      deleteExpense
    }
  }
}
</script>

