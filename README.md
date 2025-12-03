# RL Recommender System

A Reinforcement Learning project to build a Recommender System using Contextual Bandits/Q-Learning.

## Overview
This project simulates an ad recommendation engine where an RL agent learns to serve the most relevant ads to users based on their profiles (Contextual Bandits).

## Structure
- `data/`: Synthetic user data and logs.
- `src/`: Source code for simulation and agents.
- `notebooks/`: Experiments and visualizations.

## Setup
1. Create and activate a virtual environment:
   ```bash
   # Windows
   py -m venv venv
   .\venv\Scripts\activate
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Generate Data:
   ```bash
   python src/data_generator.py
   ```
4. Train the Agent:
   ```bash
   python -m src.train
   ```

## Troubleshooting
### PowerShell "UnauthorizedAccess" Error
If you get an error like `running scripts is disabled on this system` when trying to activate the venv:

1. **Option 1 (Recommended):** Bypass the policy just for this session:
   ```powershell
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   .\venv\Scripts\activate
   ```

2. **Option 2:** Use Command Prompt (cmd) instead of PowerShell:
   ```cmd
   .\venv\Scripts\activate.bat
   ```
