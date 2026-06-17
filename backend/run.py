import uvicorn
import sys

# Use --reload only in development
reload = "--reload" in sys.argv or "--dev" in sys.argv

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=reload,
    )
