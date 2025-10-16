#!/bin/bash

# Activate virtual environment
source rlenv/bin/activate

# Run Chainlit app on port 5080
chainlit run app.py --host 0.0.0.0 --port 5080

