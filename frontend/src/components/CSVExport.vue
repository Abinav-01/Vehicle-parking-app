<template>
  <div class="csv-export">
    <div class="export-header">
      <h2>📄 Export Parking History</h2>
      <p>Download your complete parking history as a CSV file</p>
    </div>

    <div class="export-card">
      <div class="export-info">
        <h3>What's included in the CSV:</h3>
        <ul>
          <li>All your parking reservations</li>
          <li>Parking lot and spot details</li>
          <li>Entry and exit timestamps</li>
          <li>Duration and cost information</li>
          <li>Vehicle details and status</li>
        </ul>
      </div>

      <div class="export-actions">
        <button 
          @click="exportCSV" 
          :disabled="isProcessing"
          class="export-button"
          :class="{ 'processing': isProcessing }"
        >
          <span v-if="!isProcessing">📥 Export CSV</span>
          <span v-else>⏳ Processing...</span>
        </button>

        <div v-if="isProcessing" class="status-message">
          <p>Your CSV is being generated and will be sent to your email...</p>
        </div>

        <div v-if="exportStatus === 'success'" class="success-message">
          <p>✅ CSV export completed! Check your email.</p>
        </div>

        <div v-if="exportStatus === 'error'" class="error-message">
          <p>❌ Export failed. Please try again.</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'CSVExport',
  data() {
    return {
      isProcessing: false,
      exportStatus: null
    }
  },
  methods: {
    async exportCSV() {
      try {
        this.isProcessing = true;
        this.exportStatus = null;
        
        const token = localStorage.getItem('token');
        const response = await fetch('/user/export/csv', {
          method: 'POST',
          headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json'
          }
        });

        if (response.ok) {
          const data = await response.json();
          this.exportStatus = 'success';
          console.log('CSV export started:', data);
        } else {
          this.exportStatus = 'error';
        }
      } catch (error) {
        console.error('Error exporting CSV:', error);
        this.exportStatus = 'error';
      } finally {
        this.isProcessing = false;
      }
    }
  }
}
</script>

<style scoped>
.csv-export {
  max-width: 600px;
  margin: 0 auto;
  padding: 20px;
}

.export-header {
  text-align: center;
  margin-bottom: 30px;
}

.export-header h2 {
  color: #2c3e50;
  margin-bottom: 10px;
}

.export-header p {
  color: #7f8c8d;
}

.export-card {
  background: white;
  border-radius: 8px;
  padding: 24px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.export-info h3 {
  color: #2c3e50;
  margin-bottom: 15px;
}

.export-info ul {
  list-style: none;
  padding: 0;
}

.export-info li {
  padding: 8px 0;
  color: #7f8c8d;
  position: relative;
  padding-left: 20px;
}

.export-info li:before {
  content: "✓";
  position: absolute;
  left: 0;
  color: #27ae60;
  font-weight: bold;
}

.export-actions {
  margin-top: 24px;
  text-align: center;
}

.export-button {
  background: #3498db;
  color: white;
  border: none;
  padding: 12px 24px;
  border-radius: 6px;
  font-size: 16px;
  cursor: pointer;
  transition: background 0.2s;
}

.export-button:hover:not(:disabled) {
  background: #2980b9;
}

.export-button:disabled {
  background: #bdc3c7;
  cursor: not-allowed;
}

.export-button.processing {
  background: #f39c12;
}

.status-message {
  margin-top: 15px;
  color: #7f8c8d;
}

.success-message {
  margin-top: 15px;
  color: #27ae60;
}

.error-message {
  margin-top: 15px;
  color: #e74c3c;
}
</style> 