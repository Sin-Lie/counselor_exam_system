<template>
  <div class="super-admin-home app-page">
    <PageHeader
      title="管理工作台"
      description="从基础资料到成绩查询，集中处理辅导员考试的各项管理事务。"
    />

    <section class="workspace-intro surface-panel">
      <div class="intro-copy">
        <span class="intro-kicker">考务运营</span>
        <h2>让每一步考务工作清晰可循</h2>
        <p>按工作流程进入对应模块。所有数据均来自当前系统，不在工作台展示无依据的汇总数字。</p>
        <router-link class="primary-entry" to="/super-admin/setexam">
          开始配置考试
          <el-icon :size="16"><ArrowRight /></el-icon>
        </router-link>
      </div>
      <ol class="workflow-list" aria-label="推荐工作流程">
        <li v-for="(step, index) in workflow" :key="step">
          <span>{{ String(index + 1).padStart(2, '0') }}</span>
          <strong>{{ step }}</strong>
        </li>
      </ol>
    </section>

    <section v-for="group in functionGroups" :key="group.title" class="function-section">
      <div class="section-heading">
        <div>
          <span class="section-index">{{ group.index }}</span>
          <h2>{{ group.title }}</h2>
          <p>{{ group.description }}</p>
        </div>
      </div>

      <div class="function-grid">
        <router-link v-for="item in group.items" :key="item.path" :to="item.path" class="function-card">
          <div class="function-card__top">
            <span class="card-icon"><el-icon :size="23"><component :is="item.icon" /></el-icon></span>
            <span class="card-tag">{{ item.tag }}</span>
          </div>
          <h3>{{ item.title }}</h3>
          <p>{{ item.description }}</p>
          <div class="card-action">
            <span>{{ item.action }}</span>
            <el-icon :size="17"><ArrowRight /></el-icon>
          </div>
        </router-link>
      </div>
    </section>

    <footer class="workspace-note">
      <el-icon :size="17"><InfoFilled /></el-icon>
      <span>进行删除、发布成绩或基础数据导入前，请核对考试与文件信息；相关操作以各页面确认提示为准。</span>
    </footer>
  </div>
</template>

<script setup>
import { ArrowRight, DocumentAdd, DocumentChecked, InfoFilled, Monitor, Search, Setting, UploadFilled } from '@element-plus/icons-vue'
import PageHeader from '@/components/ui/PageHeader.vue'

const workflow = ['准备基础数据', '维护题目资源', '创建考试配置', '核查考试过程', '查询并发布成绩']

const functionGroups = [
  {
    index: '01',
    title: '考务与成绩',
    description: '组织考试、跟踪进度，并完成试卷核查与成绩查询。',
    items: [
      {
        path: '/super-admin/setexam',
        title: '考试配置',
        description: '设置考试时间、出题模式、题型数量与分值，并预览或维护已创建的考试。',
        tag: '考务筹备',
        action: '进入配置',
        icon: Setting,
      },
      {
        path: '/super-admin/checkexamstate',
        title: '考试监控',
        description: '查看考试状态、交卷进度与考生明细，在考试结束后发布成绩。',
        tag: '过程跟踪',
        action: '查看进度',
        icon: Monitor,
      },
      {
        path: '/super-admin/exam-check',
        title: '试卷检查',
        description: '按考试查阅考生试卷；开考前可修正题目，并导出学生信息。',
        tag: '质量核查',
        action: '检查试卷',
        icon: DocumentChecked,
      },
      {
        path: '/super-admin/inquire',
        title: '成绩查询',
        description: '按考试与考生检索成绩，查看交卷和批改状态，并导出成绩表。',
        tag: '成绩查询',
        action: '查询成绩',
        icon: Search,
      },
    ],
  },
  {
    index: '02',
    title: '基础资源',
    description: '维护考试所依赖的题目与学生、辅导员基础资料。',
    items: [
      {
        path: '/super-admin/question-manage',
        title: '题库管理',
        description: '新增、编辑、检索题目，配置参数字段并管理题目启用状态。',
        tag: '内容资源',
        action: '维护题库',
        icon: DocumentAdd,
      },
      {
        path: '/super-admin/import-database',
        title: '基础数据导入',
        description: '通过 Excel 导入辅导员、学生信息，或更新心理关注名单标记。',
        tag: '资料准备',
        action: '导入资料',
        icon: UploadFilled,
      },
    ],
  },
]
</script>

<style scoped>
.super-admin-home {
  padding-bottom: 8px;
}

.workspace-intro {
  position: relative;
  display: grid;
  grid-template-columns: minmax(0, 1.35fr) minmax(300px, 0.65fr);
  gap: 36px;
  overflow: hidden;
  margin-bottom: 36px;
  padding: clamp(26px, 4vw, 42px);
  background: var(--gradient-banner);
  border-color: transparent;
  color: #ffffff;
}

