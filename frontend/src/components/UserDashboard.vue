<template>
  <div>
    <nav class="navbar navbar-expand-lg navbar-light bg-success">
      <div class="container-fluid">
        <span class="navbar-brand text-white">Welcome {{ userProfile.username || 'User' }}</span>
        <ul class="navbar-nav me-auto mb-2 mb-lg-0">
          <li class="nav-item">
            <a class="nav-link text-white" :class="{active: tab==='home'}" href="#" @click.prevent="tab='home'">Home</a>
          </li>
          <li class="nav-item">
            <a class="nav-link text-white" :class="{active: tab==='summary'}" href="#" @click.prevent="tab='summary'">Summary</a>
          </li>
          <li class="nav-item">
            <a class="nav-link text-white" href="#" @click.prevent="logout">Logout</a>
          </li>
        </ul>
        <button class="btn btn-outline-light me-2" @click="tab='profile'">Edit Profile</button>
        <button class="btn btn-warning" @click="exportCSV" :disabled="csvExport.loading">
          <span v-if="csvExport.loading" class="spinner-border spinner-border-sm me-2" role="status"></span>
          {{ csvExport.loading ? 'Downloading...' : 'Download CSV' }}
        </button>
      </div>
    </nav>

    <div class="container mt-4">
      <div v-if="csvExport.message" class="alert alert-info" role="alert">
        {{ csvExport.message }}
      </div>
      
      <div v-if="tab==='home'">
        <h3>Recent parking history</h3>
        <table class="table table-bordered mt-3">
          <thead>
            <tr>
              <th>Slot ID</th>
              <th>Lot Name</th>
              <th>Vehicle No.</th>
              <th>Start Time</th>
              <th>End Time</th>
              <th>Cost</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="r in reservations" :key="r.id">
              <td>{{ r.spot_id }}</td>
              <td>{{ r.lot_name }}</td>
              <td>{{ r.vehicle_number }}</td>
              <td>{{ formatDate(r.parking_time) }}</td>
              <td>{{ r.leaving_time ? formatDate(r.leaving_time) : (r.active ? '—' : '') }}</td>
              <td>{{ r.leaving_time ? r.cost : (r.active ? '—' : '') }}</td>
              <td>
                <button v-if="r.active" class="btn btn-warning btn-sm" @click="openReleaseModal(r)">Release</button>
                <span v-else class="text-success">Released</span>
              </td>
            </tr>
          </tbody>
        </table>
        <div v-if="!reservations.length" class="alert alert-info mt-3">No parking history found.</div>
        <div class="my-4">
          <input v-model="searchQuery" class="form-control" placeholder="Search parking @location/pin code">
        </div>
        <h4 v-if="searchQuery">Parking Lots @ {{ searchQuery }}</h4>
        <table class="table table-bordered mt-3" v-if="filteredLots.length">
            <thead>
              <tr>
              <th>ID</th>
              <th>Prime Location Name</th>
              <th>Address</th>
              <th>Availability</th>
              <th>Action</th>
              </tr>
            </thead>
            <tbody>
            <tr v-for="lot in filteredLots" :key="lot.id">
              <td>{{ lot.id }}</td>
              <td>{{ lot.name }}</td>
              <td>{{ lot.address }}</td>
              <td>
                <span v-if="lot.available === 0">Full</span>
                <span v-else>{{ lot.available }} / {{ lot.number_of_spots }}</span>
                </td>
                <td>
                <button class="btn btn-primary btn-sm" @click="openBookingModal(lot)" :disabled="lot.available === 0">Book</button>
                </td>
              </tr>
            </tbody>
          </table>
        <div v-if="!filteredLots.length" class="alert alert-info mt-3">No parking lots found.</div>
        </div>
      
      <div v-if="tab==='summary'">
        <h3>Summary</h3>
        
        <div class="mb-4">
          <h5>Parking Lot Usage</h5>
          <div class="chart-container" style="height: 300px;">
            <Chart v-if="summaryChartData" :type="'bar'" :data="summaryChartData" :options="summaryChartOptions" />
          </div>
        </div>
        
        <div class="mb-4">
          <h5>Cost Distribution by Parking Lot</h5>
          <div class="chart-container" style="height: 300px;">
            <Chart v-if="costPieChartData" :type="'doughnut'" :data="costPieChartData" :options="costPieChartOptions" />
          </div>
        </div>
        
        <div class="card bg-light">
          <div class="card-body text-center">
            <h4 class="card-title">Total Money Spent</h4>
            <h2 class="text-success">₹{{ totalCostSpent.toFixed(2) }}</h2>
            <p class="text-muted">Total amount spent on parking</p>
          </div>
        </div>
      </div>
      
      <div v-if="tab==='profile'">
        <h3>Edit Profile</h3>
        <form @submit.prevent="saveProfile" class="mt-4" style="max-width: 420px;">
                  <div class="mb-3">
            <label class="form-label">Email</label>
            <input v-model="userProfile.email" class="form-control" type="email" required>
                  </div>
                  <div class="mb-3">
            <label class="form-label">Full Name</label>
            <input v-model="userProfile.username" class="form-control" required>
                  </div>
                  <div class="mb-3">
                    <label class="form-label">Address</label>
            <input v-model="userProfile.address" class="form-control">
                  </div>
                  <div class="mb-3">
                    <label class="form-label">Pincode</label>
            <input v-model="userProfile.pincode" class="form-control">
                  </div>
          <div v-if="userProfile.error" class="alert alert-danger">{{ userProfile.error }}</div>
          <div v-if="userProfile.success" class="alert alert-success">{{ userProfile.success }}</div>
          <button type="submit" class="btn btn-success">Save Changes</button>
        </form>
      </div>
      
      <div v-if="bookingModal.show" class="modal-backdrop">
        <div class="modal-dialog modal-dialog-centered">
          <div class="modal-content">
            <div class="modal-header">
              <h5 class="modal-title">Book the parking spot</h5>
              <button type="button" class="btn-close" @click="closeBookingModal"></button>
            </div>
            <div class="modal-body">
              <form @submit.prevent="reserveSpot">
                <div class="mb-3">
                  <label class="form-label">Spot</label>
                  <input :value="bookingModal.assignedSpotNumber ? 'Spot ' + bookingModal.assignedSpotNumber : ''" class="form-control" readonly>
                  <div class="form-text text-muted">(Automatically assigned)</div>
                </div>
                <div class="mb-3">
                  <label class="form-label">Lot ID</label>
                  <input :value="bookingModal.lot.id" class="form-control" readonly>
                </div>
                <div class="mb-3">
                  <label class="form-label">User ID</label>
                  <input :value="userId" class="form-control" readonly>
                </div>
                <div class="mb-3">
                  <label class="form-label">Vehicle Number</label>
                  <input v-model="bookingModal.vehicleNumber" class="form-control" required>
                </div>
                <div v-if="bookingModal.error" class="alert alert-danger">{{ bookingModal.error }}</div>
                <div class="d-flex justify-content-end">
                  <button type="submit" class="btn btn-primary me-2" :disabled="bookingModal.loading">Reserve</button>
                  <button type="button" class="btn btn-secondary" @click="closeBookingModal">Cancel</button>
                </div>
                </form>
              </div>
            </div>
          </div>
        </div>
      
      <div v-if="releaseModal.show" class="modal-backdrop">
        <div class="modal-dialog modal-dialog-centered">
          <div class="modal-content">
            <div class="modal-header">
              <h5 class="modal-title">Release Parking Spot</h5>
              <button type="button" class="btn-close" @click="closeReleaseModal"></button>
            </div>
            <div class="modal-body">
              <form @submit.prevent="confirmRelease">
                <div class="mb-3">
                  <label class="form-label">Slot ID</label>
                  <input :value="releaseModal.reservation?.spot_id" class="form-control" readonly>
                </div>
                <div class="mb-3">
                  <label class="form-label">Vehicle Number</label>
                  <input :value="releaseModal.reservation?.vehicle_number" class="form-control" readonly>
                </div>
                <div class="mb-3">
                  <label class="form-label">Parking Time</label>
                  <input :value="formatDate(releaseModal.reservation?.parking_time)" class="form-control" readonly>
                </div>
                <div class="mb-3">
                  <label class="form-label">Releasing Time</label>
                  <input :value="releaseModal.leavingTime ? formatDate(releaseModal.leavingTime) : formatDate(new Date())" class="form-control" readonly>
                </div>
                <div class="mb-3">
                  <label class="form-label">Total Cost</label>
                  <input :value="releaseModal.loading ? 'Calculating...' : (releaseModal.cost !== '' ? '₹' + releaseModal.cost : '')" class="form-control fw-bold text-success" readonly>
                </div>
                <div v-if="releaseModal.error" class="alert alert-danger">{{ releaseModal.error }}</div>
                <div class="d-flex justify-content-end">
                  <button type="submit" class="btn btn-primary me-2" :disabled="releaseModal.loading">Confirm Release</button>
                  <button type="button" class="btn btn-secondary" @click="closeReleaseModal">Cancel</button>
                </div>
              </form>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { Chart } from 'vue-chartjs'
