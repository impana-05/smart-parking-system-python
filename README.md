# 🅿️ PARKSMART – Smart Parking Management System

A fully functional Smart Parking Management System built with **Python + Streamlit + SQLite** for college hackathon demonstration.

---

## 📦 Project Structure

```
smart_parking/
├── app.py          # Main Streamlit entry point & all page renderers
├── database.py     # SQLite database creation and all DB operations
├── auth.py         # Login validation and session-state management
├── parking.py      # Business logic: vehicle entry, exit, charge calculation
├── dashboard.py    # Reusable UI components: stat cards, tables, CSS
├── requirements.txt
└── README.md
```

---

## 🚀 Setup & Run

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Start the application

```bash
streamlit run app.py
```

The app will open automatically at **http://localhost:8501**

---

## 🔐 Login Credentials

| Role      | Username  | Password     |
|-----------|-----------|--------------|
| Attendant | attendant | attendant123 |
| Manager   | manager   | manager123   |

> ⚠️ After 3 failed login attempts, the account is locked. Restart the app to reset.

---

## 🅿️ Parking Slots

| Slot No. | Type |
|----------|------|
| C01–C05  | Car  |
| B01–B05  | Bike |

---

## 💰 Charge Formula

| Duration       | Charge |
|----------------|--------|
| ≤ 1 hour       | ₹ 20   |
| 1 hr 1 min – 2 hrs | ₹ 30 |
| 2 hrs 1 min – 3 hrs | ₹ 40 |
| …              | +₹10/hr |
| 10+ hours      | ₹ 100 (max cap) |

**Formula:**
```
Total Hours  = ceil(parking_duration_in_hours)
Raw Charge   = 20 + (Total Hours - 1) × 10
Final Charge = min(Raw Charge, 100)
```

---

## 🔑 Role-Based Access

### Attendant
- Dashboard, Parking Slots, Vehicle Entry, Vehicle Exit, Parking History

### Manager (Read-Only)
- Manager Dashboard, Parking Slots, Current Parked Vehicles, Parking History
- **Cannot** enter/exit vehicles or modify slots

---

## ✅ Features

- [x] Login with role-based access (attendant / manager)
- [x] 3-attempt lockout protection
- [x] 10 default parking slots (5 car + 5 bike)
- [x] Auto slot assignment on vehicle entry
- [x] Duplicate vehicle entry prevention
- [x] Exact charge formula with ₹100 cap
- [x] Editable exit time for manual correction
- [x] Exit confirmation flow
- [x] Slot freed automatically on exit
- [x] Full parking history with revenue total
- [x] Manager read-only restrictions
- [x] Session protection on all pages
- [x] Dark navy + electric blue premium UI
- [x] Animated vehicle marquee on login page