.workspace-intro::before {
  position: absolute;
  inset: 0 0 0 38%;
  background-image: url('../../assets/登录背景.png');
  background-repeat: no-repeat;
  background-position: 100% 62%;
  background-size: 168% auto;
  opacity: 0.2;
  mix-blend-mode: screen;
  filter: grayscale(1) contrast(0.86) brightness(1.18);
  content: '';
  pointer-events: none;
  -webkit-mask-image: linear-gradient(90deg, transparent 0%, #000 46%);
  mask-image: linear-gradient(90deg, transparent 0%, #000 46%);
}

.workspace-intro::after {
  position: absolute;
  top: -54px;
  right: 32%;
  width: 180px;
  height: 180px;
  border: 1px solid rgba(255, 255, 255, 0.045);
  border-radius: 50%;
  content: '';
  pointer-events: none;
}

.intro-copy {
  position: relative;
  z-index: 1;
}

.intro-kicker {
  color: #bfe6fb;
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.18em;
}

.intro-copy h2 {
  max-width: 580px;
  margin: 12px 0;
  font-family: var(--font-display);
  font-size: clamp(24px, 3vw, 34px);
  line-height: 1.45;
  letter-spacing: 0.035em;
}

.intro-copy p {
  max-width: 600px;
  margin-bottom: 24px;
  color: rgba(226, 241, 252, 0.76);
  font-size: 13px;
  line-height: 1.85;
}

.primary-entry {
  display: inline-flex;
  min-height: 40px;
  align-items: center;
  gap: 20px;
  padding: 8px 15px;
  color: var(--brand-800);
  background: #ffffff;
  border-radius: 7px;
  font-size: 13px;
  font-weight: 600;
}

.primary-entry:hover {
  background: var(--brand-50);
  color: var(--brand-900);
}

.workflow-list {
  position: relative;
  z-index: 1;
  display: flex;
  flex-direction: column;
  justify-content: center;
  margin: 0;
  padding: 0;
  list-style: none;
}

.workflow-list li {
  display: flex;
  align-items: center;
  gap: 14px;
  min-height: 42px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
}

.workflow-list li:last-child {
  border-bottom: 0;
}

.workflow-list span {
  color: #9fd3f0;
  font-family: var(--font-display);
  font-size: 11px;
}

.workflow-list strong {
  color: rgba(226, 241, 252, 0.86);
  font-size: 12px;
  font-weight: 500;
  letter-spacing: 0.04em;
}

.function-section + .function-section {
  margin-top: 34px;
}

.section-heading {
  align-items: flex-start;
  margin-bottom: 18px;
}

.section-heading > div {
  display: grid;
  grid-template-columns: auto 1fr;
  column-gap: 12px;
}

.section-index {
  grid-row: 1 / 3;
  padding-top: 3px;
  color: var(--accent);
  font-family: var(--font-display);
  font-size: 12px;
}

.section-heading h2 {
  font-size: 21px;
}

.section-heading p {
  grid-column: 2;
  margin-top: 5px;
  font-size: 13px;
}

.function-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 16px;
}

.function-card {
  display: flex;
  min-height: 238px;
  flex-direction: column;
  padding: 22px;
  color: var(--ink-950);
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius-md);
  box-shadow: var(--shadow-sm);
  transition: transform 180ms var(--ease-out), border-color 180ms ease, box-shadow 180ms ease;
}

.function-card:hover {
  transform: translateY(-3px);
  border-color: #d7b6aa;
  box-shadow: var(--shadow-md);
}

.function-card__top {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 22px;
}

.card-icon {
  display: grid;
  width: 44px;
  height: 44px;
  place-items: center;
  color: var(--accent);
  background: var(--accent-soft);
  border-radius: 10px 10px 10px 3px;
}

.card-tag {
  padding-top: 3px;
  color: var(--ink-500);
  font-size: 10px;
  font-weight: 600;
  letter-spacing: 0.1em;
}

.function-card h3 {
  margin: 0 0 9px;
  font-family: var(--font-display);
  font-size: 19px;
  letter-spacing: 0.035em;
}

.function-card p {
  margin: 0 0 22px;
  color: var(--ink-600);
  font-size: 12px;
  line-height: 1.8;
}

.card-action {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: auto;
  padding-top: 14px;
  color: var(--accent);
  border-top: 1px solid var(--line);
  font-size: 12px;
  font-weight: 600;
}

.workspace-note {
  display: flex;
  align-items: flex-start;
  gap: 9px;
  margin-top: 30px;
  padding: 16px 2px 0;
  color: var(--ink-500);
  border-top: 1px solid var(--line);
  font-size: 12px;
}

.workspace-note .el-icon {
  flex: 0 0 auto;
  margin-top: 2px;
}

@media (max-width: 1240px) {
  .function-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 900px) {
  .workspace-intro {
    grid-template-columns: 1fr;
    gap: 24px;
  }

  .workflow-list {
    display: grid;
    grid-template-columns: repeat(5, minmax(0, 1fr));
    gap: 8px;
  }

  .workflow-list li {
    min-height: 68px;
    flex-direction: column;
    align-items: flex-start;
    justify-content: center;
    gap: 4px;
    padding: 8px;
    background: rgba(255, 255, 255, 0.035);
    border: 0;
    border-radius: 6px;
  }

  .workflow-list strong {
    font-size: 10px;
  }
}

@media (max-width: 640px) {
  .workspace-intro {
    margin-bottom: 28px;
    padding: 24px 20px;
  }

  .workflow-list {
    grid-template-columns: 1fr;
  }

  .workflow-list li {
    min-height: 40px;
    flex-direction: row;
    align-items: center;
    padding: 8px 12px;
  }

  .function-grid,
  .function-grid--two {
    grid-template-columns: 1fr;
  }

  .function-card {
    min-height: 218px;
  }
}
</style>
