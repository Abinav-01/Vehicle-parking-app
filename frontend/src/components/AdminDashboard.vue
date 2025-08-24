<template>
  <div>
    <!-- Navigation Bar -->
    <nav class="navbar navbar-expand-lg navbar-dark bg-dark">
      <div class="container-fluid">
        <a class="navbar-brand" href="#">Admin Dashboard</a>
        <ul class="navbar-nav me-auto mb-2 mb-lg-0">
          <li class="nav-item">
            <a class="nav-link" :class="{active: tab==='home'}" href="#" @click.prevent="tab='home'">Home</a>
          </li>
          <li class="nav-item">
            <a class="nav-link" :class="{active: tab==='users'}" href="#" @click.prevent="tab='users'">Users</a>
          </li>
          <li class="nav-item">
            <a class="nav-link" :class="{active: tab==='search'}" href="#" @click.prevent="tab='search'">Search</a>
          </li>
          <li class="nav-item">
            <a class="nav-link" :class="{active: tab==='summary'}" href="#" @click.prevent="tab='summary'">Summary</a>
          </li>
        </ul>
        <button class="btn btn-outline-light" @click="logout">Logout</button>
      </div>
    </nav>

    <div class="container mt-4">
      <!-- Home Tab -->
      <div v-if="tab==='home'">
        <h2>Parking Lots</h2>
        <div class="row">
          <div v-for="lot in lotsWithOccupancy" :key="lot.id" class="col-md-6 col-lg-4 mb-4">
            <div class="card h-100">
              <div class="card-body">
                <h5 class="card-title">{{ lot.name }}</h5>
                <div class="mb-2">
                  <span class="text-muted">Occupied: {{ lot.occupiedCount }} / {{ lot.number_of_spots }}</span>
                </div>
                <p class="card-text">
                  Address: {{ lot.address || 'N/A' }}<br>
                  Pincode: {{ lot.pincode || 'N/A' }}<br>
                  Price/Hour: ₹{{ lot.price_per_hour }}
                </p>
                <div class="d-flex flex-wrap gap-1 mb-2">
                  <span v-for="spot in lot.spots" :key="spot.id"
                        class="spot-box"
                        :class="{'bg-success': spot.status==='A', 'bg-danger': spot.status!=='A'}"
                        @click="onSpotClick(spot)">
                    {{ spot.status === 'A' ? 'A' : 'O' }}
                  </span>
                </div>
                <button class="btn btn-primary btn-sm me-2" @click="editLot(lot)">Edit</button>
                <button class="btn btn-danger btn-sm" @click="deleteLot(lot.id)">Delete</button>
              </div>
            </div>
          </div>
        </div>
        <button class="btn btn-success mt-3" @click="showAddLotModal = true">+ Add Lot</button>
        <div v-if="error" class="alert alert-danger mt-3">{{ error }}</div>
        <div v-if="success" class="alert alert-success mt-3">{{ success }}</div>
      </div>
      
      <div v-if="showAddLotModal" class="modal-backdrop">
        <div class="modal-dialog modal-dialog-centered">
          <div class="modal-content">
            <div class="modal-header">
              <h5 class="modal-title">Add Parking Lot</h5>
              <button type="button" class="btn-close" @click="closeAddLotModal"></button>
            </div>
            <div class="modal-body">
              <form @submit.prevent="createLot">
                <div class="mb-3">
                  <label class="form-label">Prime Location Name</label>
                  <input v-model="newLot.name" type="text" class="form-control" placeholder="Name" required>
                </div>
                <div class="mb-3">
                  <label class="form-label">Address</label>
                  <input v-model="newLot.address" type="text" class="form-control" placeholder="Address">
                </div>
                <div class="mb-3">
                  <label class="form-label">Pincode</label>
                  <input v-model="newLot.pincode" type="text" class="form-control" placeholder="Pincode">
                </div>
                <div class="mb-3">
                  <label class="form-label">Price per Hour</label>
                  <input v-model.number="newLot.price_per_hour" type="number" class="form-control" placeholder="Price/Hour" required>
                </div>
                <div class="mb-3">
                  <label class="form-label">Maximum Spots</label>
                  <input v-model.number="newLot.number_of_spots" type="number" class="form-control" placeholder="Spots" required>
                </div>
                <div class="d-flex justify-content-end">
                  <button type="submit" class="btn btn-success me-2">Add</button>
                  <button type="button" class="btn btn-secondary" @click="closeAddLotModal">Cancel</button>
                </div>
              </form>
            </div>
          </div>
        </div>
      </div>
      
      <div v-if="tab==='users'">
        <h2>Registered Users</h2>
        <table class="table table-bordered mt-3">
          <thead>
            <tr>
              <th>User ID</th>
              <th>Email</th>
              <th>Full Name</th>
              <th>Address</th>
              <th>Pincode</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="user in users" :key="user.email">
              <td>{{ user.id }}</td>
              <td>{{ user.email }}</td>
              <td>{{ user.username }}</td>
              <td>{{ user.address }}</td>
              <td>{{ user.pincode }}</td>
            </tr>
          </tbody>
        </table>
        <div v-if="error" class="alert alert-danger mt-3">{{ error }}</div>
      </div>
      <!-- Search Tab -->
      <div v-if="tab==='search'">
        <h2>Search Parking Lots</h2>
        <div class="row mb-3">
          <div class="col-md-3">
            <label class="form-label">Search by</label>
            <select v-model="searchType" class="form-select">
              <option value="location">Parking spot by location</option>
              <option value="user">User ID</option>
            </select>
          </div>
          <div class="col-md-6">
            <label class="form-label">Search string</label>
            <input v-model="searchQuery" class="form-control" :placeholder="searchType==='user' ? 'Enter user ID...' : 'Enter location, name, or pincode...'">
          </div>
        </div>
        <div class="row">
          <div v-for="lot in filteredLots" :key="lot.id" class="col-md-6 col-lg-4 mb-4">
            <div class="card h-100">
              <div class="card-body">
                <h5 class="card-title">{{ lot.name }}</h5>
                <div class="mb-2">
                  <span class="text-muted">Occupied: {{ lot.occupiedCount }} / {{ lot.number_of_spots }}</span>
                </div>
                <p class="card-text">
                  Address: {{ lot.address || 'N/A' }}<br>
                  Pincode: {{ lot.pincode || 'N/A' }}<br>
                  Price/Hour: ₹{{ lot.price_per_hour }}
                </p>
                <div class="d-flex flex-wrap gap-1 mb-2">
                  <span v-for="spot in lot.spots" :key="spot.id"
                        class="spot-box"
                        :class="spotBoxClass(spot)"
                        @click="onSpotClick(spot)">
                    {{ spot.status === 'A' ? 'A' : 'O' }}
                  </span>
                </div>
                <button class="btn btn-primary btn-sm me-2" @click="editLot(lot)">Edit</button>
                <button class="btn btn-danger btn-sm" @click="deleteLot(lot.id)">Delete</button>
              </div>
            </div>
          </div>
        </div>
        <div v-if="filteredLots.length === 0" class="alert alert-info">No parking lots found.</div>
      </div>
      <!-- Summary Tab -->
      <div v-if="tab==='summary'">
        <h2>Summary</h2>
        
        <!-- Total Revenue Card -->
        <div class="row mb-4">
          <div class="col-12">
            <div class="card bg-success text-white">
              <div class="card-body text-center">
                <h4 class="card-title">Total Revenue Generated</h4>
                <h2 class="display-4">₹{{ totalRevenue.toFixed(2) }}</h2>
                <p class="card-text">Total revenue from all parking lots</p>
              </div>
            </div>
          </div>
        </div>
        
        <div class="row">
          <div class="col-md-6 mb-4">
            <h5 class="text-center">Revenue by Parking Lot</h5>
            <div class="chart-container" style="height: 300px;">
              <Chart v-if="revenueChartData" :type="'pie'" :data="revenueChartData" :options="pieOptions" />
            </div>
          </div>
          <div class="col-md-6 mb-4">
            <h5 class="text-center">Available vs Occupied Spots</h5>
            <div class="chart-container" style="height: 300px;">
              <Chart v-if="occupancyChartData" :type="'bar'" :data="occupancyChartData" :options="barOptions" />
            </div>
          </div>
        </div>
      </div>
      <!-- Edit Lot Modal (simple inline form for now) -->
      <div v-if="editingLot" class="modal-backdrop">
        <div class="modal-dialog modal-dialog-centered">
          <div class="modal-content">
            <div class="modal-header">
              <h5 class="modal-title">Edit Parking Lot</h5>
              <button type="button" class="btn-close" @click="editingLot=null"></button>
            </div>
            <div class="modal-body">
              <form @submit.prevent="updateLot">
                <div class="mb-3">
                  <label class="form-label">Prime Location Name</label>
                  <input v-model="editingLot.name" class="form-control" placeholder="Name" required>
                </div>
                <div class="mb-3">
                  <label class="form-label">Address</label>
                  <input v-model="editingLot.address" class="form-control" placeholder="Address">
                </div>
                <div class="mb-3">
                  <label class="form-label">Pincode</label>
                  <input v-model="editingLot.pincode" class="form-control" placeholder="Pincode">
                </div>
                <div class="mb-3">
                  <label class="form-label">Price/Hour</label>
                  <input v-model.number="editingLot.price_per_hour" class="form-control" placeholder="Price/Hour" required>
                </div>
                <div class="mb-3">
                  <label class="form-label">Maximum Spots</label>
                  <input v-model.number="editingLot.number_of_spots" class="form-control" placeholder="Maximum Spots" required>
                </div>
                <div v-if="warning" class="alert alert-warning">{{ warning }}</div>
                <button type="submit" class="btn btn-primary">Save</button>
                <button type="button" class="btn btn-secondary ms-2" @click="editingLot=null">Cancel</button>
              </form>
            </div>
          </div>
        </div>
      </div>
      <!-- Delete Confirmation Modal -->
      <div v-if="showDeleteConfirm" class="modal-backdrop">
        <div class="modal-dialog modal-dialog-centered">
          <div class="modal-content">
            <div class="modal-header">
              <h5 class="modal-title">Confirm Delete</h5>
              <button type="button" class="btn-close" @click="cancelDeleteLot"></button>
            </div>
            <div class="modal-body">
              <p>Are you sure you want to delete this parking lot?</p>
              <div class="d-flex justify-content-end">
                <button class="btn btn-danger me-2" @click="confirmDeleteLot">Delete</button>
                <button class="btn btn-secondary" @click="cancelDeleteLot">Cancel</button>
              </div>
            </div>
          </div>
        </div>
      </div>
      
      <div v-if="spotModal.show" class="modal-backdrop">
        <div class="modal-dialog modal-dialog-centered">
          <div class="modal-content">
            <div class="modal-header">
              <h5 class="modal-title">Parking Spot Details</h5>
              <button type="button" class="btn-close" @click="closeSpotModal"></button>
            </div>
            <div class="modal-body">
              <div v-if="spotModal.loading">Loading...</div>
              <div v-else-if="spotModal.spot">
                <div class="mb-2"><b>ID:</b> {{ spotModal.spot.id }}</div>
                <div class="mb-2"><b>Status:</b> <span :class="{'text-success': spotModal.spot.status==='A', 'text-danger': spotModal.spot.status!=='A'}">{{ spotModal.spot.status }}</span></div>
                <template v-if="spotModal.spot.status === 'A'">
                  <button class="btn btn-danger me-2" @click="deleteSpot">Delete</button>
                  <button class="btn btn-secondary" @click="closeSpotModal">Close</button>
                </template>
                <template v-else>
                  <div class="mb-2"><b>Customer ID:</b> {{ spotModal.spot.reservation.customer_id }}</div>
                  <div class="mb-2"><b>Customer Name:</b> {{ spotModal.spot.reservation.customer_name }}</div>
                  <div class="mb-2"><b>Customer Email:</b> {{ spotModal.spot.reservation.customer_email }}</div>
                  <div class="mb-2"><b>Vehicle Number:</b> {{ spotModal.spot.reservation.vehicle_number }}</div>
                  <div class="mb-2"><b>Date/Time of Parking:</b> {{ spotModal.spot.reservation.parking_time }}</div>
                  <div class="mb-2"><b>Est. Parking Cost:</b> {{ spotModal.spot.reservation.cost }}</div>
                  <button class="btn btn-secondary" @click="closeSpotModal">Close</button>
                </template>
              </div>
              <div v-else-if="spotModal.error" class="alert alert-danger">{{ spotModal.error }}</div>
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
  PieController, BarController, ArcElement, BarElement, CategoryScale, LinearScale, Tooltip, Legend
} from 'chart.js'
ChartJS.register(PieController, BarController, ArcElement, BarElement, CategoryScale, LinearScale, Tooltip, Legend)

