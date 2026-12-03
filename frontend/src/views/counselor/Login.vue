<template>
  <div class="login-page">
    <div class="login-shell">
      <section class="login-intro" aria-label="系统介绍">
        <AppBrand inverse />

        <div class="intro-copy">
          <span class="archive-kicker">COUNSELOR ARCHIVE</span>
          <h1>把每一次学习，<br />归入清晰的<br />成长档案。</h1>
          <p>练习、考试与成绩记录集中管理，在安静有序的空间里继续今天的工作。</p>
        </div>

        <div class="archive-index" aria-hidden="true">
          <span>学习档案</span>
          <span>练习记录</span>
          <span>考试成绩</span>
        </div>
      </section>

      <main class="login-main">
        <div class="mobile-brand">
          <AppBrand />
        </div>

        <div class="login-heading">
          <span class="login-eyebrow">身份核验</span>
          <h2>登录学习档案室</h2>
          <p>请选择身份，并输入对应的账号信息。</p>
        </div>

        <el-form
          ref="loginFormRef"
          :model="loginForm"
          :rules="loginRules"
          label-position="top"
          class="login-form"
          @submit.prevent="handleLogin"
        >
          <el-form-item label="登录身份" prop="role">
            <el-radio-group v-model="loginForm.role" class="role-radio-group" :disabled="loading">
              <el-radio value="counselor" border>辅导员</el-radio>
              <el-radio value="admin" border>管理员</el-radio>
            </el-radio-group>
          </el-form-item>

          <el-form-item label="用户名" prop="username">
            <el-input
              v-model="loginForm.username"
              placeholder="请输入用户名"
              autocomplete="username"
              clearable
              size="large"
              :disabled="loading"
              @input="loginError = ''"
            />
          </el-form-item>

          <el-form-item label="密码" prop="password">
            <el-input
              v-model="loginForm.password"
              type="password"
              placeholder="请输入密码"
              autocomplete="current-password"
              show-password
              clearable
              size="large"
              :disabled="loading"
              @input="loginError = ''"
            />
          </el-form-item>

          <el-alert
            v-if="loginError"
            :title="loginError"
            type="error"
            :closable="false"
            show-icon
            class="login-error"
            role="alert"
          />

          <el-button
            type="primary"
            native-type="submit"
            size="large"
            :loading="loading"
            class="login-button"
          >
            {{ loading ? '正在核验身份…' : '进入工作台' }}
          </el-button>
        </el-form>

        <p class="login-note">账号信息仅用于身份验证，登录后将进入对应身份的工作空间。</p>
      </main>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { counselorLogin, adminLogin } from '@/api/auth'
import AppBrand from '@/components/ui/AppBrand.vue'

const router = useRouter()
const loading = ref(false)
const loginError = ref('')
const loginFormRef = ref(null)

const loginForm = reactive({
  username: '',
  password: '',
  role: 'counselor',
})

const loginRules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }],
  role: [{ required: true, message: '请选择角色', trigger: 'change' }],
}

