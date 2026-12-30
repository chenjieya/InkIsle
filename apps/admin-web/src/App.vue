<script setup lang="ts">
import { onMounted, onUnmounted, ref } from 'vue';

const serviceStatus = ref('正在连接博客服务');
const connection = new AbortController();

onMounted(async () => {
  try {
    const response = await fetch('/api/health', { signal: connection.signal });
    serviceStatus.value = response.ok ? '博客服务已连接' : '博客服务暂不可用';
  } catch {
    if (!connection.signal.aborted) {
      serviceStatus.value = '博客服务暂不可用';
    }
  }
});

onUnmounted(() => connection.abort());
</script>

<template>
  <main>
    <h1>墨屿管理后台</h1>
    <p role="status">{{ serviceStatus }}</p>
  </main>
</template>

<style>
:root {
  font-family: system-ui, sans-serif;
  color: #182523;
  background: #f6f8f5;
}

body {
  margin: 0;
}

main {
  max-width: 46rem;
  margin-inline: auto;
  padding: clamp(2rem, 12vw, 8rem) 1.5rem;
}

h1 {
  margin: 0 0 1rem;
  font-size: clamp(2rem, 6vw, 3.5rem);
}

p {
  color: #4b625b;
}
</style>
