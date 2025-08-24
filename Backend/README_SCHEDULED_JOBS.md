# Parking App - Scheduled Jobs with Crontab

This document explains how to set up and use the scheduled jobs for the Vehicle Parking App using crontab instead of Celery beat scheduler.

## Overview

The parking app includes two types of scheduled jobs:

1. **Daily Reminders** - Send reminders to inactive users
2. **Monthly Reports** - Generate and send monthly activity reports

Plus one user-triggered async job:

3. **CSV Export** - Export user parking history as CSV file

## Prerequisites

1. **Redis Server** - Required for Celery (async tasks)
2. **Python Dependencies** - Install from `requirements.txt`
3. **Email Configuration** - Set up SMTP for sending emails
4. **Email Configuration** - For sending notifications and reports

## Installation

### 1. Install Dependencies

```bash
cd Backend
pip install -r requirements.txt
```

### 2. Set up Environment Variables

Copy `env_example.txt` to `.env` and configure:

```bash
cp env_example.txt .env
```

Edit `.env` with your configuration:

```env
# Flask Configuration
SECRET_KEY=your_secret_key_here

# Database Configuration
SQLALCHEMY_DATABASE_URI=sqlite:///parking.db

# Celery Configuration
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0

# Email Configuration (for Gmail)
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=True
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password
```

### 3. Start Redis Server

```bash
# On Ubuntu/Debian
sudo systemctl start redis-server

# On macOS with Homebrew
brew services start redis

# On Windows
redis-server
```

### 4. Set up Crontab

Use the provided script to set up crontab entries:

```bash
python setup_crontab.py setup
```

This will add the following crontab entries:

- **Daily Reminders**: Every day at 6:00 PM
- **Monthly Reports**: 1st day of every month at 9:00 AM

## Manual Job Execution

You can run the scheduled jobs manually for testing:

```bash
# Run daily reminders
python scheduled_jobs.py daily-reminders

# Run monthly reports
python scheduled_jobs.py monthly-reports

# Test CSV export
python test_csv_export.py
```

## Crontab Management

### View Current Crontab

```bash
python setup_crontab.py show
# or
crontab -l
```

### Remove Parking App Entries

```bash
python setup_crontab.py remove
```

### Manual Crontab Setup

If you prefer to set up crontab manually, add these entries:

```bash
# Edit crontab
crontab -e

# Add these lines:
# Daily reminders at 6:00 PM
0 18 * * * /usr/bin/python3 /path/to/Backend/scheduled_jobs.py daily-reminders >> /var/log/parking_daily_reminders.log 2>&1

# Monthly reports on 1st day at 9:00 AM
0 9 1 * * /usr/bin/python3 /path/to/Backend/scheduled_jobs.py monthly-reports >> /var/log/parking_monthly_reports.log 2>&1

# Weekly cleanup on Sundays at 2:00 AM
0 2 * * 0 /usr/bin/python3 /path/to/Backend/scheduled_jobs.py weekly-cleanup >> /var/log/parking_weekly_cleanup.log 2>&1
```

## Job Details

### 1. Daily Reminders

**Purpose**: Send reminders to users who haven't used the parking service recently.

**Logic**:
- Identifies users who haven't made reservations in the last 7 days
- Identifies users who have never made reservations
- Sends email reminders

**Schedule**: Daily at 6:00 PM

### 2. Monthly Reports

**Purpose**: Generate and send monthly activity reports to all users.

**Content**:
- Total bookings for the month
- Total amount spent
- Most used parking lot
- Parking lot usage breakdown
- Recent booking history

**Schedule**: 1st day of every month at 9:00 AM

### 3. CSV Export (User-Triggered)

**Purpose**: Export user's complete parking history as a CSV file.

**Features**:
- Comprehensive parking data export
- Includes reservation details, timestamps, costs
- Sent via email as attachment
- Async processing with status tracking

**Trigger**: User clicks "Export CSV" button in dashboard

## Logging

All scheduled jobs log their output to separate log files:

- `/var/log/parking_daily_reminders.log`
- `/var/log/parking_monthly_reports.log`

To monitor job execution:

```bash
# View recent daily reminder logs
tail -f /var/log/parking_daily_reminders.log

# View recent monthly report logs
tail -f /var/log/parking_monthly_reports.log

# Test CSV export functionality
python test_csv_export.py
```

## Troubleshooting

### Common Issues

1. **Permission Denied**
   ```bash
   # Make scripts executable
   chmod +x scheduled_jobs.py
   chmod +x setup_crontab.py
   ```

2. **Python Path Issues**
   - Ensure the correct Python path is used in crontab
   - Use absolute paths for all files

3. **Database Connection Issues**
   - Ensure the database file exists and is accessible
   - Check file permissions

4. **Email Not Sending**
   - Verify SMTP configuration in `.env`
   - Check if Gmail app password is correct
   - Ensure 2FA is enabled for Gmail

5. **Redis Connection Issues**
   - Ensure Redis server is running
   - Check Redis connection URL in `.env`

### Testing Jobs

Test individual jobs before setting up crontab:

```bash
# Test daily reminders
python scheduled_jobs.py daily-reminders

# Test monthly reports
python scheduled_jobs.py monthly-reports

# Test CSV export
python test_csv_export.py
```

### Debug Mode

To run jobs with more verbose output, modify the scheduled_jobs.py script to include debug logging.

## Customization

### Changing Schedule Times

Edit the crontab entries to change when jobs run:

```bash
# Example: Run daily reminders at 8:00 PM instead of 6:00 PM
0 20 * * * /usr/bin/python3 /path/to/Backend/scheduled_jobs.py daily-reminders >> /var/log/parking_daily_reminders.log 2>&1
```

### Crontab Format

```
minute hour day month weekday command
```

Examples:
- `0 18 * * *` - Every day at 6:00 PM
- `0 9 1 * *` - 1st day of every month at 9:00 AM
- `0 2 * * 0` - Every Sunday at 2:00 AM

### Adding New Jobs

To add new scheduled jobs:

1. Add the job function to `scheduled_jobs.py`
2. Add the crontab entry using `setup_crontab.py` or manually
3. Test the job manually first

## Security Considerations

1. **File Permissions**: Ensure log files and scripts have appropriate permissions
2. **Environment Variables**: Keep sensitive information in `.env` file
3. **Database Access**: Use appropriate database user permissions
4. **Email Security**: Use app passwords for Gmail, not regular passwords

## Monitoring

Set up monitoring for job execution:

```bash
# Check if jobs are running
ps aux | grep scheduled_jobs

# Monitor log files
tail -f /var/log/parking_*.log

# Check crontab status
systemctl status cron
```

## Support

For issues with scheduled jobs:

1. Check log files for error messages
2. Test jobs manually
3. Verify crontab entries are correct
4. Ensure all dependencies are installed
5. Check environment variable configuration 