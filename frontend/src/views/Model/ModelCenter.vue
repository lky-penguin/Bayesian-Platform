<script setup lang="ts">
import {ref} from 'vue';
const query=ref('');
const items=[{id:1,status:'TRAINING',dataset_name:'示例数据（仅供布局预览）'}];
</script><template><section><p v-if="!items.length">暂无模型</p><article v-for="m in items" :key="m.id" v-show="m.status.includes(query)">#{{m.id}} {{m.status}} {{m.dataset_name}}</article></section></template>