import {
  Chart as ChartJS,
  BarController, BarElement, CategoryScale, LinearScale, Tooltip, Legend,
  ArcElement, DoughnutController
} from 'chart.js'
ChartJS.register(BarController, BarElement, CategoryScale, LinearScale, Tooltip, Legend, ArcElement, DoughnutController)

export default {
  name: 'UserDashboard',
  components: { Chart },
  data() {
    return {
      tab: 'home',
      searchQuery: '',
      lots: [],
      bookingModal: {
        show: false,
        lot: null,
        assignedSpotId: '',
        assignedSpotNumber: '',
        vehicleNumber: '',
        error: '',
        loading: false
      },
      releaseModal: {
        show: false,
        reservation: null,
        leavingTime: '',
        cost: '',
        loading: false,
        error: ''
      },
      reservations: [],
      userProfile: {
        email: '',
        username: '',
        address: '',
        pincode: '',
        loading: false,
        error: '',
        success: ''
      },
      summaryChartData: null,
      summaryChartOptions: { responsive: true, plugins: { legend: { display: false } }, scales: { y: { beginAtZero: true } } },
      costPieChartData: null,
      costPieChartOptions: { 
        responsive: true, 
        plugins: { 
          legend: { display: true, position: 'bottom' },
          tooltip: {
            callbacks: {
              label: function(context) {
                return context.label + ': ₹' + context.parsed.toFixed(2);
              }
            }
          }
        }
      },
      totalCostSpent: 0,
      csvExport: {
        loading: false,
        message: ''
      },
    }
  },
  mounted() {
    this.fetchLots();
    this.fetchReservations();
    this.fetchProfile();
  },
  watch: {
    reservations: {
      handler() {
        this.prepareSummaryChart();
      },
      deep: true
    }
  },
  methods: {
    logout() {
      localStorage.removeItem('jwt_token');
      this.$router.push('/loginuser');
    },
    async fetchLots() {
      try {
        const res = await fetch('http://localhost:5000/lots');
        this.lots = res.ok ? await res.json() : [];
      } catch (e) {
        this.lots = [];
      }
    },
    async openBookingModal(lot) {
      this.bookingModal = {
        show: true,
        lot: lot,
        assignedSpotId: '',
        assignedSpotNumber: '',
        vehicleNumber: '',
        error: '',
        loading: false
      };
      
      try {
        const res = await fetch(`http://localhost:5000/lots/${lot.id}/available_spot`, {
          headers: { 'Authorization': `Bearer ${localStorage.getItem('jwt_token')}` }
        });
        if (res.ok) {
          const spot = await res.json();
          this.bookingModal.assignedSpotId = spot.id;
          this.bookingModal.assignedSpotNumber = spot.spot_number;
        }
      } catch (e) {
        // Handle error silently
      }
    },
    closeBookingModal() {
      this.bookingModal = {
        show: false,
        lot: null,
        assignedSpotId: '',
        assignedSpotNumber: '',
        vehicleNumber: '',
        error: '',
        loading: false
      };
    },
    async reserveSpot() {
      this.bookingModal.error = '';
      this.bookingModal.loading = true;
      try {
        const res = await fetch('http://localhost:5000/reserve', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${localStorage.getItem('jwt_token')}`
          },
          body: JSON.stringify({
            user_id: this.userId,
            lot_id: this.bookingModal.lot.id,
            spot_id: this.bookingModal.assignedSpotId,
            vehicle_number: this.bookingModal.vehicleNumber
          })
        });
        const data = await res.json();
        if (res.ok) {
          this.closeBookingModal();
          this.fetchLots();
          this.fetchReservations();
        } else {
          this.bookingModal.error = data.message || 'Booking failed';
        }
      } catch (e) {
        this.bookingModal.error = 'Network error';
      }
      this.bookingModal.loading = false;
    },
    async fetchReservations() {
      try {
        const res = await fetch('http://localhost:5000/user/reservations', {
          headers: { 'Authorization': `Bearer ${localStorage.getItem('jwt_token')}` }
        });
        this.reservations = res.ok ? await res.json() : [];
      } catch (e) {
        this.reservations = [];
      }
    },
    openReleaseModal(reservation) {
      const now = new Date();
      const start = new Date(reservation.parking_time);
      const duration = Math.max((now - start) / 3600000, 1.0);
      const price = reservation.lot_price_per_hour || reservation.price_per_hour || reservation.price || 0;
      
      this.releaseModal = {
        show: true,
        reservation: reservation,
        leavingTime: '',
        cost: price ? (price * duration).toFixed(2) : '',
        loading: false,
        error: ''
      };
    },
    closeReleaseModal() {
      this.releaseModal = {
        show: false,
        reservation: null,
        leavingTime: '',
        cost: '',
        loading: false,
        error: ''
      };
    },
    async confirmRelease() {
      this.releaseModal.loading = true;
      this.releaseModal.error = '';
      try {
        const res = await fetch('http://localhost:5000/user/release', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${localStorage.getItem('jwt_token')}`
          },
          body: JSON.stringify({ reservation_id: this.releaseModal.reservation.id })
        });
        const data = await res.json();
        if (res.ok) {
          this.releaseModal.leavingTime = data.leaving_time;
          this.releaseModal.cost = data.cost;
          this.releaseModal.loading = false;
          setTimeout(() => {
            this.closeReleaseModal();
            this.fetchReservations();
            this.fetchLots();
          }, 2000);
        } else {
          this.releaseModal.error = data.message || 'Release failed';
          this.releaseModal.loading = false;
        }
      } catch (e) {
        this.releaseModal.error = 'Network error';
        this.releaseModal.loading = false;
      }
    },
    formatDate(dt) {
      if (!dt) return '';
      return new Date(dt).toLocaleString();
    },
    async fetchProfile() {
      this.userProfile.loading = true;
      this.userProfile.error = '';
      try {
        const res = await fetch('http://localhost:5000/user/profile', {
          headers: { 'Authorization': `Bearer ${localStorage.getItem('jwt_token')}` }
        });
        if (res.ok) {
          const data = await res.json();
          this.userProfile.email = data.email;
          this.userProfile.username = data.username;
          this.userProfile.address = data.address;
          this.userProfile.pincode = data.pincode;
        } else {
          this.userProfile.error = 'Failed to load profile.';
        }
      } catch (e) {
        this.userProfile.error = 'Network error.';
      }
      this.userProfile.loading = false;
    },
    async saveProfile() {
      this.userProfile.error = '';
      this.userProfile.success = '';
      try {
        const res = await fetch('http://localhost:5000/user/profile', {
          method: 'PUT',
          headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${localStorage.getItem('jwt_token')}`
          },
          body: JSON.stringify({
            email: this.userProfile.email,
            username: this.userProfile.username,
            address: this.userProfile.address,
            pincode: this.userProfile.pincode
          })
        });
        if (res.ok) {
          this.userProfile.success = 'Profile updated successfully!';
        } else {
          const data = await res.json();
          this.userProfile.error = data.message || 'Failed to update profile.';
        }
      } catch (e) {
        this.userProfile.error = 'Network error.';
      }
    },
    prepareSummaryChart() {
      const lotCounts = {};
      const lotCosts = {};
      let totalCost = 0;
      
      this.reservations.forEach(r => {
        if (r.leaving_time && r.lot_name) {
          lotCounts[r.lot_name] = (lotCounts[r.lot_name] || 0) + 1;
          const cost = r.cost || 0;
          lotCosts[r.lot_name] = (lotCosts[r.lot_name] || 0) + cost;
          totalCost += cost;
        }
      });
      
      const labels = Object.keys(lotCounts);
      const data = Object.values(lotCounts);
      this.summaryChartData = labels.length ? {
        labels,
        datasets: [{
          label: 'Used Spots',
          data,
          backgroundColor: '#36A2EB'
        }]
      } : null;
      
      const costLabels = Object.keys(lotCosts);
      const costData = Object.values(lotCosts);
      const colors = ['#FF6384', '#36A2EB', '#FFCE56', '#4BC0C0', '#9966FF', '#FF9F40'];
      
      this.costPieChartData = costLabels.length ? {
        labels: costLabels,
        datasets: [{
          data: costData,
          backgroundColor: colors.slice(0, costLabels.length),
          borderWidth: 2,
          borderColor: '#fff'
        }]
      } : null;
      
      this.totalCostSpent = totalCost;
    },
    async exportCSV() {
      this.csvExport.loading = true;
      this.csvExport.message = '';
      try {
        const res = await fetch('http://localhost:5000/user/export/csv', {
          method: 'GET',
          headers: {
            'Authorization': `Bearer ${localStorage.getItem('jwt_token')}`
          }
        });
        
        if (res.ok) {
          const contentDisposition = res.headers.get('content-disposition');
          let filename = 'parking_history.csv';
          if (contentDisposition) {
            const filenameMatch = contentDisposition.match(/filename="(.+)"/);
            if (filenameMatch) {
              filename = filenameMatch[1];
            }
          }
          
          const blob = await res.blob();
          const url = window.URL.createObjectURL(blob);
          const a = document.createElement('a');
          a.href = url;
          a.download = filename;
          document.body.appendChild(a);
          a.click();
          window.URL.revokeObjectURL(url);
          document.body.removeChild(a);
          
          this.csvExport.message = 'CSV file downloaded successfully!';
          setTimeout(() => {
            this.csvExport.message = '';
          }, 3000);
        } else {
          const data = await res.json();
          this.csvExport.message = data.message || 'Failed to download CSV file';
        }
      } catch (e) {
        this.csvExport.message = 'Network error while downloading CSV file';
      }
      this.csvExport.loading = false;
    },
  },
  computed: {
    filteredLots() {
      if (!this.searchQuery) return this.lots;
      const q = this.searchQuery.toLowerCase();
      return this.lots.filter(lot =>
        (lot.name && lot.name.toLowerCase().includes(q)) ||
        (lot.address && lot.address.toLowerCase().includes(q)) ||
        (lot.pincode && lot.pincode.toLowerCase().includes(q))
      );
    },
    userId() {
      const token = localStorage.getItem('jwt_token');
      if (!token) return '';
      try {
        const payload = JSON.parse(atob(token.split('.')[1]));
        return payload.user_id;
      } catch {
        return '';
      }
    }
  }
}
</script>

<style scoped>
.navbar {
  border-radius: 0 0 10px 10px;
}
.nav-link.active {
  font-weight: bold;
  text-decoration: underline;
}
.navbar-brand {
  font-weight: 600;
  font-size: 1.3rem;
}
.modal-backdrop {
  position: fixed;
  top: 0; left: 0; right: 0; bottom: 0;
  background: rgba(0,0,0,0.85);
  z-index: 1050;
  display: flex;
  align-items: center;
  justify-content: center;
}
.modal-content {
  background: #fff !important;
  color: #222;
  border-radius: 14px;
  box-shadow: 0 2px 24px rgba(0,0,0,0.25);
  max-width: 540px;
  width: 100%;
  padding: 32px 32px 24px 32px;
  font-size: 1.18rem;
  font-weight: 500;
}
.modal-title {
  font-size: 1.5rem;
  font-weight: 600;
}
.modal-body label, .modal-body input, .modal-body div, .modal-body button {
  font-size: 1.1rem;
}
.btn {
  font-size: 1.1rem;
}
.card {
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}
.card-title {
  color: #495057;
  font-weight: 600;
}
.text-success {
  color: #28a745 !important;
}
.chart-container {
  position: relative;
  width: 100%;
}
.chart-container canvas {
  max-height: 300px !important;
}
</style> 