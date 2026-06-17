<template>
  <div class="page-card">
    <h3>小组管理</h3>
    <el-table :data="groups" border stripe style="margin-top:15px">
      <el-table-column prop="name" label="组名" width="150" />
      <el-table-column prop="name_en" label="英文名" width="150" />
      <el-table-column prop="sort_order" label="排序" width="80" />
    </el-table>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { listGroups } from '@/api/groups'
const groups = ref([])
onMounted(async () => { groups.value = await listGroups() })
</script>
