@echo off
call venv\Scripts\activate.bat
streamlit run dashboard/main.py --server.port 8501
