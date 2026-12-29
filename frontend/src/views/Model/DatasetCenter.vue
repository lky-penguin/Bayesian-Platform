<script setup lang="ts">
import { nextTick, onMounted, onUnmounted, ref } from 'vue';
import { getDatasetList, uploadDatasetFile } from '@/api/datasetApi';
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

let mounted = true;
onUnmounted(() => { mounted = false; });

onMounted(async () => {
  const savedScroll = history.state?.scroll as { left: number; top: number } | null;
  await load();
  await nextTick();
  if (mounted && savedScroll) window.scrollTo(savedScroll.left, savedScroll.top);
});

async function upload(event: Event) {
  const input = event.target as HTMLInputElement;
  const file = input.files?.[0];
  if (!file) return;
  error.value = '';
  try {
    await uploadDatasetFile({ file, name: file.name });
    await load();
  } catch (err) {
    error.value = err instanceof Error ? err.message : '上传数据集失败';
  } finally {
    input.value = '';
  }
}
</script>

<template>
  <section>
    <input type="file" accept=".csv,.arff" aria-label="上传数据集" @change="upload">
    <p v-if="error" role="alert">{{ error }}</p>
    <button type="button" @click="load">刷新</button>
    <p v-if="!error && !items.length">暂无数据集</p>
    <p v-for="item in items" :key="item.dataset_id">
      <RouterLink :to="'/datasets/' + item.dataset_id">{{ item.name }}</RouterLink>
    </p>
  </section>
</template>
