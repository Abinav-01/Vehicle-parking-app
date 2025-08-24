<template>
  <div class="d-flex justify-content-center align-items-center min-vh-100 bg-light">
    <div class="card shadow-lg p-4" style="width: 420px;">
      <h2 class="mb-4 text-center">Register</h2>
      <form @submit.prevent="handleRegister">
        <div class="mb-3">
          <label for="reg_username" class="form-label fs-5">Username</label>
          <input v-model="reg_username" type="text" class="form-control form-control-lg" id="reg_username" required>
        </div>
        <div class="mb-3">
          <label for="reg_email" class="form-label fs-5">Email</label>
          <input v-model="reg_email" type="email" class="form-control form-control-lg" id="reg_email" required>
        </div>
        <div class="mb-3">
          <label for="reg_address" class="form-label fs-5">Address</label>
          <input v-model="reg_address" type="text" class="form-control form-control-lg" id="reg_address" required>
        </div>
        <div class="mb-3">
          <label for="reg_pincode" class="form-label fs-5">Pincode</label>
          <input v-model="reg_pincode" type="text" class="form-control form-control-lg" id="reg_pincode" required>
        </div>
        <div class="mb-3">
          <label for="reg_password" class="form-label fs-5">Password</label>
          <input v-model="reg_password" type="password" class="form-control form-control-lg" id="reg_password" required>
        </div>
        <button type="submit" class="btn btn-primary btn-lg w-100">Register</button>
      </form>
      <div v-if="reg_error" class="alert alert-danger mt-3">{{ reg_error }}</div>
      <div v-if="reg_success" class="alert alert-success mt-3">{{ reg_success }}</div>
      <router-link to="/loginuser" class="btn btn-link mt-2">Back to Login</router-link>
    </div>
  </div>
</template>

<script>
export default {
  name: 'UserRegister',
  data() {
    return {
      reg_username: '',
      reg_email: '',
      reg_address: '',
      reg_pincode: '',
      reg_password: '',
      reg_error: '',
      reg_success: ''
    }
  },
  methods: {
    async handleRegister() {
      this.reg_error = '';
      this.reg_success = '';
      try {
        const res = await fetch('http://localhost:5000/register', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            username: this.reg_username,
            email: this.reg_email,
            address: this.reg_address,
            pincode: this.reg_pincode,
            password: this.reg_password
          })
        });
        const data = await res.json();
        if (res.ok) {
          this.reg_success = 'Registration successful! You can now login.';
        } else {
          this.reg_error = data.message || 'Registration failed';
        }
      } catch (e) {
        this.reg_error = 'Network error';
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