<template>
  <div class="login-page">
    <div class="login-scrim" aria-hidden="true"></div>

    <main class="login-card">
      <img class="login-title" src="../../assets/标题.png" alt="生情熟知 辅导员考试系统" />
      <p class="login-welcome">欢迎登录</p>

      <el-form
        ref="loginFormRef"
        :model="loginForm"
        :rules="loginRules"
        label-position="top"
        hide-required-asterisk
        class="login-form"
        @submit.prevent="handleLogin"
      >
        <el-form-item label="登录身份" prop="role">
          <el-radio-group v-model="loginForm.role" class="role-group" :disabled="loading">
            <el-radio value="counselor">辅导员登录</el-radio>
            <el-radio value="admin">管理员登录</el-radio>
          </el-radio-group>
        </el-form-item>

        <el-form-item label="账号" prop="username">
          <el-input
            v-model="loginForm.username"
            placeholder="请输入账号"
            autocomplete="username"
            clearable
            size="large"
            :prefix-icon="User"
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
            size="large"
            :prefix-icon="Lock"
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
          {{ loading ? '正在登录…' : '登录' }}
        </el-button>
      </el-form>

      <p class="login-note">请使用系统分配的账号登录，账号信息仅用于身份核验。</p>
    </main>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { User, Lock } from '@element-plus/icons-vue'
import { counselorLogin, adminLogin } from '@/api/auth'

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
  username: [{ required: true, message: '请输入账号', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }],
  role: [{ required: true, message: '请选择登录身份', trigger: 'change' }],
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
      // 仅使用表单内联错误，避免同时弹出全局消息造成重复提示。
      loginError.value = response.msg || '登录失败，请核对账号信息后重试'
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
  position: relative;
  display: flex;
  align-items: center;
  justify-content: flex-end;
  min-height: 100vh;
  min-height: 100dvh;
  padding: clamp(24px, 5vh, 56px) clamp(24px, 7vw, 132px);
  overflow: hidden;
  background-color: #cfe6f6;
  background-image: url('../../assets/登录背景.png');
  background-repeat: no-repeat;
  background-position: left center;
  background-size: cover;
}

.login-scrim {
  position: absolute;
  inset: 0;
  background: linear-gradient(
    100deg,
    rgba(255, 255, 255, 0) 42%,
    rgba(255, 255, 255, 0.34) 62%,
    rgba(240, 249, 255, 0.52) 100%
  );
  pointer-events: none;
}

.login-card {
  position: relative;
  z-index: 1;
  width: min(100%, 404px);
  padding: clamp(28px, 3vw, 36px);
  background: rgba(255, 255, 255, 0.94);
  border: 1px solid rgba(191, 211, 225, 0.9);
  border-radius: 18px;
  box-shadow: 0 18px 48px rgba(18, 63, 103, 0.16);
  backdrop-filter: blur(6px);
}

.login-title {
  display: block;
  width: min(100%, 292px);
  height: auto;
  margin: 0 auto;
}

.login-welcome {
  margin: 14px 0 26px;
  padding-bottom: 18px;
  color: var(--text-secondary);
  font-size: 13px;
  letter-spacing: 0.08em;
  text-align: center;
  border-bottom: 1px solid var(--border);
}

.login-form :deep(.el-form-item) {
  margin-bottom: 20px;
}

.login-form :deep(.el-form-item__label) {
  padding-bottom: 6px;
  color: var(--text-regular);
  font-size: 13px;
  font-weight: 600;
  line-height: 1.4;
}

.login-form :deep(.el-input__wrapper) {
  min-height: 46px;
  padding: 1px 14px;
}

.login-form :deep(.el-input__prefix) {
  color: var(--brand-600);
}

.role-group {
  display: flex;
  flex-wrap: wrap;
  gap: 8px 26px;
}

.role-group :deep(.el-radio) {
  margin-right: 0;
  height: 28px;
  color: var(--text-regular);
  font-weight: 500;
}

.login-error {
  margin: -2px 0 18px;
}

.login-button {
  width: 100%;
  min-height: 46px;
  margin-top: 4px;
  font-size: 15px;
  letter-spacing: 0.12em;
}

.login-note {
  margin: 20px 0 0;
  color: var(--text-placeholder);
  font-size: 12px;
  line-height: 1.8;
  text-align: center;
}

@media (max-width: 860px) {
  .login-page {
    justify-content: center;
    padding: 24px;
    background-position: 38% center;
  }

  .login-scrim {
    background: rgba(233, 245, 253, 0.54);
  }

  .login-card {
    width: min(100%, 440px);
  }
}

@media (max-width: 520px) {
  .login-page {
    align-items: flex-start;
    padding: 28px 16px 32px;
    background-position: 44% center;
  }

  .login-scrim {
    background: linear-gradient(
      180deg,
      rgba(245, 250, 253, 0.95) 0%,
      rgba(245, 250, 253, 0.78) 20%,
      rgba(233, 245, 253, 0.42) 46%,
      rgba(233, 245, 253, 0.24) 100%
    );
  }

  .login-card {
    width: 100%;
    padding: 26px 22px;
    background: rgba(255, 255, 255, 0.97);
    border-radius: 16px;
  }

  .login-title {
    width: min(100%, 240px);
  }

  .login-welcome {
    margin-bottom: 20px;
  }

  .login-note {
    font-size: 11px;
  }
}
</style>