export default {
  name: 'AdminDashboard',
  components: { Chart },
  data() {
    return {
      tab: 'home',
      lots: [],
      newLot: {
        name: '',
        address: '',
        pincode: '',
        price_per_hour: '',
        number_of_spots: ''
      },
      editingLot: null,
      showAddLotModal: false,
      showDeleteConfirm: false,
      lotToDelete: null,
      error: '',
      success: '',
      warning: '',
      spotModal: {
        show: false,
        loading: false,
        spot: null,
        error: '',
        canDelete: false
      },
      users: [],
      searchQuery: '',
      searchType: 'location',
      revenueData: [],
      revenueChartData: null,
      occupancyChartData: null,
      pieOptions: { responsive: true, plugins: { legend: { position: 'bottom' } } },
      barOptions: { responsive: true, plugins: { legend: { position: 'top' } }, scales: { y: { beginAtZero: true } } },
    }
  },
  mounted() {
    this.fetchLots();
    this.fetchUsers();
    this.fetchRevenue();
  },
  computed: {
    lotsWithOccupancy() {
      if (!this.lots || !this.lots.length) return [];
      return this.lots.map(lot => ({
        ...lot,
        occupiedCount: lot.spots ? lot.spots.filter(s => s.status !== 'A').length : 0
      }));
    },
    totalRevenue() {
      return this.revenueData.reduce((total, lot) => total + (lot.revenue || 0), 0);
    },
    filteredLots() {
      if (!this.lots || !this.lots.length) return [];
      if (!this.searchQuery) {
        // Add occupancy count to all lots
        return this.lotsWithOccupancy;
      }
      const q = this.searchQuery.toLowerCase();
      if (this.searchType === 'location') {
        return this.lots
          .filter(lot =>
            (lot.name && lot.name.toLowerCase().includes(q)) ||
            (lot.address && lot.address.toLowerCase().includes(q)) ||
            (lot.pincode && lot.pincode.toLowerCase().includes(q))
          )
          .map(lot => ({
            ...lot,
            occupiedCount: lot.spots ? lot.spots.filter(s => s.status !== 'A').length : 0
          }));
      } else if (this.searchType === 'user') {
        // Find all lots with at least one spot reserved by this user ID
        return this.lots
          .map(lot => {
            const userId = this.searchQuery.trim();
            const spots = lot.spots ? lot.spots.map(spot => {
              if (spot.status !== 'A' && spot.reservation && String(spot.reservation.customer_id) === userId) {
                return { ...spot, highlight: true };
              }
              return { ...spot, highlight: false };
            }) : [];
            return {
              ...lot,
              spots,
              occupiedCount: spots.filter(s => s.status !== 'A').length
            };
          })
          .filter(lot => lot.spots.some(s => s.highlight));
      }
      return [];
    }
  },
  watch: {
    lots: {
      handler() {
        this.prepareOccupancyChart();
      },
      deep: true
    },
    revenueData() {
      this.prepareRevenueChart();
    },
    tab(newTab) {
      if (newTab === 'users') {
        this.fetchUsers();
      }
      if (newTab === 'summary') {
        this.fetchRevenue();
        this.prepareOccupancyChart();
      }
    }
  },
  methods: {
    logout() {
      localStorage.removeItem('jwt_token');
      this.$router.push('/loginuser');
    },
    async fetchLots() {
      this.error = '';
      const token = localStorage.getItem('jwt_token');
      try {
        const res = await fetch('http://localhost:5000/admin/lots', {
          headers: { 'Authorization': `Bearer ${token}` }
        });
        if (res.ok) {
          const lots = await res.json();
          // Fetch spots for each lot
          for (const lot of lots) {
            lot.spots = await this.fetchSpots(lot.id);
          }
          this.lots = lots;
        } else {
          this.error = 'Failed to fetch lots';
        }
      } catch (e) {
        this.error = 'Network error';
      }
    },
    async fetchSpots(lotId) {
      const token = localStorage.getItem('jwt_token');
      try {
        const res = await fetch(`http://localhost:5000/admin/lots/${lotId}/spots`, {
          headers: { 'Authorization': `Bearer ${token}` }
        });
        if (res.ok) {
          return await res.json();
        }
      } catch (e) {
        console.error(e);
      }
      return [];
    },
    async createLot() {
      this.error = '';
      this.success = '';
      const token = localStorage.getItem('jwt_token');
      try {
        const res = await fetch('http://localhost:5000/admin/lots', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${token}`
          },
          body: JSON.stringify(this.newLot)
        });
        const data = await res.json();
        if (res.ok) {
          this.success = 'Parking lot created!';
          this.newLot = { name: '', address: '', pincode: '', price_per_hour: '', number_of_spots: '' };
          this.showAddLotModal = false;
          this.fetchLots();
          setTimeout(() => { this.success = ''; }, 3000);
        } else {
          this.error = data.message || 'Failed to create lot';
          setTimeout(() => { this.error = ''; }, 3000);
        }
      } catch (e) {
        this.error = 'Network error';
        setTimeout(() => { this.error = ''; }, 3000);
      }
    },
    closeAddLotModal() {
      this.showAddLotModal = false;
      this.newLot = { name: '', address: '', pincode: '', price_per_hour: '', number_of_spots: '' };
    },
    editLot(lot) {
      // Clone the lot object for editing
      this.editingLot = { ...lot };
      this.warning = '';
    },
    async updateLot() {
      this.error = '';
      this.success = '';
      this.warning = '';
      // Count booked spots
      const lot = this.lots.find(l => l.id === this.editingLot.id);
      const bookedCount = lot.spots.filter(s => s.status !== 'A').length;
      if (Number(this.editingLot.number_of_spots) < bookedCount) {
        this.warning = `Cannot set maximum spots below the number of booked spots (${bookedCount}).`;
        return;
      }
      const token = localStorage.getItem('jwt_token');
      try {
        const res = await fetch(`http://localhost:5000/admin/lots/${this.editingLot.id}`, {
          method: 'PUT',
          headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${token}`
          },
          body: JSON.stringify(this.editingLot)
        });
        const data = await res.json();
        if (res.ok) {
          this.success = 'Parking lot updated!';
          this.editingLot = null;
          this.fetchLots();
          setTimeout(() => { this.success = ''; }, 3000);
        } else {
          this.error = data.message || 'Failed to update lot';
          setTimeout(() => { this.error = ''; }, 3000);
        }
      } catch (e) {
        this.error = 'Network error';
        setTimeout(() => { this.error = ''; }, 3000);
      }
    },
    deleteLot(lotId) {
      this.lotToDelete = lotId;
      this.showDeleteConfirm = true;
    },
    async confirmDeleteLot() {
      this.error = '';
      this.success = '';
      const token = localStorage.getItem('jwt_token');
      try {
        const res = await fetch(`http://localhost:5000/admin/lots/${this.lotToDelete}`, {
          method: 'DELETE',
          headers: { 'Authorization': `Bearer ${token}` }
        });
        const data = await res.json();
        if (res.ok) {
          this.success = 'Parking lot deleted!';
          this.fetchLots();
          setTimeout(() => { this.success = ''; }, 3000);
        } else {
          this.error = data.message || 'Failed to delete lot';
          setTimeout(() => { this.error = ''; }, 3000);
        }
      } catch (e) {
        this.error = 'Network error';
        setTimeout(() => { this.error = ''; }, 3000);
      }
      this.showDeleteConfirm = false;
      this.lotToDelete = null;
    },
    cancelDeleteLot() {
      this.showDeleteConfirm = false;
      this.lotToDelete = null;
    },
    async onSpotClick(spot) {
      this.spotModal.show = true;
      this.spotModal.loading = true;
      this.spotModal.spot = null;
      this.spotModal.error = '';
      this.spotModal.canDelete = false;
      const token = localStorage.getItem('jwt_token');
      try {
        const res = await fetch(`http://localhost:5000/admin/spots/${spot.id}`, {
          headers: { 'Authorization': `Bearer ${token}` }
        });
        if (res.ok) {
          const data = await res.json();
          this.spotModal.spot = data;
          this.spotModal.canDelete = data.status === 'A';
        } else {
          this.spotModal.error = 'Failed to fetch spot details';
        }
      } catch (e) {
        this.spotModal.error = 'Network error';
      }
      this.spotModal.loading = false;
    },
    async deleteSpot() {
      if (!this.spotModal.spot || this.spotModal.spot.status !== 'A') return;
      const token = localStorage.getItem('jwt_token');
      try {
        const res = await fetch(`http://localhost:5000/admin/spots/${this.spotModal.spot.id}`, {
          method: 'DELETE',
          headers: { 'Authorization': `Bearer ${token}` }
        });
        const data = await res.json();
        if (res.ok) {
          this.success = 'Spot deleted!';
          setTimeout(() => { this.success = ''; }, 3000);
          this.spotModal.show = false;
          this.fetchLots();
        } else {
          this.spotModal.error = data.message || 'Failed to delete spot';
        }
      } catch (e) {
        this.spotModal.error = 'Network error';
      }
    },
         closeSpotModal() {
       this.spotModal.show = false;
       this.spotModal.spot = null;
       this.spotModal.error = '';
     },
    async fetchUsers() {
      this.error = '';
      const token = localStorage.getItem('jwt_token');
      try {
        const res = await fetch('http://localhost:5000/admin/users', {
          headers: { 'Authorization': `Bearer ${token}` }
        });
        if (res.ok) {
          this.users = await res.json();
        } else {
          this.error = 'Failed to fetch users';
        }
      } catch (e) {
        this.error = 'Network error';
      }
    },
    async fetchRevenue() {
      const token = localStorage.getItem('jwt_token');
      try {
        const res = await fetch('http://localhost:5000/admin/lots/revenue', {
          headers: { 'Authorization': `Bearer ${token}` }
        });
        if (res.ok) {
          this.revenueData = await res.json();
        } else {
          this.revenueData = [];
        }
      } catch (e) {
        this.revenueData = [];
      }
    },
    prepareRevenueChart() {
      if (!this.revenueData || !this.revenueData.length) {
        this.revenueChartData = null;
        return;
      }
      this.revenueChartData = {
        labels: this.revenueData.map(lot => lot.lot_name || 'Unknown'),
        datasets: [{
          label: 'Revenue',
          data: this.revenueData.map(lot => lot.revenue || 0),
          backgroundColor: [
            '#FF6384', '#36A2EB', '#FFCE56', '#4BC0C0', '#9966FF', '#FF9F40', '#C9CBCF'
          ]
        }]
      }
    },
    prepareOccupancyChart() {
      if (!this.lots || !this.lots.length) {
        this.occupancyChartData = null;
        return;
      }
      this.occupancyChartData = {
        labels: this.lots.map(lot => lot.name),
        datasets: [
          {
            label: 'Available',
            backgroundColor: '#36A2EB',
            data: this.lots.map(lot => lot.spots ? lot.spots.filter(s => s.status === 'A').length : 0)
          },
          {
            label: 'Occupied',
            backgroundColor: '#FF6384',
            data: this.lots.map(lot => lot.spots ? lot.spots.filter(s => s.status !== 'A').length : 0)
          }
        ]
      }
    },
    spotBoxClass(spot) {
      return {
        'bg-success': spot.status === 'A',
        'bg-danger': spot.status !== 'A',
        'border border-warning border-3': spot.highlight
      };
    }
  }
}
</script>

<style scoped>
.spot-box {
  display: inline-block;
  width: 48px;
  height: 48px;
  color: #fff;
  text-align: center;
  border-radius: 6px;
  margin: 2px;
  font-size: 18px;
  padding: 2px 0;
}
.bg-success {
  background-color: #28a745 !important;
}
.bg-danger {
  background-color: #dc3545 !important;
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
}
.chart-container {
  position: relative;
  width: 100%;
}
.chart-container canvas {
  max-height: 300px !important;
}
.card {
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}
.display-4 {
  font-weight: 600;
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
</style> 