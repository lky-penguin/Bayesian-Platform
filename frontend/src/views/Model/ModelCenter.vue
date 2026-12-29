<script setup lang="ts">
import { computed, ref } from 'vue';

const query = ref('');
const items = [{ id: 1, status: 'TRAINING', dataset_name: '示例数据（仅供布局预览）' }];
const filteredItems = computed(() => {
  const status = query.value.trim().toUpperCase();
  return items.filter(item => item.status.includes(status));
});
</script>

<template>
  <section>
    <input v-model="query" placeholder="按状态筛选" aria-label="按状态筛选">
    <p v-if="!filteredItems.length">暂无模型</p>
    <article v-for="item in filteredItems" :key="item.id">
      #{{ item.id }} {{ item.status }} {{ item.dataset_name }}
    </article>
  </section>
</template>
