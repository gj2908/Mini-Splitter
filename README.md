# Expense Splitter (Mini Splitwise)

A full-stack expense splitting application built with FastAPI, Quasar, and MongoDB. Split expenses among friends, roommates, or trips with automatic debt calculation and settlement tracking.

## Features

- ✅ Create groups for expense sharing
- ✅ Add expenses with custom splits
- ✅ Auto-calculate who owes whom (debt simplification)
- ✅ Expense history tracking
- ✅ Offline-first architecture (MongoDB sync later)
- ✅ Web and Mobile UI (Quasar)
- ✅ RESTful API (FastAPI)

## Tech Stack

- **Backend**: FastAPI (Python)
- **Frontend**: Quasar (Vue.js) - Web + Mobile
- **Database**: MongoDB
- **Mobile**: Cordova (for Android APK)

## Project Structure

```
.
├── backend/              # FastAPI backend
│   ├── main.py          # FastAPI app entry point
│   ├── models.py        # Pydantic models
│   ├── debt_calculator.py  # Debt calculation logic
│   └── routes/          # API routes
│       ├── users.py     # User management
│       ├── groups.py    # Group management
│       ├── expenses.py  # Expense management
│       └── debts.py     # Debt calculations
├── frontend/            # Quasar frontend
│   ├── src/
│   │   ├── pages/       # Vue pages
│   │   ├── layouts/     # Layout components
│   │   ├── router/      # Vue Router config
│   │   ├── services/    # API service layer
│   │   └── boot/        # Boot files
│   └── package.json
├── requirements.txt     # Python dependencies
└── run.py              # Convenient run script
```

## Setup Instructions

### Prerequisites

- Python 3.8+
- Node.js 16+
- MongoDB (local or remote)
- npm or yarn

### Backend Setup

1. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Set environment variables** (optional):
   ```bash
   # Windows (PowerShell)
   $env:MONGO_URL="mongodb://localhost:27017"
   $env:DATABASE_NAME="expense_splitter"

   # Linux/Mac
   export MONGO_URL="mongodb://localhost:27017"
   export DATABASE_NAME="expense_splitter"
   ```

3. **Start MongoDB** (if running locally):
   ```bash
   # On macOS with Homebrew:
   brew services start mongodb-community

   # On Linux:
   sudo systemctl start mongod

   # On Windows:
   # Start MongoDB service from Services
   ```

4. **Run the FastAPI server**:
   ```bash
   # Option 1: Using the run script (recommended)
   python run.py

   # Option 2: Direct uvicorn
   cd backend
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

   The API will be available at `http://localhost:8000`
   API docs available at `http://localhost:8000/docs`

### Frontend Setup

1. **Navigate to frontend directory**:
   ```bash
   cd frontend
   ```

2. **Install dependencies**:
   ```bash
   npm install
   # or
   yarn install
   ```

3. **Set API URL** (if backend is on different host/port):
   Create a `.env` file in the frontend directory:
   ```
   API_URL=http://localhost:8000
   ```

4. **Run the development server**:
   ```bash
   npm run dev
   # or
   quasar dev
   ```

   The app will be available at `http://localhost:9000` (default Quasar port)

### Building for Production

#### Web Build

```bash
cd frontend
npm run build
```

The built files will be in `frontend/dist/spa/`

#### Android APK Build

1. **Install Quasar CLI and Cordova** (if not already installed):
   ```bash
   npm install -g @quasar/cli
   npm install -g cordova
   ```

2. **Add Cordova mode and Android platform**:
   ```bash
   cd frontend
   quasar mode add cordova
   cd src-cordova
   cordova platform add android
   ```

3. **Build Android APK**:
   ```bash
   cd frontend
   quasar build -m android
   ```

   The APK will be generated in `frontend/src-cordova/platforms/android/app/build/outputs/apk/`

## API Endpoints

### Users
- `GET /api/users` - Get all users
- `GET /api/users/{user_id}` - Get user by ID
- `POST /api/users` - Create user
- `PUT /api/users/{user_id}` - Update user
- `DELETE /api/users/{user_id}` - Delete user

### Groups
- `GET /api/groups` - Get all groups
- `GET /api/groups/{group_id}` - Get group by ID
- `POST /api/groups` - Create group
- `PUT /api/groups/{group_id}` - Update group
- `DELETE /api/groups/{group_id}` - Delete group
- `POST /api/groups/{group_id}/members/{user_id}` - Add member
- `DELETE /api/groups/{group_id}/members/{user_id}` - Remove member

### Expenses
- `GET /api/expenses` - Get all expenses (optional: ?group_id=xxx)
- `GET /api/expenses/{expense_id}` - Get expense by ID
- `POST /api/expenses` - Create expense
- `PUT /api/expenses/{expense_id}` - Update expense
- `DELETE /api/expenses/{expense_id}` - Delete expense

### Debts
- `GET /api/debts/group/{group_id}` - Get simplified debts for a group
- `GET /api/debts/user/{user_id}` - Get all debts for a user
- `GET /api/debts/group/{group_id}/detailed` - Get detailed debts (non-simplified)

## Usage Flow

1. **Create Users**: Add users who will be splitting expenses
2. **Create Groups**: Create groups and add members
3. **Add Expenses**: Add expenses to groups with details:
   - Description
   - Amount
   - Paid by (who paid)
   - Split among (who shares the cost)
4. **View Settlements**: See who owes whom (automatically calculated and simplified)

## Debt Calculation Algorithm

The application uses a greedy algorithm to simplify debts:
- Calculates all debts from expenses
- Consolidates debts to minimize transactions
- Shows simplified "who owes whom" view

For example, if:
- Alice owes Bob $10
- Bob owes Charlie $10
- Charlie owes Alice $10

The simplified view will show: All settled (circular debt cancels out)

## Development Notes

- The backend uses Motor (async MongoDB driver) for non-blocking database operations
- The frontend uses Vue 3 Composition API
- CORS is enabled for all origins (configure for production)
- The app is designed to be offline-first (local storage sync can be added later)

## Troubleshooting

### Import Errors

If you encounter import errors when running the backend:
- Make sure you're running from the project root or using `python run.py`
- Ensure all dependencies are installed: `pip install -r requirements.txt`

### MongoDB Connection Issues

- Verify MongoDB is running: `mongosh` or check service status
- Check connection string format: `mongodb://localhost:27017`
- For remote MongoDB, use: `mongodb://username:password@host:port/database`

### Frontend Build Issues

- Make sure Node.js version is 16+
- Clear node_modules and reinstall: `rm -rf node_modules && npm install`
- Check Quasar CLI is installed: `npm install -g @quasar/cli`

## Future Enhancements

- [ ] User authentication and authorization
- [ ] Offline data sync
- [ ] Push notifications
- [ ] Expense categories and tags
- [ ] Currency support
- [ ] Expense splitting algorithms (equal, percentage, custom)
- [ ] Export expenses to CSV/PDF
- [ ] Recurring expenses
- [ ] Expense approval workflow

## License

This project is open source and available for learning purposes.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
