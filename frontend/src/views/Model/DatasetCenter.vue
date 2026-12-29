<script setup lang="ts">
import { nextTick, onMounted, onUnmounted, ref } from 'vue';
import {
  appendDatasetRows, deleteDatasetVersion, disableDatasetVersion, getDatasetList,
  getDatasetVersions, uploadDatasetFile,
} from '@/api/datasetApi';
import type { Dataset, DatasetVersion } from '@/types/security';

const items = ref<Dataset[]>([]);
const error = ref('');
const versionTarget = ref<Dataset | null>(null);
const versions = ref<DatasetVersion[]>([]);
const versionError = ref('');
const versionLoading = ref(false);
const versionBusy = ref(false);
let versionRequest = 0;
let versionSession = 0;

async function load() {
  error.value = '';
  try {
    items.value = await getDatasetList();
  } catch (err) {
    error.value = err instanceof Error ? err.message : '加载数据集失败';
  }
}

let mounted = true;
onUnmounted(() => { mounted = false; versionRequest += 1; versionSession += 1; });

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

async function loadVersions() {
  const target = versionTarget.value;
  if (!target) return;
  const request = ++versionRequest;
  versionLoading.value = true;
  versionError.value = '';
  try {
    const result = await getDatasetVersions(target.dataset_id);
    if (request === versionRequest) versions.value = result;
  } catch (err) {
    if (request === versionRequest) {
      versionError.value = err instanceof Error ? err.message : '加载版本失败';
    }
  } finally {
    if (request === versionRequest) versionLoading.value = false;
  }
}

function openVersions(dataset: Dataset) {
  versionSession += 1;
  versionTarget.value = dataset;
  versions.value = [];
  void loadVersions();
}

function closeVersions() {
  versionRequest += 1;
  versionSession += 1;
  versionTarget.value = null;
  versionLoading.value = false;
  versionBusy.value = false;
}

async function changeVersion(version: DatasetVersion, action: 'disable' | 'delete') {
  if (versionBusy.value) return;
  if (action === 'delete' && !window.confirm(`确定删除版本 ${version.dataset_version} 吗？`)) return;
  const session = versionSession;
  versionBusy.value = true;
  versionError.value = '';
  try {
    if (action === 'disable') await disableDatasetVersion(version.dataset_version_id);
    else await deleteDatasetVersion(version.dataset_version_id);
    if (session !== versionSession) return;
    await loadVersions();
    await load();
  } catch (err) {
    if (session === versionSession) {
      versionError.value = err instanceof Error ? err.message : '操作失败';
    }
  } finally {
    if (session === versionSession) versionBusy.value = false;
  }
}

async function append(event: Event) {
  const input = event.target as HTMLInputElement;
  const file = input.files?.[0];
  const target = versionTarget.value;
  if (!file || !target || versionBusy.value) return;
  const session = versionSession;
  versionBusy.value = true;
  versionError.value = '';
  try {
    await appendDatasetRows(target.dataset_id, file);
    if (session !== versionSession) return;
    await loadVersions();
    await load();
  } catch (err) {
    if (session === versionSession) {
      versionError.value = err instanceof Error ? err.message : '追加数据失败';
    }
  } finally {
    input.value = '';
    if (session === versionSession) versionBusy.value = false;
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
      <button type="button" @click="openVersions(item)">版本管理</button>
    </p>
    <el-dialog :model-value="!!versionTarget" title="版本管理" @close="closeVersions">
      <h3>{{ versionTarget?.name }}</h3>
      <label>
        追加数据
        <input type="file" accept=".csv,.arff" :disabled="versionBusy" @change="append">
      </label>
      <p v-if="versionLoading">正在加载版本...</p>
      <p v-if="versionError" role="alert">{{ versionError }}</p>
      <button v-if="versionError" type="button" @click="loadVersions">重试</button>
      <p v-if="!versionLoading && !versionError && !versions.length">暂无版本</p>
      <ul v-if="versions.length">
        <li v-for="version in versions" :key="version.dataset_version_id">
          {{ version.dataset_version }} · {{ version.enabled ? '已启用' : '已停用' }}
          <button type="button" :disabled="versionBusy || !version.enabled" @click="changeVersion(version, 'disable')">停用</button>
          <button type="button" :disabled="versionBusy" @click="changeVersion(version, 'delete')">删除</button>
        </li>
      </ul>
    </el-dialog>
  </section>
</template>
