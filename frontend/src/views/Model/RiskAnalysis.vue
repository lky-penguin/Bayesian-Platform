<script setup lang="ts">
import {onMounted,ref} from 'vue';
import {getDatasets,getAlgorithms,type DatasetRow,type AlgorithmRow} from '@/api/trainingApi';
const data=ref<DatasetRow[]>([]),alg=ref<AlgorithmRow[]>([]),ds=ref<number>(),id=ref<number>();
const msg=ref('');
onMounted(async()=>{try{data.value=await getDatasets();alg.value=await getAlgorithms()}catch(e){msg.value=String(e)}});
import {watch} from 'vue';
const params=ref('{}');watch(id,()=>{params.value='{}'});
</script><template><section><select v-model="ds"><option v-for="d in data" :key="d.id" :value="d.id">{{d.name}} v{{d.version}}</option></select><select v-model="id"><option v-for="a in alg" :key="a.id" :value="a.id">{{a.display_name}}</option></select><pre>{{alg.find(a=>a.id===id)?.param_schema}}</pre><textarea v-model="params" aria-label="训练参数 JSON"></textarea><button disabled>训练服务待接入</button><p>{{msg}}</p></section></template>