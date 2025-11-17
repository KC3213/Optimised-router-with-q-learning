# Quick Start Guide - Route Packet RL

Get up and running in 5 minutes!

## Step 1: Install Dependencies (2 minutes)

```bash
# Backend
cd backend
pip install flask flask-cors numpy

# Frontend
cd ../frontend
npm install
```

## Step 2: Start the Application (1 minute)

Open **two terminals**:

**Terminal 1 - Backend:**
```bash
cd backend
python run_api.py
```
Wait for: `Running on http://127.0.0.1:5000`

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
```
Browser opens automatically at `http://localhost:5173`

## Step 3: Create Your First Network (2 minutes)

### Build a Simple Network:

1. **Add 4 nodes** (click on canvas):
   - Node 1: Type "Computer", Label "Source"
   - Node 2: Type "Router", Label "R1"
   - Node 3: Type "Router", Label "R2"
   - Node 4: Type "Computer", Label "Destination"

2. **Connect them** (click node, then another node):
   - Source → R1
   - R1 → R2
   - R2 → Destination

3. **Set roles**:
   - Right-click Source → "Set as Source"
   - Right-click Destination → "Set as Destination"

### Train the Agent:

1. In the Control Panel:
   - Episodes: `100`
   - Learning Rate: `0.1`
   - Click **"Start Training"**

2. Watch the metrics update in real-time!

3. When training completes, click **"Execute Policy"**

4. Watch the packet animate along the learned path! 🎉

## What Just Happened?

The Q-Learning agent:
1. Explored your network randomly
2. Learned which paths lead to the destination
3. Optimized to find the shortest route
4. Now executes the learned policy perfectly!

## Try These Next:

### Experiment 1: Add Alternate Paths
- Add another router between Source and Destination
- Create multiple paths
- See which path the agent prefers!

### Experiment 2: Multi-Destination
- Add 2-3 destination computers
- Set all as destinations
- Agent learns to visit all of them!

### Experiment 3: Complex Network
- Create 10+ nodes
- Multiple interconnected routers
- See how the agent handles complexity

## Common Issues

**"Connection refused" error:**
- Make sure backend is running first
- Check `http://localhost:5000/api/health` in browser

**Nodes won't connect:**
- Click first node, then second node (not drag)
- Make sure you're in "add edge" mode

**Training stuck at 0%:**
- Ensure source and destination are connected
- Check that source/destination are Computer nodes
- Verify you clicked "Start Training"

## Next Steps

- Read `README.md` for full documentation
- Check `backend/TEST_RESULTS.md` for test coverage
- Explore `backend/api/README.md` for API details
- Review `.kiro/specs/` for design documentation

## Need Help?

Run the integration tests to verify everything works:
```bash
cd backend
python test_core_integration.py
```

Should see: `🎉 ALL CORE INTEGRATION TESTS PASSED!`

---

**Happy Learning! 🚀**
