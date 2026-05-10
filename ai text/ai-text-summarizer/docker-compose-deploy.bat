@echo off
REM Docker Compose Deployment Script for Windows

echo Building and starting Docker containers...
docker-compose up -d

if %ERRORLEVEL% == 0 (
    echo.
    echo Docker containers started successfully!
    echo.
    echo Your app is running at: http://localhost:5000
    echo.
    echo Commands:
    echo - View logs: docker-compose logs -f
    echo - Stop: docker-compose down
    echo - Restart: docker-compose restart
) else (
    echo Failed to start containers
    pause
)
