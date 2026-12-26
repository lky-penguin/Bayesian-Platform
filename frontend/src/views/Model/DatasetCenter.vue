<script setup lang="ts">
import { onMounted, ref } from 'vue';
import { getDatasetList } from '@/api/datasetApi';
import type { Dataset } from '@/types/security';

const items = ref<Dataset[]>([]);
const error = ref('');

async function load() {
  error.value = '';
  try {
    items.value = await getDatasetList();
  } catch (err) {
    error.value = err instanceof Error ? err.message : '加载数据集失败';
  }
}

onMounted(load);
</script>

<template>
  <section>
    <p v-if="error" role="alert">{{ error }}</p>
    <button type="button" @click="load">刷新</button>
    <p v-if="!error && !items.length">暂无数据集</p>
    <p v-for="item in items" :key="item.dataset_id">
      <RouterLink :to="'/datasets/' + item.dataset_id">{{ item.name }}</RouterLink>
    </p>
  </section>
</template>