async function handleLogin() {
  if (loading.value || !loginFormRef.value) return

  try {
    await loginFormRef.value.validate()
  } catch {
    return
  }

  loading.value = true
  loginError.value = ''

  try {
    const loginData = {
      username: loginForm.username,
      password: loginForm.password,
    }

    let response
    if (loginForm.role === 'counselor') {
      response = await counselorLogin(loginData)
    } else {
      response = await adminLogin(loginData)
    }

    if (response.code === 200 && response.token) {
      localStorage.setItem('token', response.token)
      localStorage.setItem('userInfo', JSON.stringify(response))

      ElMessage.success(`${response.msg}，欢迎 ${response.name || '用户'}！`)

      if (response.role === 3) {
        router.push('/super-admin')
      } else if (loginForm.role === 'counselor' || response.role === 1) {
        router.push('/exam-status')
      } else {
        router.push('/admin')
      }
    } else {
      loginError.value = response.msg || '登录失败，请核对账号信息后重试'
      ElMessage.error(loginError.value)
    }
  } catch (error) {
    console.error('登录失败', error)
    loginError.value =
      error?.response?.data?.msg || error?.response?.data?.message || '暂时无法完成登录，请稍后重试'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-page {
  display: grid;
  min-height: 100vh;
  min-height: 100dvh;
  padding: clamp(16px, 4vw, 48px);
  place-items: center;
  background: var(--paper);
}

.login-shell {
  display: grid;
  grid-template-columns: minmax(0, 1.08fr) minmax(380px, 0.92fr);
  width: min(100%, 1120px);
  overflow: hidden;
  background: var(--surface);
  border: 1px solid var(--line-strong);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-md);
}

.login-intro {
  position: relative;
  display: flex;
  flex-direction: column;
  min-width: 0;
  padding: clamp(32px, 5vw, 64px);
  color: #fffdf8;
  background: var(--ink-950);
}

.login-intro::after {
  position: absolute;
  right: clamp(28px, 5vw, 64px);
  bottom: 104px;
  width: 76px;
  height: 76px;
  border: 1px solid rgba(255, 253, 248, 0.16);
  border-radius: 50%;
  box-shadow: 0 0 0 8px var(--ink-950), 0 0 0 9px rgba(255, 253, 248, 0.08);
  content: '';
}

.intro-copy {
  max-width: 470px;
  margin: auto 0;
  padding: 72px 0;
}

.archive-kicker,
.login-eyebrow {
  color: var(--accent);
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.2em;
}

.archive-kicker {
  color: #d99583;
}

.intro-copy h1 {
  margin: 18px 0 22px;
  font-family: var(--font-display);
  font-size: clamp(30px, 4vw, 46px);
  font-weight: 700;
  line-height: 1.5;
  letter-spacing: 0.04em;
}

.intro-copy p {
  max-width: 390px;
  margin: 0;
  color: rgba(255, 253, 248, 0.66);
  font-size: 15px;
  line-height: 1.9;
}

.archive-index {
  display: flex;
  flex-wrap: wrap;
  gap: 12px 24px;
  padding-top: 20px;
  color: rgba(255, 253, 248, 0.5);
  border-top: 1px solid rgba(255, 253, 248, 0.12);
  font-size: 12px;
  letter-spacing: 0.08em;
}

.archive-index span + span::before {
  margin-right: 24px;
  color: var(--accent);
  content: '·';
}

.login-main {
  display: flex;
  flex-direction: column;
  justify-content: center;
  min-width: 0;
  padding: clamp(32px, 5vw, 64px);
}

.mobile-brand {
  display: none;
  margin-bottom: 40px;
}

.login-heading {
  margin-bottom: 30px;
}

.login-heading h2 {
  margin: 8px 0 8px;
  font-family: var(--font-display);
  font-size: clamp(25px, 3vw, 32px);
  line-height: 1.4;
  letter-spacing: 0.03em;
}

.login-heading p {
  margin: 0;
  color: var(--ink-600);
}

.login-form :deep(.el-form-item) {
  margin-bottom: 22px;
}

.login-form :deep(.el-form-item__label) {
  padding-bottom: 7px;
  color: var(--ink-800);
  font-weight: 600;
  line-height: 1.4;
}

.login-form :deep(.el-input__wrapper) {
  min-height: 46px;
  padding: 1px 14px;
}

.role-radio-group {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  width: 100%;
  gap: 12px;
}

.role-radio-group :deep(.el-radio.is-bordered) {
  width: 100%;
  height: 44px;
  margin: 0;
  padding: 0 16px;
  border-color: var(--line-strong);
  border-radius: var(--radius-sm);
}

.role-radio-group :deep(.el-radio.is-bordered.is-checked) {
  background: var(--accent-soft);
  border-color: var(--accent);
}

.login-error {
  margin: -4px 0 20px;
}

.login-button {
  width: 100%;
  min-height: 46px;
  margin-top: 2px;
  font-size: 15px;
  letter-spacing: 0.08em;
}

.login-note {
  margin: 24px 0 0;
  color: var(--ink-500);
  font-size: 12px;
  line-height: 1.8;
  text-align: center;
}

@media (max-width: 860px) {
  .login-page {
    padding: 24px;
  }

  .login-shell {
    grid-template-columns: 1fr;
    width: min(100%, 520px);
  }

  .login-intro {
    display: none;
  }

  .mobile-brand {
    display: block;
  }
}

@media (max-width: 520px) {
  .login-page {
    padding: 0;
    place-items: stretch;
    background: var(--surface);
  }

  .login-shell {
    width: 100%;
    min-height: 100vh;
    min-height: 100dvh;
    border: 0;
    border-radius: 0;
    box-shadow: none;
  }

  .login-main {
    justify-content: flex-start;
    padding: 32px 22px;
  }

  .mobile-brand {
    margin-bottom: 48px;
  }

  .login-heading {
    margin-bottom: 26px;
  }

  .role-radio-group {
    gap: 8px;
  }
}
</style>
