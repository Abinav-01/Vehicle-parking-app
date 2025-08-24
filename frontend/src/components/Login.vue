<template>
  <div class="container mt-5" style="max-width:400px;">
    <h2 class="mb-4">Login</h2>
    <form @submit.prevent="handleLogin">
      <div class="mb-3">
        <label for="username" class="form-label">Username</label>
        <input v-model="username" type="text" class="form-control" id="username" required>
      </div>
      <div class="mb-3">
        <label for="password" class="form-label">Password</label>
        <input v-model="password" type="password" class="form-control" id="password" required>
      </div>
      <div class="mb-3">
        <label for="role" class="form-label">Role</label>
        <select v-model="role" class="form-select" id="role">
          <option value="user">User</option>
          <option value="admin">Admin</option>
        </select>
      </div>
      <button type="submit" class="btn btn-primary w-100">Login</button>
    </form>
    <div v-if="error" class="alert alert-danger mt-3">{{ error }}</div>
    <div v-if="token" class="alert alert-success mt-3">Login successful! Token: {{ token }}</div>
  </div>
</template>

<script>
export default {
  name: 'LoginPage', // ✅ Changed from 'Login' to 'LoginPage'
  data() {
    return {
      username: '',
      password: '',
      role: 'user',
      error: '',
      token: ''
    };
  },
  methods: {
    async handleLogin() {
      this.error = '';
      this.token = '';
      const url = this.role === 'admin' ? '/admin_login' : '/login';
      try {
        const res = await fetch(url, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            username: this.username,
            password: this.password
          })
        });
        const data = await res.json();
        if (res.ok) {
          this.token = data.token;
        } else {
          this.error = data.message || 'Login failed';
        }
      } catch (e) {
        this.error = 'Network error';
      }
    }
  }
};
</script>

<style scoped>
/* Add any custom styles if needed */
</style>
