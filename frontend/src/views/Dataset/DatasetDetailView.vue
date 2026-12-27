<script setup lang="ts">
import {ref,onMounted} from 'vue';
import {useRoute} from 'vue-router';
import {getDatasetDetail} from '@/api/datasetApi';
import type {Dataset} from '@/types/security';
const id=String(useRoute().params.datasetId);
const item=ref<Dataset>(),error=ref('');
onMounted(async()=>{try{item.value=await getDatasetDetail(id)}catch(e){error.value=String(e)}});
</script><template><p v-if="error">{{error}}</p><article v-if="item"><h2>{{item.name}}</h2><p v-for="f in item.fields" :key="f.field_name">{{f.field_name}}</p></article></template>