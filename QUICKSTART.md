# Quick Start Guide

Get the Expense Splitter app up and running in 5 minutes!

## Step 1: Backend Setup

```bash
# Install Python dependencies
pip install -r requirements.txt

# Start MongoDB (if running locally)
# Windows: Start MongoDB service
# Mac: brew services start mongodb-community
# Linux: sudo systemctl start mongod

# Run the backend
python run.py
```

Backend will start at `http://localhost:8000`
API docs at `http://localhost:8000/docs`

## Step 2: Frontend Setup

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Run the frontend
npm run dev
```

Frontend will start at `http://localhost:9000` (or similar port)

## Step 3: Start Using!

1. Open `http://localhost:9000` in your browser
2. Go to **Users** tab and add some users
3. Go to **Groups** tab and create a group
4. Add members to the group
5. Add expenses to the group
6. View settlements to see who owes whom!

## Testing the API

You can test the API directly using the interactive docs:
- Go to `http://localhost:8000/docs`
- Try creating a user, group, and expense
- Check debt calculations

## Example API Calls

### Create a User
```bash
curl -X POST "http://localhost:8000/api/users" \
  -H "Content-Type: application/json" \
  -d '{"name": "Alice", "email": "alice@example.com"}'
```

### Create a Group
```bash
curl -X POST "http://localhost:8000/api/groups" \
  -H "Content-Type: application/json" \
  -d '{"name": "Trip to Paris", "description": "Summer vacation", "member_ids": ["user_id_1", "user_id_2"]}'
```

### Create an Expense
```bash
curl -X POST "http://localhost:8000/api/expenses" \
  -H "Content-Type: application/json" \
  -d '{
    "description": "Dinner",
    "amount": 100,
    "group_id": "group_id",
    "paid_by": "user_id_1",
    "shares": [
      {"user_id": "user_id_1", "amount": 50, "owed_share": 50},
      {"user_id": "user_id_2", "amount": 50, "owed_share": 50}
    ]
  }'
```

### Get Group Debts (Simplified)
```bash
curl "http://localhost:8000/api/debts/group/{group_id}"
```

## Troubleshooting

**Backend won't start?**
- Make sure MongoDB is running
- Check if port 8000 is available
- Verify Python dependencies are installed

**Frontend won't start?**
- Make sure Node.js 16+ is installed
- Clear node_modules and reinstall: `rm -rf node_modules && npm install`
- Check if backend is running on port 8000

**API calls failing?**
- Verify backend is running
- Check CORS settings (default allows all origins)
- Verify MongoDB connection

Happy expense splitting! 🎉

