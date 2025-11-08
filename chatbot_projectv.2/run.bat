@echo off
REM Purpose: Convenience script to run the FastAPI app on Windows.

setlocal
if exist .env (
  echo Using .env
) else (
  echo Please create .env from .env.example and fill your keys.
  exit /b 1
)

python -m uvicorn app.main:app --host %APP_HOST% --port %APP_PORT% --reload
endlocal