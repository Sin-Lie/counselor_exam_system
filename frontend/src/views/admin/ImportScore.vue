<template>
  <div class="import-score-page">
    <!-- 表单容器 -->
    <div class="form-container">
      <!-- 表单标题 -->
      <div class="form-header">
        <h2>{{ isEditMode ? '修改成绩' : '录入成绩' }}</h2>
      </div>

      <!-- 表单内容 -->
      <el-form
        ref="importFormRef"
        :model="importForm"
        :rules="formRules"
        class="import-form"
        label-width="120px"
      >
        <!-- 答题ID -->
        <el-form-item label="答题ID" prop="answerId">
          <el-input v-model="importForm.answerId" disabled />
        </el-form-item>

        <!-- 考生姓名 -->
        <el-form-item label="考生姓名" prop="name">
          <el-input v-model="importForm.name" disabled />
        </el-form-item>

        <!-- 分数 -->
        <el-form-item label="分数" prop="score">
          <el-input-number
            v-model="importForm.score"
            :min="0"
            :max="100"
            :step="1"
            class="score-input"
          />
          <span class="score-unit">分</span>
        </el-form-item>

        <!-- 批注 -->
        <el-form-item label="批注" prop="remark">
          <el-input
            v-model="importForm.remark"
            type="textarea"
            :rows="3"
            placeholder="可选，输入批改评语"
          />
        </el-form-item>

        <!-- 底部按钮区域 -->
        <div class="bottom-buttons">
          <el-button type="default" @click="handleBack">返回</el-button>
          <el-button type="primary" :loading="loading" @click="handleSubmit">
            {{ loading ? '提交中...' : '确定' }}
          </el-button>
        </div>
      </el-form>
    </div>
  </div>
</template>

<script setup>
/**
 * 录入/修改成绩页面
 * 对接后端 PUT /api/correct/score/{answer_id}/
 */
import { ref, reactive, onMounted } from 'vue';
import { useRouter, useRoute } from 'vue-router';
import { ElMessage } from 'element-plus';
import { submitScore } from '@/api/correct';

const router = useRouter();
const route = useRoute();

// ==================== 状态定义 ====================
const loading = ref(false);
const importFormRef = ref(null);
const isEditMode = ref(false);

// 表单数据
const importForm = reactive({
  answerId: '',
  name: '',
  score: 0,
  remark: '',
});

// 表单验证规则
const formRules = {
  score: [
    { required: true, message: '请输入分数', trigger: 'blur' },
    { type: 'number', min: 0, max: 100, message: '分数必须在0-100之间', trigger: 'blur' },
  ],
};

// ==================== 方法定义 ====================
function handleBack() {
  router.back();
}

async function handleSubmit() {
  try {
    await importFormRef.value.validate();
  } catch (error) {
    return;
  }

  if (!importForm.answerId) {
    ElMessage.error('缺少答题ID');
    return;
  }

  loading.value = true;
  try {
    await submitScore(importForm.answerId, {
      score: importForm.score,
      remark: importForm.remark,
    });

    ElMessage.success(isEditMode.value ? '成绩修改成功' : '成绩录入成功');
    setTimeout(() => router.back(), 500);
  } catch (error) {
    console.error('提交失败', error);
    ElMessage.error('提交失败，请重试');
  } finally {
    loading.value = false;
  }
}

// ==================== 生命周期 ====================
onMounted(() => {
  importForm.answerId = route.query.answerId || '';
  importForm.name = route.query.name || '';
  importForm.score = parseInt(route.query.score) || 0;
  importForm.remark = route.query.remark || '';
  isEditMode.value = !!route.query.answerId;
});
</script>

<style scoped>
.import-score-page {
  display: flex;
  min-height: 100vh;
  min-height: 100dvh;
  align-items: center;
  justify-content: center;
  padding: 24px;
  background: var(--gradient-page);
}

.form-container {
  width: min(100%, 560px);
  padding: clamp(22px, 4vw, 34px);
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-md);
}

.form-header {
  margin-bottom: 24px;
  padding-bottom: 16px;
  text-align: left;
  border-bottom: 1px solid var(--line);
}

.form-header h2 {
  color: var(--ink-950);
  font-family: var(--font-display);
  font-size: 24px;
  letter-spacing: 0.04em;
}

.score-unit {
  color: var(--ink-600);
}

.bottom-buttons {
  gap: 12px;
  justify-content: flex-end;
  margin-top: 24px;
  padding-top: 18px;
  border-top: 1px solid var(--line);
}

@media (max-width: 480px) {
  .import-score-page {
    padding: 12px;
  }

  .import-form :deep(.el-form-item__label) {
    width: 82px !important;
  }
}
</style>