<script setup lang="ts">
import { onMounted, ref } from 'vue';

const status = ref('正在连接');
async function check() {
  status.value = '正在连接';
  try {
    const response = await fetch('/api/health', { signal: AbortSignal.timeout(5000) });
    if (!response.ok || (await response.json()).status !== 'ok') throw new Error();
    status.value = '已连接';
  } catch {
    status.value = '连接失败，请检查后端服务';
  }
}
onMounted(check);
</script>

<template>
  <main>
    <h1>贝叶斯平台</h1>
    <nav aria-label="功能导航">
      <RouterLink to="/datasets">数据集</RouterLink>
      <RouterLink to="/models">模型</RouterLink>
      <RouterLink to="/risk">训练</RouterLink>
    </nav>
    <p role="status">后端服务 · {{ status }}</p>
    <button type="button" @click="check">重新检测</button>
    <RouterView :key="$route.fullPath" />
  </main>
</template>

<style scoped>
main { margin: 12vh auto; max-width: 36rem; padding: 2rem; font-family: system-ui; }
nav { display: flex; flex-wrap: wrap; gap: 1rem; }
nav a { color: inherit; }
button { padding: .6rem 1rem; background: #14568c; color: white; border: none; border-radius: .3rem; cursor: pointer; }
</style>
