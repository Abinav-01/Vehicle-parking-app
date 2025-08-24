<template>
  <div class="d-flex justify-content-center align-items-center min-vh-100 bg-light">
    <div class="card shadow-lg p-4" style="width: 420px;">
      <h2 class="mb-4 text-center">User Login</h2>
      <form @submit.prevent="handleLogin">
        <div class="mb-4">
          <label for="email" class="form-label fs-5">Email</label>
          <input v-model="email" type="email" class="form-control form-control-lg" id="email" required>
        </div>
        <div class="mb-4">
          <label for="password" class="form-label fs-5">Password</label>
          <input v-model="password" type="password" class="form-control form-control-lg" id="password" required>
        </div>
        <button type="submit" class="btn btn-success btn-lg w-100 mb-2">Login</button>
      </form>
      <button class="btn btn-link mt-2" @click="goToRegister">Register</button>
      <router-link to="/loginadmin" class="btn btn-link mt-2">Login as Admin</router-link>
      <div v-if="error" class="alert alert-danger mt-3">{{ error }}</div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'UserLogin',
  data() {
    return {
      email: '',
      password: '',
      error: ''
    }
  },
  methods: {
    goToRegister() {
      this.$router.push('/register');
    },
    async handleLogin() {
      this.error = '';
      try {
        const res = await fetch('http://localhost:5000/session_login', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            email: this.email,
            password: this.password
          })
        });
        const data = await res.json();
        if (res.ok && data.role === 'user') {
          localStorage.setItem('jwt_token', data.token);
          this.$router.push('/user/dashboard');
        } else {
          this.error = data.message || 'Login failed';
        }
      } catch (e) {
        this.error = 'Network error';
      }
    }
  }
}
</script>

<style scoped>
.bg-light {
  background-color: #f8f9fa !important;
}
.card {
  border-radius: 1rem;
}
.form-label {
  font-weight: 500;
}
</style>


