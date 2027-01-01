<script setup lang="ts">
import {onMounted,ref} from 'vue';
import {getDatasets,getAlgorithms,type DatasetRow,type AlgorithmRow} from '@/api/trainingApi';
const data=ref<DatasetRow[]>([]),alg=ref<AlgorithmRow[]>([]),ds=ref<number>(),id=ref<number>();
const msg=ref('');
onMounted(async()=>{try{data.value=await getDatasets();alg.value=await getAlgorithms()}catch(e){msg.value=String(e)}});
</script><template><section><select v-model="ds"><option v-for="d in data" :key="d.id" :value="d.id">{{d.name}} v{{d.version}}</option></select><select v-model="id"><option v-for="a in alg" :key="a.id" :value="a.id">{{a.display_name}}</option></select><button disabled>训练服务待接入</button><p>{{msg}}</p></section></template>