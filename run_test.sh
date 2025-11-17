#!/bin/bash
python -c "import requests; print(requests.get('http://localhost:5002/api/v1/items').status_code)"
